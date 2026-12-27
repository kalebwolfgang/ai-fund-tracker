"""Capital Group: one data answer per fund with every holding, plus the fund page for its price.

Holdings: https://www.capitalgroup.com/api/investments/investment-service/v1/etfs/{ticker}/daily-holdings?audience=individual
  The answer behind the "Daily Holdings" table. dailyHoldings: {asOfDate "12/23/2026",
  holdings: [{securityName, ticker (no exchange), cusip, isin, sedol, assetClass ("Equity",
  "Cash & Equivalent" ...), sharesOrPrincipalAmount, marketValue, percentageOfNetAssets (percent)}]}.
  The Excel file on the page has the same lines, but turns IDs like 023135106 into numbers.
Price: https://www.capitalgroup.com/individual/investments/exchange-traded-funds/details/{ticker}
  A data block names the NAV and its date ("CGUS daily prices as of 2026-12-24"), and
  navChangeAmount is the change from the trading day before.

DATE RULE: same day. The file dated 12/23/2026 carries Dec 23 closing prices (125 of 127
US stocks match other companies' Dec 23 files; checked Dec 26, 2026). It is posted a day
later than most.

SHARES OUTSTANDING: not published. The lines (with "NET OTHER ASSETS") add up to the
fund's net assets, so estimate = total / NAV of the same day. The page already shows the
next day's NAV by then, so the holdings day's NAV = NAV - change. The NAV is rounded to 1 cent.
"""

import json
import math
import re

from collector import common

COMPANY = "Capital Group"
SITE = "https://www.capitalgroup.com"
HOLDINGS = SITE + "/api/investments/investment-service/v1/etfs/{}/daily-holdings?audience=individual"
PAGE = SITE + "/individual/investments/exchange-traded-funds/details/{}"


def read_page(raw):
    """(day of the NAV, NAV, change from the trading day before) from the fund page."""
    day = re.search(r'daily prices as of (\d{4}-\d\d-\d\d)', raw)
    nav = re.search(r'\\?"name\\?":\\?"NAV\\?",\\?"value\\?":([\d.]+)', raw)
    move = re.search(r'navChangeAmount\\*":\\*"(-?[\d.,]+)', raw)
    if not (day and nav):
        return None
    return common.parse_date(day.group(1), ["%Y-%m-%d"]), float(nav.group(1)), common.to_number(move.group(1)) if move else None


def nav_on(as_of, page):
    """The NAV of the holdings day, or None when the page has moved on too far to know it."""
    if not page:
        return None
    day, nav, move = page
    if day == as_of:
        return nav
    if move is not None and common.previous_trading_day(day) == as_of:
        return round(nav - move, 2)
    return None


def to_row(fund, as_of, label, h):
    kind = (h.get("assetClass") or "").strip()
    raw = (h.get("securityName") or "").strip()
    value, shares = common.to_number(h.get("marketValue")), common.to_number(h.get("sharesOrPrincipalAmount"))
    # "MICROSOFT CORP COMMON STOCK USD.00000625": the words after the company's name are left out.
    name = re.sub(r"\s+(COMMON STOCK|COM STK|ORD SHS)\b.*$", "", raw) or raw
    ids = [h.get("isin"), h.get("cusip"), h.get("sedol")]
    ticker = (h.get("ticker") or "").strip()
    line_type = currency = None
    if kind == "Cash & Equivalent":
        if "CENTRAL CASH" in raw.upper():
            line_type = "money_market"
        else:
            line_type, ticker = "cash", ""
            code = re.fullmatch(r"999([A-Z]{3})Z\d\d", h.get("cusip") or "")
            currency, ids = code.group(1) if code else "USD", []
    elif re.search(r"\bWARRANTS?\b|\bRIGHTS?\b|\bWTS?\b", raw.upper()) or (kind == "Equity" and shares and not value):
        line_type = "other"            # a warrant or a leftover right, worth nothing (Constellation Software 2040)
    elif kind == "Equity":
        line_type = "stock"
    elif kind == "Fixed Income":
        line_type = "bond"
    return common.holding_row(
        fund, as_of, label, name=name, ticker=ticker, ids=[x for x in ids if x], shares=None if line_type == "cash" else shares,
        market_value_usd=value, weight_pct=common.weight_to_pct(h.get("percentageOfNetAssets"), is_fraction=False),
        currency=currency or "", line_type=line_type, security_type=kind)


def run():
    report = {"source": HOLDINGS.format("{ticker}"), "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(HOLDINGS.format(fund.lower()))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            block = (r.json() or {}).get("dailyHoldings") or {}
            label, holdings = block.get("asOfDate"), block.get("holdings") or []
            if not label or not holdings:
                raise RuntimeError("holdings not found in answer")
            as_of = common.parse_date(label, ["%m/%d/%Y"])
            p = common.get(PAGE.format(fund.lower()))
            page = read_page(p.text) if p.status_code == 200 else None
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json", json.dumps({"asOfDate": label, "holdings": holdings}, indent=1))

            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)
            total = sum(x["market_value_usd"] or 0 for x in rows)
            weights = sum(x["weight_pct"] or 0 for x in rows)
            nav = nav_on(as_of, page)
            if nav and abs(weights - 100) < 1:
                shares = total / nav
                margin = int(math.ceil(shares * 0.005 / nav / 100) * 100)
                stats.append(common.stats_row(
                    fund, as_of, label, shares_outstanding=round(shares), net_assets_usd=round(total, 2), nav=nav,
                    shares_method="estimated", shares_margin=f"+/- {margin:,} shares", source=f"{COMPANY} (holdings total / NAV)"))
                so_note = f"estimated shares out {round(shares):,} +/- {margin:,}"
            elif common.stats_current(fund, as_of):
                so_note = "shares outstanding already saved for this day"
            elif page and page[0] < as_of:
                so_note = "shares outstanding waiting for the page's price to catch up"
            else:
                so_note = f"shares outstanding NOT estimated (page says {page}, weights {weights:.1f}%)"
            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}, weights {weights:.2f}%; {so_note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT estimated" in v]
    if problems:
        report["problems"] = problems
    return report
