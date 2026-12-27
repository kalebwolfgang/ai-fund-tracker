"""Virtus: one Excel file per fund, and the fund page for price, size and share count.

Holdings: https://www.virtus.com/assets/files/1n6/positions_{ticker}.xls   (old .xls format, read with xlrd)
  First line "Positions as of 12/24/2026". Two header lines, then: Account Name,
  Security Id, Name, Ticker, Security Type, Quantity, Price, Accrued Int (Local, Base),
  Notional Value (Local, Base), Market Value (Local, Base), Cost, Unrealized G/L, Weight
  ("12.11%"). No CUSIP or ISIN; every stock in UTES is on a US exchange.
Page: https://www.virtus.com/products/{slug}
  "NAV $ 78.7748 +0.68 Change (as of 12/23/2026)", "Shares Outstanding 13,200,004 (as of ...)",
  "Net Assets $ 1,039,827,753 (as of ...)".

DATE RULE: the file is what the fund holds at the START of its date, at the last closing
prices. The file "as of 12/24/2026" carries Dec 23 closing prices for all 19 stocks (none
match Dec 24; checked Dec 26, 2026). So as_of = the trading day before.
"""

import html
import re

from collector import common

COMPANY = "Virtus"
FILE = "https://www.virtus.com/assets/files/1n6/positions_{}.xls"
PAGE = "https://www.virtus.com/products/{}"
SLUGS = {"UTES": "reaves-utilities-etf"}
HEADER = ["Account Name", "Security Id", "Name", "Ticker", "Security Type", "Quantity", "Price"]


def read_holdings(content):
    """(label, [{column: value}])"""
    import xlrd
    sheet = xlrd.open_workbook(file_contents=content).sheet_by_index(0)
    lines = [sheet.row_values(i) for i in range(sheet.nrows)]
    m = re.search(r"as of (\d\d?/\d\d?/\d{4})", str(lines[0][0]) if lines else "")
    if not m:
        raise RuntimeError("holdings date not found")
    if [str(c).strip() for c in lines[2][:7]] != HEADER:
        raise RuntimeError(f"the columns changed: {lines[2]}")
    # The value in dollars is the "(Base)" column under "Market Value".
    start = next(i for i, c in enumerate(lines[1]) if str(c).strip() == "Market Value")
    col = next(i for i in range(start, len(lines[2])) if str(lines[2][i]).strip() == "(Base)")
    share = next(i for i, c in enumerate(lines[2]) if str(c).strip() == "Weight")
    return m.group(1), [{**dict(zip(HEADER, r)), "value": r[col], "weight": r[share]} for r in lines[3:] if str(r[2]).strip()]


def read_page(raw):
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    nav = re.search(r"NAV \$ ?([\d.,]+) .{0,30}?\(as of (\d\d?/\d\d?/\d{4})\)", t)
    shares = re.search(r"Shares Outstanding ([\d,]+) \(as of (\d\d?/\d\d?/\d{4})\)", t)
    size = re.search(r"Net Assets \$ ?([\d,.]+) \(as of (\d\d?/\d\d?/\d{4})\)", t)
    if not (nav and shares and size) or len({nav.group(2), shares.group(2), size.group(2)}) != 1:
        return None
    return {"date": nav.group(2), "nav": common.to_number(nav.group(1)), "shares": common.to_number(shares.group(1)),
            "assets": common.to_number(size.group(1))}


def to_row(fund, as_of, label, h):
    kind, name = str(h["Security Type"]).strip(), str(h["Name"]).strip()
    cash = kind.upper() == "CASH"
    value = common.to_number(h["value"])
    return common.holding_row(
        fund, as_of, label, name=name, ticker="" if cash else str(h["Ticker"]).strip(), ids=[],
        shares=None if cash else common.to_number(h["Quantity"]), market_value_usd=value,
        weight_pct=common.weight_to_pct(h["weight"], is_fraction=False), currency="USD" if cash else "",
        line_type="cash" if cash else "stock" if "stock" in kind.lower() else None, security_type=kind)


def run():
    report = {"source": FILE.format("{ticker}"), "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(FILE.format(fund.lower()))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, holdings = read_holdings(r.content)
            as_of = common.previous_trading_day(common.parse_date(label, ["%m/%d/%Y"]))
            common.save_raw(COMPANY, as_of, f"positions_{fund.lower()}.xls", r.content)
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            weights = sum(x["weight_pct"] or 0 for x in rows)
            saved = common.save_holdings(fund, as_of, rows)
            p = common.get(PAGE.format(SLUGS[fund]))
            facts = read_page(p.text) if p.status_code == 200 else None
            if facts:
                stats.append(common.stats_row(
                    fund, common.parse_date(facts["date"], ["%m/%d/%Y"]), facts["date"], shares_outstanding=facts["shares"],
                    net_assets_usd=facts["assets"], nav=facts["nav"], shares_method="reported", shares_margin="exact", source=COMPANY))
                so_note = f"shares out {facts['shares']:,.0f} as of {facts['date']}"
            else:
                so_note = "shares outstanding NOT found"
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} (label {label}), weights {weights:.2f}%; {so_note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
