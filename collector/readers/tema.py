"""Tema: a dated holdings file per fund, plus fund numbers on the fund page.

Page: https://temaetfs.com/{ticker, lower case}
  Links the newest file, and shows AUM, shares outstanding (exact) and NAV, each "As of" a date.
File: https://temaetfs.com/hubfs/Website/Holdings/{TICKER}-holdings-{MMDDYYYY}.csv
  holdings_date, ticker, cusip, proper_name, shares, market_value, percent_of_nav (0.19 = 19%),
  is_cash, country, sector.

DATE RULE: only the NEWEST file is what its name says. Each evening Tema writes the new day's file
and also overwrites the one before it with the same lines, changing only the date column. So a file
that isn't the newest really holds the NEXT trading day. Checked Dec 21, 2026 by price: Rocket Lab is
at 61.12 (its Dec 21 close) in both the 12/21 and 12/18 files, at 59.93 (Dec 18) in the 12/17 file
and at 56.75 (Dec 17) in the 12/16 file. The link on the page can point to the older one, so it
isn't used. In the evening there is a gap: the old file already holds the new day, but the new day's
own file isn't up yet (seen three evenings in a row, Dec 22 to 24, 2026). So a "newest" file that
differs from what was saved for its day is left for the next run, unless other companies' prices
prove which day it is. The upside: a missed day can still be fetched, from the file named one trading day earlier.
(data/raw/Tema/2026-12-18/NASA_holdings.csv, the first download, is really Dec 21.)

SpaceX held through a special purpose vehicle ("SPACEX SPV EXPOSURE") is joined to the listed
stock by company_links.csv and marked restricted, as for the other funds.
"""
import csv
import io
import os
import re

from collector import common, daycheck

COMPANY = "Tema"
PAGE = "https://temaetfs.com/{}"
FILE = "https://temaetfs.com/hubfs/Website/Holdings/{}-holdings-{}.csv"
DATE = r"([A-Z][a-z]+ \d{1,2}, \d{4})"


REFILL = 5                # missed trading days that are filled in from older files


def fetch(fund, named):
    r = common.get(FILE.format(fund, named.strftime("%m%d%Y")))
    ok = r.status_code == 200 and r.text.lstrip("\ufeff").startswith("holdings_date")
    return r if ok else None


def newest(fund):
    """(day, file) for the newest file."""
    d = common.today_eastern()
    if not common.is_trading_day(d):
        d = common.previous_trading_day(d)
    for _ in range(6):
        r = fetch(fund, d)
        if r:
            return d, r
        d = common.previous_trading_day(d)
    raise RuntimeError("no holdings file found for the last 6 trading days")


def parse(fund, as_of, r):
    return [to_row(fund, as_of, x["holdings_date"], x) for x in csv.DictReader(io.StringIO(r.text.lstrip("\ufeff")))]


def save(fund, as_of, r):
    common.save_raw(COMPANY, as_of, f"{fund}_holdings.csv", r.content)
    rows = parse(fund, as_of, r)
    return rows, common.save_holdings(fund, as_of, rows)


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
            day, r = newest(fund)
            path, early = common.holdings_path(fund, day), ""
            if os.path.exists(path):
                rows = parse(fund, day, r)
                with open(path, newline="", encoding="utf-8") as f:
                    if common._shape(csv.DictReader(f)) != common._shape(rows):
                        real = daycheck.real_day(COMPANY, day, rows)
                        early = "" if real > day else f"; the file for {day} already holds a newer day, left for the next run"
                        day = max(day, real)
            if early:
                saved = False
            else:
                rows, saved = save(fund, day, r)
            filled, d = [], day
            for _ in range(REFILL):
                d = common.previous_trading_day(d)
                if not os.path.exists(common.holdings_path(fund, d)):
                    old = fetch(fund, common.previous_trading_day(d))
                    if old:
                        save(fund, d, old)
                        filled.append(d.isoformat())

            page = common.get(PAGE.format(fund.lower()))
            html = page.text if page.status_code == 200 else ""
            got = page_numbers(common.page_text(html)) if html else None
            note = "shares outstanding NOT found"
            if got:
                d, shares, assets, nav = got
                stats.append(common.stats_row(fund, d, d.isoformat(), shares_outstanding=shares, net_assets_usd=assets, nav=nav,
                                              shares_method="reported", shares_margin="exact", source=f"{COMPANY} fund page"))
                note = f"shares out {shares:,.0f} for {d}, NAV {nav}"
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {day}, weights {weights:.2f}%; {note}{early}" + (f"; filled in {', '.join(filled)}" if filled else "")
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
