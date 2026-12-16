"""Roundhill: one daily CSV covers every Roundhill fund.

https://www.roundhillinvestments.com/assets/data/FilepointRoundhill.40RU.RU_Holdings_MMDDYYYY.csv

DATE RULE: the file's Date column is the NEXT trading day's basket (the file
posted on the evening of Dec 15 says 12/16/2026). So the holdings reflect the
close of the trading day before that label:  as_of = previous trading day.

SHARES OUTSTANDING: reported exactly in the file (SharesOutstanding column).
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

        label = rows[0]["Date"].strip()
        as_of = common.previous_trading_day(common.parse_date(label, ["%m/%d/%Y"]))

        if not raw_saved:
            common.save_raw(COMPANY, as_of, url.rsplit("/", 1)[-1], text)
            raw_saved = True

        holdings = [
            common.holding_row(
                fund, as_of, label,
                name=r.get("SecurityName"),
                ticker=r.get("StockTicker"),
                ids=[r.get("CUSIP")],
                shares=common.to_number(r.get("Shares")),
                market_value_usd=common.to_number(r.get("MarketValue")),
                weight_pct=common.weight_to_pct(r.get("Weightings"), is_fraction=False),
                money_market_flag=r.get("MoneyMarketFlag"),
            )
            for r in rows
        ]
        saved = common.save_holdings(fund, as_of, holdings)

        first = rows[0]
        stats.append(common.stats_row(
            fund, as_of, label,
            shares_outstanding=common.to_number(first.get("SharesOutstanding")),
            net_assets_usd=common.to_number(first.get("NetAssets")),
            shares_method="reported", shares_margin="exact", source=COMPANY,
        ))
        types = {}
        for h in holdings:
            types[h["line_type"]] = types.get(h["line_type"], 0) + 1
        report["funds"][fund] = (
            f"{'saved' if saved else 'already had'} {len(holdings)} lines for {as_of} "
            f"(label {label}) {types}"
        )

    report["stats_rows_added"] = common.save_stats(stats)
    return report
