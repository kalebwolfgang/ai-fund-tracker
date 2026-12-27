"""Thrivent: a CSV with every holding, and one small file with every fund's price.

Holdings: https://fp.thriventfunds.com/content/dam/thrivent/fund-data/csv/daily-holdings-{ticker}.csv
  ETFTicker, AsOfDate, Ticker, CUSIP, ISIN, SecurityName, Quantity, PercentOfNetAssets
  (percent), MarketValue, MaturityDate, CouponRate. The last lines are fine print.
Price: https://www.thriventfunds.com/content/dam/thrivent/fund-data/nav.json
  [{fundKey (the CUSIP), marketDate, fundName, nav (6 decimals), navChange}]

DATE RULE: the file is what the fund holds at the START of its date, at the last closing
prices. The file dated 12/24/2026 carries Dec 23 closing prices (64 of 65 stocks that other
companies' Dec 23 files hold match, none match Dec 24; checked Dec 26, 2026). So as_of =
the trading day before.

SHARES OUTSTANDING: not published. Estimate = the lines' total / NAV of the same day. The
price file already shows the next day's NAV by then, so NAV - change is used.
"""

import csv
import io
import re

from collector import common

COMPANY = "Thrivent"
FILE = "https://fp.thriventfunds.com/content/dam/thrivent/fund-data/csv/daily-holdings-{}.csv"
PRICES = "https://www.thriventfunds.com/content/dam/thrivent/fund-data/nav.json"
CUSIPS = {"TMVE": "88588G505"}
COLUMNS = ["ETFTicker", "AsOfDate", "Ticker", "CUSIP", "ISIN", "SecurityName", "Quantity", "PercentOfNetAssets", "MarketValue"]


def read_holdings(text, fund):
    rows = list(csv.DictReader(io.StringIO(text.lstrip("\ufeff"))))
    if not rows or list(rows[0])[:9] != COLUMNS:
        raise RuntimeError(f"the columns changed: {list(rows[0])[:9] if rows else 'empty file'}")
    rows = [r for r in rows if r["ETFTicker"] == fund]
    days = {r["AsOfDate"] for r in rows}
    if len(days) != 1:
        raise RuntimeError(f"holdings not found, or they carry several dates: {sorted(days)}")
    return days.pop(), rows


def nav_on(as_of, prices, cusip):
    """The NAV of the holdings day, or None when the price file has moved on too far to know it."""
    p = next((x for x in prices or [] if x.get("fundKey") == cusip), None)
    if not p:
        return None
    day = common.parse_date(p["marketDate"], ["%Y-%m-%d"])
    if day == as_of:
        return p["nav"]
    if common.previous_trading_day(day) == as_of and p.get("navChange") is not None:
        return round(p["nav"] - p["navChange"], 6)
    return None


def to_row(fund, as_of, label, r):
    raw, ticker = r["SecurityName"].strip(), (r["Ticker"] or "").strip()
    # "ACUITY INC COMMON STOCK USD.01": the words after the company's name are left out.
    name = re.sub(r"\s+(COMMON STOCK|ORD(INARY)? SHARES?|ADR|REIT)\b.*$", "", raw) or raw
    line_type = common.guess_line_type(raw, "", ticker)
    cash = line_type == "cash"
    return common.holding_row(
        fund, as_of, label, name=name, ticker="" if cash else ticker, ids=[] if cash else [x for x in (r["ISIN"], r["CUSIP"]) if x],
        shares=None if cash else common.to_number(r["Quantity"]), market_value_usd=common.to_number(r["MarketValue"]),
        weight_pct=common.weight_to_pct(r["PercentOfNetAssets"], is_fraction=False), currency="USD" if cash else "", line_type=line_type)


def run():
    report = {"source": FILE.format("{ticker}"), "funds": {}}
    stats = []
    p = common.get(PRICES)
    prices = p.json() if p.status_code == 200 else None
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(FILE.format(fund.lower()))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, holdings = read_holdings(r.content.decode("latin-1"), fund)
            as_of = common.previous_trading_day(common.parse_date(label, ["%m/%d/%Y"]))
            common.save_raw(COMPANY, as_of, f"daily-holdings-{fund.lower()}.csv", r.content)
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)
            nav = nav_on(as_of, prices, CUSIPS[fund])
            total = sum(x["market_value_usd"] or 0 for x in rows)
            weights = sum(x["weight_pct"] or 0 for x in rows)
            if nav and 90 < weights < 115:
                shares = total / weights * 100 / nav
                stats.append(common.stats_row(
                    fund, as_of, label, shares_outstanding=round(shares), net_assets_usd=round(total / weights * 100, 2), nav=nav,
                    shares_method="estimated", shares_margin="+/- 100 shares", source=f"{COMPANY} (holdings total / NAV)"))
                so_note = f"estimated shares out {shares:,.0f}"
            elif common.stats_current(fund, as_of):
                so_note = "shares outstanding already saved for this day"
            else:
                so_note = "shares outstanding NOT estimated"
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} (label {label}), weights {weights:.2f}%; {so_note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT estimated" in v]
    if problems:
        report["problems"] = problems
    return report
