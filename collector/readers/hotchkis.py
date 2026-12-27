"""Hotchkis & Wiley: one CSV with its share-class ETFs, and a small one with each ETF's price.

Holdings: https://hwetfs.filepoint.live/assets/data/FilepointHotchkis.40H6.HW_Total_ETF_Holdings.csv
Price:    https://hwetfs.filepoint.live/assets/data/FilepointHotchkis.40H6.H6_DailyNAV.csv

The file names never change; they are overwritten each night, so each run saves a dated copy.
Same "Filepoint" format and next-day date rule as Roundhill and Amplify (filepoint.py):
the file dated 12/28/2026 carries Dec 24 closing prices (36 of 36 stocks that other
companies' Dec 24 files hold match; checked Dec 27, 2026).

SHARES OUTSTANDING: the ETF is one share class of an older mutual fund, and the holdings are the
WHOLE fund's. The file's SharesOutstanding adds up both kinds of shares, which are worth
different amounts ($68 and $24), so it can't be used. Estimate = the whole fund's NetAssets /
the ETF's NAV of the same day: the fund's size counted in ETF shares. The NAV is rounded to
1 cent and is posted the next morning, so the evening run waits for it.
"""

import csv
import io
import math

from collector import common
from collector.readers import filepoint

COMPANY = "Hotchkis & Wiley"
SITE = "https://hwetfs.filepoint.live/assets/data/"
URL = SITE + "FilepointHotchkis.40H6.HW_Total_ETF_Holdings.csv"
NAVS = SITE + "FilepointHotchkis.40H6.H6_DailyNAV.csv"


def read_navs(text):
    """{fund: (day, NAV)}"""
    out = {}
    for r in csv.DictReader(io.StringIO(text.lstrip("\ufeff"))):
        nav = common.to_number(r.get("NAV"))
        if nav and r.get("Rate Date"):
            out[r["Fund Ticker"].strip()] = (common.parse_date(r["Rate Date"].strip(), ["%m/%d/%Y"]), nav)
    return out


def share_count(row, navs):
    """(stats row or None, note) for one fund, from any of its holdings lines."""
    fund, label = row["Account"].strip(), row["Date"].strip()
    as_of = common.previous_trading_day(common.parse_date(label, ["%m/%d/%Y"]))
    size, (day, nav) = common.to_number(row.get("NetAssets")), navs.get(fund, (None, None))
    if common.stats_current(fund, as_of):
        return None, "shares outstanding already saved for this day"
    if not nav or not size:
        return None, "shares outstanding NOT estimated"
    if day != as_of:
        return None, f"shares outstanding waiting: the NAV is for {day}"
    shares = size / nav
    margin = int(math.ceil(shares * 0.005 / nav / 100) * 100)
    return common.stats_row(
        fund, as_of, label, shares_outstanding=round(shares), net_assets_usd=size, nav=nav, shares_method="estimated",
        shares_margin=f"+/- {margin:,} shares", source=f"{COMPANY} (whole fund's assets / ETF NAV)"), f"estimated shares out {shares:,.0f} +/- {margin:,}"


def run():
    r = common.get(URL)
    if r.status_code != 200 or not r.text.lstrip("\ufeff").startswith("Date,Account"):
        raise RuntimeError(f"Hotchkis & Wiley file not available (HTTP {r.status_code})")
    wanted = set(common.funds_for(COMPANY))
    report = filepoint.collect(COMPANY, URL, r.text, wanted, share_counts=False)
    p = common.get(NAVS)
    navs = read_navs(p.text) if p.status_code == 200 else {}
    first = {}
    for row in csv.DictReader(io.StringIO(r.text.lstrip("\ufeff"))):
        if (row.get("Account") or "").strip() in wanted:
            first.setdefault(row["Account"].strip(), row)
    stats = []
    for fund, row in sorted(first.items()):
        s, note = share_count(row, navs)
        stats += [s] if s else []
        report["funds"][fund] += "; " + note
        if "NOT estimated" in note:
            report.setdefault("problems", []).append(fund)
    report["stats_rows_added"] = common.save_stats(stats)
    return report
