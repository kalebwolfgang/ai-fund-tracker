"""Harbor: every holding is in the fund page itself.

Page: https://www.harborcapital.com/etf/{ticker}/
  "Full Holdings AS OF 12/23/2026", then rows of: Company Name [Ticker], Category Name
  ("EQUITY"), Country (a flag), CUSIP / Other Identifier, Shares, Current Price ($), Market
  Value ($), % of Net Assets (1 decimal). Then "Total", and "Cash and Other Assets Less
  Liabilities" with a percent and no value.
  "Current Price AS OF 12/24/2026 Price (NAV) $17.89", "Total Net Assets (million) $228.096",
  "Shares Outstanding (As of 12/28/2026) 12,752,033".

DATE RULE: same day. The list "as of 12/23/2026" carries Dec 23 closing prices (43 of
45 stocks that other companies' Dec 23 files hold match; checked Dec 27, 2026). It is posted a day later than most. The share count's
label is the next trading day, like a basket's: 12,752,033 x the Dec 24 NAV is the Dec 24
Total Net Assets, so it is Dec 24's.
"""

import html
import json
import re

from collector import common

COMPANY = "Harbor"
PAGE = "https://www.harborcapital.com/etf/{}/"
COLUMNS = ["Company Name [Ticker]", "Category Name", "Country", "CUSIP / Other Identifier", "Shares", "Current Price ($)", "Market Value ($)", "% of Net Assets"]


def _clean(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def read_page(raw):
    """(label, [[8 cells]], {date, nav, assets, shares})"""
    start = raw.find("Daily Full Holdings (csv)")
    if start < 0:
        raise RuntimeError("the full holdings list was not found on the page")
    label = re.findall(r"AS OF (\d\d?/\d\d?/\d{4})", _clean(raw[:start]))
    lines = re.split(r'<div role="row"', raw[start:])[1:]
    head = [_clean(x) for x in re.findall(r'role="columnheader"[^>]*>(.*?)</div>', lines[0], re.S)] if lines else []
    if head != COLUMNS or not label:
        raise RuntimeError(f"the columns changed: {head}")
    rows = []
    for x in lines[1:]:
        cells = [_clean(c) for c in re.split(r'<div role="(?:cell|rowheader)"[^>]*>', x)[1:]]
        if len(cells) != 8:
            break
        rows.append(cells)
        if cells[0] == "Total Net Assets":
            break
    if not rows or rows[-1][0] != "Total Net Assets":
        raise RuntimeError(f"the list has no end line: {len(rows)} rows")
    text, facts = _clean(raw), {}
    m = re.search(r"Current Price AS OF (\d\d?/\d\d?/\d{4}) Price \(NAV\) \$([\d.,]+)", text)
    s = re.search(r"Shares Outstanding \(As of (\d\d?/\d\d?/\d{4})\) ([\d,]+)", text)
    a = re.search(r"Total Net Assets \(million\) \$([\d.,]+)", text)
    if m and s:
        day = common.previous_trading_day(common.parse_date(s.group(1), ["%m/%d/%Y"]))
        same = common.parse_date(m.group(1), ["%m/%d/%Y"]) == day
        facts = {"date": day, "shares": common.to_number(s.group(2)), "nav": common.to_number(m.group(2)) if same else None,
                 "assets": round(common.to_number(a.group(1)) * 1e6, 2) if a and same else None}
    return label[-1], rows, facts


def to_rows(fund, as_of, label, lines):
    total = common.to_number(next((x[6] for x in lines if x[0] == "Total"), None))
    share = common.to_number(next((x[7] for x in lines if x[0] == "Total"), None))
    out, seen = [], 0
    for name, kind, _, code, shares, _, value, weight in lines:
        if name in ("Total", "Total Net Assets"):
            continue
        cash = name.startswith("Cash and Other Assets")
        m = re.fullmatch(r"(.*?) ?\[([^\]]*)\]", name)
        v = common.to_number(value)
        if cash and v is None and total and share:
            v = round(total / share * common.to_number(weight), 2)
        elif not cash:
            seen += v or 0
        # The page rounds percents to 0.1, so they are worked out from the values (which add up to the page's own Total).
        pct = round(v / total * share, 6) if v is not None and total and share and not cash else common.to_number(weight)
        out.append(common.holding_row(
            fund, as_of, label, name=m.group(1) if m else name, ticker="" if cash or not m else m.group(2), ids=[] if cash or code == "--" else [code],
            shares=None if cash else common.to_number(shares), market_value_usd=v, weight_pct=pct, currency="USD" if cash else "",
            line_type="cash" if cash else "stock" if kind == "EQUITY" else None, security_type="" if cash else kind))
    if not total or abs(seen / total - 1) > 0.001:
        raise RuntimeError(f"the lines add up to {seen:,.0f}, the page's total is {total}")
    return out


def run():
    report = {"source": PAGE.format("{ticker}"), "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(PAGE.format(fund.lower()))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, lines, facts = read_page(r.text)
            as_of = common.parse_date(label, ["%m/%d/%Y"])
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json", json.dumps({"as of": label, "holdings": lines}, indent=1, ensure_ascii=False))
            rows = to_rows(fund, as_of, label, lines)
            saved = common.save_holdings(fund, as_of, rows)
            if facts:
                stats.append(common.stats_row(
                    fund, facts["date"], facts["date"].isoformat(), shares_outstanding=facts["shares"], net_assets_usd=facts["assets"], nav=facts["nav"],
                    shares_method="reported", shares_margin="exact", source=COMPANY))
                so_note = f"shares out {facts['shares']:,.0f} as of {facts['date']}"
            else:
                so_note = "shares outstanding NOT found"
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of}, weights {weights:.2f}%; {so_note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
