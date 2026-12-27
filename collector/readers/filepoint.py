"""Shared reader for the "Filepoint" holdings CSV used by Roundhill and Amplify.

Both companies use the same fund administrator, so their files look the same:
  Date, Account, StockTicker, CUSIP, SecurityName, Shares, Price, MarketValue,
  Weightings, NetAssets, SharesOutstanding, CreationUnits, MoneyMarketFlag

DATE RULE: the Date column is the NEXT trading day's basket. The file posted
the evening of Dec 15 says 12/16/2026, but it shows holdings at the Dec 15
close. So as_of = the trading day before the Date column.

The CUSIP column holds a CUSIP for US stocks, a SEDOL for foreign ones, and a
made-up code for swaps; each is sorted into the right column by its shape.
Weightings may be written as "10.26%" or 10.26; both mean percent.
SharesOutstanding and NetAssets are reported exactly.
"""

import csv
import io

from collector import common


def collect(company, url, text, wanted, share_counts=True):
    """Turn one Filepoint file into standard holdings and stats rows (share_counts=False: the
    reader works out the share count itself)."""
    by_fund = {}
    for row in csv.DictReader(io.StringIO(text.lstrip("﻿"))):
        fund = (row.get("Account") or "").strip()
        if fund in wanted:
            by_fund.setdefault(fund, []).append(row)

    report = {"source": url, "funds": {}}
    stats = []
    kept_lines = []
    raw_as_of = None

    for fund in sorted(wanted):
        rows = by_fund.get(fund)
        if not rows:
            report["funds"][fund] = "missing from file"
            continue

        label = rows[0]["Date"].strip()
        as_of = common.previous_trading_day(common.parse_date(label, ["%m/%d/%Y"]))
        raw_as_of = raw_as_of or as_of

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
        try:
            saved = common.save_holdings(fund, as_of, holdings)
        except common.IncompleteFile as e:
            report["funds"][fund] = f"FAILED: {e}"
            continue
        kept_lines.extend(rows)

        if share_counts:
            first = rows[0]
            stats.append(common.stats_row(
                fund, as_of, label,
                shares_outstanding=common.to_number(first.get("SharesOutstanding")),
                net_assets_usd=common.to_number(first.get("NetAssets")),
                shares_method="reported", shares_margin="exact", source=company,
            ))
        types = {}
        for h in holdings:
            types[h["line_type"]] = types.get(h["line_type"], 0) + 1
        report["funds"][fund] = (
            f"{'saved' if saved else 'already had'} {len(holdings)} lines for {as_of} "
            f"(label {label}) {types}"
        )

    # Keep a copy of just our funds' lines from the original file.
    if kept_lines and raw_as_of:
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(kept_lines[0].keys()))
        w.writeheader()
        w.writerows(kept_lines)
        common.save_raw(company, raw_as_of, url.rsplit("/", 1)[-1], buf.getvalue())

    report["stats_rows_added"] = common.save_stats(stats)
    missing = [f for f, v in report["funds"].items() if v == "missing from file" or v.startswith("FAILED")]
    if missing:
        report["problems"] = missing
    return report
