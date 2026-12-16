"""Roundhill: one daily CSV covers every Roundhill fund.

https://www.roundhillinvestments.com/assets/data/FilepointRoundhill.40RU.RU_Holdings_MMDDYYYY.csv

The date in the file name is the day it was posted. The Date column inside is
the holdings date (usually the next trading day's basket). See DATA_SOURCES.md.
"""

import csv
import datetime as dt
import io

from collector import common

COMPANY = "Roundhill"
URL = "https://www.roundhillinvestments.com/assets/data/FilepointRoundhill.40RU.RU_Holdings_{}.csv"


def fetch():
    """Find the newest posted file (today, or up to 6 days back)."""
    day = common.today_eastern()
    for back in range(7):
        d = day - dt.timedelta(days=back)
        url = URL.format(d.strftime("%m%d%Y"))
        r = common.get(url)
        if r.status_code == 200 and r.text.startswith("Date,Account"):
            return url, r.text
    raise RuntimeError("No Roundhill holdings file found in the last 7 days")


def run():
    wanted = set(common.funds_for(COMPANY))
    url, text = fetch()

    by_fund = {}
    for row in csv.DictReader(io.StringIO(text)):
        fund = (row.get("Account") or "").strip()
        if fund in wanted:
            by_fund.setdefault(fund, []).append(row)

    report = {"source": url, "funds": {}}
    stats = []
    raw_saved = False

    for fund in sorted(wanted):
        rows = by_fund.get(fund)
        if not rows:
            report["funds"][fund] = "missing from file"
            continue

        as_of = common.parse_date(rows[0]["Date"], ["%m/%d/%Y"])
        if not raw_saved:
            common.save_raw(COMPANY, as_of, url.rsplit("/", 1)[-1], text)
            raw_saved = True

        holdings = [
            {
                "fund": fund,
                "as_of": as_of,
                "ticker": r.get("StockTicker", "").strip(),
                "name": r.get("SecurityName", "").strip(),
                "identifier": r.get("CUSIP", "").strip(),
                "shares": common.to_number(r.get("Shares")),
                "market_value": common.to_number(r.get("MarketValue")),
                "weight": common.to_number(r.get("Weightings")),
            }
            for r in rows
        ]
        saved = common.save_holdings(fund, as_of, holdings)

        first = rows[0]
        stats.append(
            {
                "fund": fund,
                "as_of": as_of,
                "shares_outstanding": common.to_number(first.get("SharesOutstanding")),
                "net_assets": common.to_number(first.get("NetAssets")),
                "nav": "",
                "shares_method": "reported",
                "source": COMPANY,
            }
        )
        report["funds"][fund] = (
            f"{'saved' if saved else 'already had'} {len(holdings)} holdings for {as_of}"
        )

    report["stats_rows_added"] = common.save_stats(stats)
    return report
