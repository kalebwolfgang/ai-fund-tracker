"""TCW: one CSV per fund at a fixed address, overwritten daily.

File: https://www.tcw.com/data/portfolio/holdings/{TICKER}_hold.csv
  ETF Ticker, Date, ISIN, CUSIP, SEDOL, Ticker, Description, Security Type,
  Market Value, Maturity Date, Shares, Security Price, Asset Currency,
  Shares Outstanding, Total Net Assets, Market Value Weight ("8.2100%")
  Footnotes follow the holdings after a blank line; they are skipped.

DATE RULE: the Date column is the NEXT trading day. The file read at midday on
Dec 16 said 2026-12-16, but its prices were the Dec 15 close (AVGO matched
Alger's Dec 15 file). So as_of = the trading day before the Date column.

Shares Outstanding and Total Net Assets are on every row (exact).
"""

import csv
import io

from collector import common

COMPANY = "TCW"
URL = "https://www.tcw.com/data/portfolio/holdings/{}_hold.csv"

TYPE_MAP = {
    "COMMON STOCK": "stock",
    "PREFERRED STOCK": "stock",
    "ADR": "stock",
    "CASH": "cash",
    "MONEY MARKET": "money_market",
    "FUTURE": "future",
    "FUTURES": "future",
    "OPTION": "option",
    "TREASURY BILL": "bond",
}


def to_row(fund, as_of, label, r):
    sec_type = (r.get("Security Type") or "").strip().upper()
    name = r.get("Description") or ""
    line_type = TYPE_MAP.get(sec_type)
    currency = ""
    if sec_type == "OTHER" and "NET OTHER ASSETS" in name.upper():
        line_type = "cash"
    if line_type == "cash":
        currency = (r.get("Asset Currency") or "").strip() or "USD"
    is_cash = line_type == "cash"
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker="" if is_cash else (r.get("Ticker") or ""),
        ids=[] if is_cash else [r.get("ISIN"), r.get("CUSIP"), r.get("SEDOL")],
        shares=common.to_number(r.get("Shares")),
        market_value_usd=common.to_number(r.get("Market Value")),
        weight_pct=common.weight_to_pct(r.get("Market Value Weight"), is_fraction=False),
        currency=currency,
        line_type=line_type,
        security_type=sec_type,
    )


def run():
    report = {"source": URL.format("{TICKER}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(URL.format(fund))
            text = r.text.lstrip("﻿")
            if r.status_code != 200 or not text.startswith("ETF Ticker"):
                raise RuntimeError(f"holdings file not available (HTTP {r.status_code})")
            body = text.replace("\r\n", "\n").split("\n\n")[0]
            rows_in = [x for x in csv.DictReader(io.StringIO(body)) if (x.get("ETF Ticker") or "").strip() == fund]
            if not rows_in:
                raise RuntimeError("no lines for this fund in its file")
            label = rows_in[0]["Date"].strip()
            as_of = common.previous_trading_day(common.parse_date(label, ["%Y-%m-%d"]))
            common.save_raw(COMPANY, as_of, f"{fund}_hold.csv", text)

            rows = [to_row(fund, as_of, label, x) for x in rows_in]
            saved = common.save_holdings(fund, as_of, rows)

            first = rows_in[0]
            stats.append(common.stats_row(
                fund, as_of, label,
                shares_outstanding=common.to_number(first.get("Shares Outstanding")),
                net_assets_usd=common.to_number(first.get("Total Net Assets")),
                shares_method="reported", shares_margin="exact", source=COMPANY,
            ))

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} (label {label}) {types}; "
                f"shares out {first.get('Shares Outstanding')}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v]
    if problems:
        report["problems"] = problems
    return report
