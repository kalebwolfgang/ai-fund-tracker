"""Alger: one CSV per fund; the file name never changes (overwritten daily).

File: https://www.alger.com/AlgerETFDailyHoldings/Daily_Holdings_{fund name}.csv
  Product Short Name, Effective Date, Ticker, CUSIP, Security Description,
  Quantity, Market Value, Percentage Weight ("7.13 %")

DATE RULE: same-day labeling. Effective Date 12/15/2026 = holdings at the
Dec 15 close (checked: META and NVDA prices match other funds' Dec 15 files).
The file is posted with about a one-day delay, so the evening run often sees
the day before.

Shares outstanding: https://www-sse-rem.alger.com/ProductPages/?productCode={code}&vehicle=ETF
  A data page with sfpEffDate, sfpNetAssetValue, sfpTotalNetAssets and
  sfpSharesOutstanding (e.g. 13962500.0200; rounded to whole shares).
  NOTE: this page can lag several days behind the holdings file, so the stats
  row is filed under the page's own date (sfpEffDate), not the holdings date.
"""

import csv
import datetime as dt
import io
import re

from collector import common

COMPANY = "Alger"
CSV_URL = "https://www.alger.com/AlgerETFDailyHoldings/Daily_Holdings_{}.csv"
STATS_URL = "https://www-sse-rem.alger.com/ProductPages/?productCode={}&vehicle=ETF"

FUNDS = {
    "ALAI": ("Alger_AI_Enablers_%26_Adopters_ETF", "2494"),
    "CNEQ": ("Alger_Concentrated_Equity_ETF", "2495"),
    "ATFV": ("Alger_35_ETF", "2489"),
    "FRTY": ("Alger_Mid_Cap_40_ETF", "2490"),
    "INVN": ("Alger_Russell_Innovation_ETF", "2496"),
}


def read_stats(code):
    r = common.get(STATS_URL.format(code))
    if r.status_code != 200:
        return {}
    t = r.text
    so_at = t.find('"sfpSharesOutstanding"')
    if so_at < 0:
        return {}
    start = t.rfind('"sfpEffDate"', 0, so_at)
    block = t[start:so_at + 60]
    out = {}
    m = re.search(r'"sfpEffDate":"\\?/Date\((\d+)\)', block)
    if m:
        # /Date(ms)/ is midnight New York time (05:00 UTC), so the UTC date is right.
        out["as_of"] = dt.datetime.utcfromtimestamp(int(m.group(1)) / 1000).date()
        out["label"] = f"/Date({m.group(1)})/"
    for key, field in (("sfpSharesOutstanding", "so"), ("sfpNetAssetValue", "nav"), ("sfpTotalNetAssets", "na")):
        m = re.search(r'"%s":(-?[\d.]+)' % key, block)
        if m:
            out[field] = float(m.group(1))
    if "so" in out:
        out["so"] = round(out["so"])
    return out


def to_row(fund, as_of, label, r):
    name = r.get("Security Description") or ""
    ticker = (r.get("Ticker") or "").strip()
    cusip = (r.get("CUSIP") or "").strip()
    line_type = currency = None
    if not ticker and not cusip:
        c = common.currency_from_name(name)
        if c or name.strip().upper() in ("CASH", "CASH & EQUIVALENTS", "OTHER ASSETS & LIABILITIES"):
            line_type, currency = "cash", c or "USD"
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=[cusip],
        shares=common.to_number(r.get("Quantity")),
        market_value_usd=common.to_number(r.get("Market Value")),
        weight_pct=common.weight_to_pct(r.get("Percentage Weight"), is_fraction=False),
        currency=currency or "",
        line_type=line_type,
    )


def run():
    report = {"source": CSV_URL.format("{fund name}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            slug, code = FUNDS[fund]
            url = CSV_URL.format(slug)
            r = common.get(url)
            text = r.text.lstrip("\ufeff")
            if r.status_code != 200 or not text.startswith("Product Short Name"):
                raise RuntimeError(f"holdings file not available (HTTP {r.status_code})")
            rows_in = [x for x in csv.DictReader(io.StringIO(text)) if (x.get("Product Short Name") or "").strip() == fund]
            if not rows_in:
                raise RuntimeError("no lines for this fund in its file")
            label = rows_in[0]["Effective Date"].strip()
            as_of = common.parse_date(label, ["%m/%d/%Y"])
            common.save_raw(COMPANY, as_of, f"Daily_Holdings_{fund}.csv", text)

            rows = [to_row(fund, as_of, label, x) for x in rows_in]
            saved = common.save_holdings(fund, as_of, rows)

            s = read_stats(code)
            if s.get("so") and s.get("as_of"):
                stats.append(common.stats_row(
                    fund, s["as_of"], s["label"],
                    shares_outstanding=s["so"],
                    net_assets_usd=s.get("na"),
                    nav=s.get("nav"),
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {s['so']:,.0f} as of {s['as_of']}"
            else:
                so_note = "shares outstanding NOT found"

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
