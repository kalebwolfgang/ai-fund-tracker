"""Davis: a small CSV with every holding, and the fund page for price, size and share count.

Holdings: https://www.davisetfs.com/etfs/{slug}/holdings_download
  First line: "Davis Select Financial ETF All Holdings as of 12/24/26". Then a header:
  Name, Ticker (Bloomberg style for foreign ones, "BAER SE"), Weighting (%), Shares,
  Market Value ($), Country, CUSIP. The lines have more columns than the header; the
  one after CUSIP is the SEDOL. "Cash Component" has a weight and no value.
Page: https://www.davisetfs.com/etfs/{slug}
  "NAV as of 12/24/26" $47.59, "Total Net Assets($M)" 467.567, "Shares Outstanding" 9,825,000.

DATE RULE: same day. The file dated 12/24/26 carries Dec 24 closing prices (all 14 stocks
that other companies' Dec 24 files hold match; checked Dec 26, 2026).

Shares outstanding x NAV is the Total Net Assets to the dollar, so all three are the NAV's day.
"""

import csv
import re

from collector import common

COMPANY = "Davis"
PAGE = "https://www.davisetfs.com/etfs/{}"
SLUGS = {"DFNL": "financial", "DWLD": "worldwide"}


def read_holdings(text):
    lines = text.lstrip("\ufeff").splitlines()
    m = re.search(r"as of (\d\d?/\d\d?/\d\d)", lines[0] if lines else "")
    if not m:
        raise RuntimeError("holdings date not found")
    rows = [r for r in csv.reader(lines[1:]) if r]
    if [c.strip() for c in rows[0][:5]] != ["Name", "Ticker", "Weighting (%)", "Shares", "Market Value ($)"]:
        raise RuntimeError(f"the columns changed: {rows[0]}")
    return m.group(1), [r + [""] * (8 - len(r)) for r in rows[1:]]


def read_page(raw):
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw))
    nav = re.search(r"NAV as of (\d\d?/\d\d?/\d\d) .{0,40}?\$([\d.,]+)", t)
    size = re.search(r"Total Net Assets ?\(\$M\) ([\d.,]+)", t)
    shares = re.search(r"Shares Outstanding ([\d,]+)", t)
    if not (nav and shares):
        return None
    return {"date": nav.group(1), "nav": common.to_number(nav.group(2)), "shares": common.to_number(shares.group(1)),
            "assets": round(common.to_number(size.group(1)) * 1e6, 2) if size else None}


def to_row(fund, as_of, label, r, assets=None):
    name, weight, value = r[0].strip(), common.to_number(r[2]), common.to_number(r[4])
    cash = "CASH" in name.upper()
    if cash and value is None and weight is not None and assets:
        value = round(assets * weight / 100, 2)
    return common.holding_row(
        fund, as_of, label, name=name, ticker="" if cash else re.sub(r" ([A-Z])$", r".\1", r[1].strip()),   # "BRK B" is BRK.B
        ids=[] if cash else [r[6], r[7]], shares=None if cash else common.to_number(r[3]), market_value_usd=value,
        weight_pct=common.weight_to_pct(weight, is_fraction=False), currency="USD" if cash else "",
        line_type="cash" if cash else "stock")


def run():
    report = {"source": PAGE.format("{slug}") + "/holdings_download", "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(PAGE.format(SLUGS[fund]) + "/holdings_download")
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, holdings = read_holdings(r.content.decode("utf-8", "replace"))
            as_of = common.parse_date(label, ["%m/%d/%y"])
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.csv", r.content)
            p = common.get(PAGE.format(SLUGS[fund]))
            facts = read_page(p.text) if p.status_code == 200 else None
            same = facts and common.parse_date(facts["date"], ["%m/%d/%y"]) == as_of
            rows = [to_row(fund, as_of, label, h, facts["assets"] if same else None) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)
            if facts:
                stats.append(common.stats_row(
                    fund, common.parse_date(facts["date"], ["%m/%d/%y"]), facts["date"], shares_outstanding=facts["shares"],
                    net_assets_usd=facts["assets"], nav=facts["nav"], shares_method="reported", shares_margin="exact", source=COMPANY))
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
