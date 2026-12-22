"""Tema: a dated holdings file per fund, plus fund numbers on the fund page.

Page: https://temaetfs.com/{ticker, lower case}
  Links the newest file, and shows AUM, shares outstanding (exact) and NAV, each "As of" a date.
File: https://temaetfs.com/hubfs/Website/Holdings/{TICKER}-holdings-{MMDDYYYY}.csv
  holdings_date, ticker, cusip, proper_name, shares, market_value, percent_of_nav (0.19 = 19%),
  is_cash, country, sector. If the page's link can't be read, the last few days are tried by name.

DATE RULE: same day. The file dated 2026-12-18 has SpaceX at 154.00 and Rocket Lab at 59.93,
the Dec 18 closes in other funds' files (checked Dec 21, 2026).

SpaceX held through a special purpose vehicle ("SPACEX SPV EXPOSURE") is joined to the listed
stock by company_links.csv and marked restricted, as for the other funds.
"""
import csv
import io
import re

from collector import common

COMPANY = "Tema"
PAGE = "https://temaetfs.com/{}"
FILE = "https://temaetfs.com/hubfs/Website/Holdings/{}-holdings-{}.csv"
DATE = r"([A-Z][a-z]+ \d{1,2}, \d{4})"


def file_days(fund, page_html):
    """Days to try: the one the page links, then the last six trading days."""
    days = [common.parse_date(x, ["%m%d%Y"]) for x in re.findall(fund + r"-holdings-(\d{8})\.csv", page_html)]
    d = common.today_eastern()
    recent = [d] if common.is_trading_day(d) else []
    while len(recent) < 6:
        d = common.previous_trading_day(d)
        recent.append(d)
    return list(dict.fromkeys(sorted(set(days), reverse=True) + recent))


def to_row(fund, as_of, label, r):
    cash = r["is_cash"].strip() == "1"
    spv = "SPV" in r["proper_name"].upper()
    return common.holding_row(
        fund, as_of, label, name=r["proper_name"], ticker="" if cash or spv else r["ticker"],
        ids=[] if cash else [r["cusip"]], shares=common.to_number(r["shares"]),
        market_value_usd=common.to_number(r["market_value"]),
        weight_pct=common.weight_to_pct(r["percent_of_nav"], is_fraction=True), line_type="cash" if cash else None)


def page_numbers(text):
    """(day, shares outstanding, AUM, NAV) from the page."""
    m = re.search(r"Fund Details\s+(?:#*\s*)?As of " + DATE, text)
    if not m:
        return None
    part = text[m.end():m.end() + 1200]
    out = re.search(r"Shares Outstanding\s+([\d,]+)", part)
    aum = re.search(r"\bAUM\s+\$([\d,]+)", part)
    if not out:
        return None
    day = common.parse_date(m.group(1), ["%B %d, %Y"])
    assets = common.to_number(aum.group(1)) if aum else None
    shares = common.to_number(out.group(1))
    return day, shares, assets, round(assets / shares, 4) if assets else None


def run():
    report = {"source": PAGE, "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            page = common.get(PAGE.format(fund.lower()))
            html = page.text if page.status_code == 200 else ""
            for day in file_days(fund, html):
                r = common.get(FILE.format(fund, day.strftime("%m%d%Y")))
                if r.status_code == 200 and r.text.lstrip("\ufeff").startswith("holdings_date"):
                    break
            else:
                raise RuntimeError(f"no holdings file found (page HTTP {page.status_code}, last file HTTP {r.status_code})")
            lines = list(csv.DictReader(io.StringIO(r.text.lstrip("\ufeff"))))
            label = lines[0]["holdings_date"]
            as_of = common.parse_date(label, ["%Y-%m-%d", "%m/%d/%Y"])
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.csv", r.content)
            rows = [to_row(fund, as_of, label, x) for x in lines]
            saved = common.save_holdings(fund, as_of, rows)

            got = page_numbers(common.page_text(html)) if html else None
            note = "shares outstanding NOT found"
            if got:
                d, shares, assets, nav = got
                stats.append(common.stats_row(fund, d, d.isoformat(), shares_outstanding=shares, net_assets_usd=assets, nav=nav,
                                              shares_method="reported", shares_margin="exact", source=f"{COMPANY} fund page"))
                note = f"shares out {shares:,.0f} for {d}, NAV {nav}"
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of}, weights {weights:.2f}%; {note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
