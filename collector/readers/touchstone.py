"""Touchstone: a CSV with every holding, and the fund page for its date and price.

Holdings: https://www.touchstoneinvestments.com/api/sitecore/TsiETFApi/GetFullHoldingsCsv?etfNumber={number}
  Security Description, CUSIP, Ticker, Country, Shares Par Value, Current Price ($), Market
  Value ($), % of Portfolio. The file has NO date.
Page: https://www.touchstoneinvestments.com/etfs/{slug}
  "Full Holdings" "as of 12/28/2026" is the file's date; a data block has "netAssetValue"
  and "asOfDateNavString".

DATE RULE: the label is the NEXT trading day. The list "as of 12/28/2026" carries Dec 24
closing prices (48 of 48 stocks that other companies' Dec 24 files hold match; checked Dec
26, 2026). So as_of = the trading day before.

SHARES OUTSTANDING: not published. Estimate = the lines' total / NAV of the same day. The NAV
is rounded to 1 cent.
"""

import csv
import html
import io
import math
import re

from collector import common

COMPANY = "Touchstone"
SITE = "https://www.touchstoneinvestments.com"
FILE = SITE + "/api/sitecore/TsiETFApi/GetFullHoldingsCsv?etfNumber={}"
FUNDS = {"DVND": ("TUE0040", "dividend-select-etf"), "LCF": ("TUE0020", "us-large-cap-focused-etf")}
COLUMNS = ["Security Description", "CUSIP", "Ticker", "Country", "Shares Par Value", "Current Price ($)", "Market Value ($)", "% of Portfolio"]


def read_holdings(text):
    rows = list(csv.DictReader(io.StringIO(text.lstrip("\ufeff"))))
    if not rows or list(rows[0])[:8] != COLUMNS:
        raise RuntimeError(f"the columns changed: {list(rows[0])[:8] if rows else 'empty file'}")
    return [r for r in rows if (r["Security Description"] or "").strip() and r["Market Value ($)"]]


def read_page(raw):
    """(the holdings' date, NAV, the NAV's date)"""
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    day = re.search(r"Full Holdings as of (\d\d?/\d\d?/\d{4})", text)
    if not day:
        raise RuntimeError("the holdings' date was not found on the page")
    nav = re.search(r'"netAssetValue": "\$?([\d.,]+)"', raw)
    on = re.search(r'"asOfDateNavString": "(\d\d?/\d\d?/\d{4})"', raw)
    return day.group(1), common.to_number(nav.group(1)) if nav else None, on.group(1) if on else None


def to_row(fund, as_of, label, r):
    cash = (r["CUSIP"] or "").startswith("CASH")
    return common.holding_row(
        fund, as_of, label, name=r["Security Description"].strip(), ticker="" if cash else (r["Ticker"] or "").strip().replace("/", "."),
        ids=[] if cash else [r["CUSIP"]], shares=None if cash else common.to_number(r["Shares Par Value"]),
        market_value_usd=common.to_number(r["Market Value ($)"]), weight_pct=common.weight_to_pct(r["% of Portfolio"], is_fraction=False),
        currency="USD" if cash else "", line_type="cash" if cash else "money_market" if re.fullmatch(r"[A-Z]{3}XX", (r["Ticker"] or "").strip()) else None)


def run():
    report = {"source": FILE.format("{number}"), "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            number, slug = FUNDS[fund]
            # The page first and again after the file: the file has no date of its own, so both have to agree.
            pages = []
            for step in range(2):
                p = common.get(f"{SITE}/etfs/{slug}")
                if p.status_code != 200:
                    raise RuntimeError(f"HTTP {p.status_code} (page)")
                pages.append(read_page(p.text))
                if not step:
                    r = common.get(FILE.format(number))
                    if r.status_code != 200:
                        raise RuntimeError(f"HTTP {r.status_code}")
            if pages[0][0] != pages[1][0]:
                raise RuntimeError("the page changed days during the download")
            label, nav, nav_day = pages[1]
            holdings = read_holdings(r.content.decode("utf-8-sig", "replace"))
            as_of = common.previous_trading_day(common.parse_date(label, ["%m/%d/%Y"]))
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.csv", r.content)
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)
            total = sum(x["market_value_usd"] or 0 for x in rows)
            weights = sum(x["weight_pct"] or 0 for x in rows)
            if nav and nav_day and common.parse_date(nav_day, ["%m/%d/%Y"]) == as_of:
                shares = total / nav
                margin = int(math.ceil(shares * 0.005 / nav / 100) * 100)
                stats.append(common.stats_row(
                    fund, as_of, label, shares_outstanding=round(shares), net_assets_usd=round(total, 2), nav=nav,
                    shares_method="estimated", shares_margin=f"+/- {margin:,} shares", source=f"{COMPANY} (holdings total / NAV)"))
                so_note = f"estimated shares out {shares:,.0f} +/- {margin:,}"
            elif common.stats_current(fund, as_of):
                so_note = "shares outstanding already saved for this day"
            elif nav:
                so_note = f"shares outstanding waiting: the NAV is for {nav_day}"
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
