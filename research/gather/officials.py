"""Trades reported by members of Congress, House and Senate, for testing ideas. One time, by hand:
GitHub > Actions > Research data > script: officials. Plain Python and SQL, no AI.

WHERE FROM. An open copy (CC0) of the reports on disclosures-clerk.house.gov and efdsearch.senate.gov:
  https://huggingface.co/datasets/ZipLime/congress-trading
TERMS. The law on these reports (5 U.S.C. 13107(c)) forbids using them for any commercial purpose except by news media, for credit
ratings, or to ask for money. The Senate site makes visitors agree to that. Here they are used for research with pretend money only.
Settle whether trading real money on them is allowed before anyone does it.

SAVES data/outside/officials_trades.csv.xz, one line per reported trade, reports from 2012 on:
  filed      the day the report reached the clerk. Use this for tests, never `traded`. Only the day is known, not the hour, so count it from the next trading day
  noticed    the day the member heard of the trade. NOT when it became public
  form       ptr = the quick report (due within 45 days), annual_b = the yearly list, over a year late
  replaced   the trade line that repeats or corrects this one. Leave those lines out to count each trade once
  low, high  the dollar range on the form. Exact amounts are never reported. high is blank for "over $50 million"
and data/outside/officials_reports.csv.xz, one line per report, also those nobody could read (scans on paper)
"""
import os

import duckdb
import pandas as pd
from huggingface_hub import snapshot_download

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "outside")
snapshot_download("ZipLime/congress-trading", repo_type="dataset", local_dir="w5", allow_patterns=["data/trades/*", "data/filings/*"])
db = duckdb.connect()
x = db.execute("""select filing_date filed, transaction_date traded, notification_date noticed, source_form form, chamber, member_name member, bioguide_id member_id, party, state_district seat, owner, ticker, ticker_source,
                    substr(asset_name, 1, 80) asset, asset_category kind, transaction_type what, min_amount_usd low, max_amount_usd high, option_type, strike_price strike, expiration_date expires, amount_quality amount_ok, date_quality date_ok,
                    superseded_by replaced, id, filing_id report from read_parquet('w5/data/trades/*.parquet', union_by_name=true) order by filing_date, id""").df()
f = db.execute("""select filing_id report, chamber, filing_type, member_first, member_last, bioguide_id member_id, filing_date filed, extract_status read_ok, n_rows trades, pdf_class, source_url url
                  from read_parquet('w5/data/filings/*.parquet') where filing_type ilike '%ptr%' or filing_type ilike '%periodic%' or n_rows > 0 order by filing_date""").df()
for d, cols in ((x, ("filed", "traded", "noticed", "expires")), (f, ("filed",))):
    for c in cols:
        d[c] = pd.to_datetime(d[c], errors="coerce").dt.strftime("%Y-%m-%d")
for d, name in ((x, "officials_trades"), (f, "officials_reports")):
    p = os.path.join(OUT, name + ".csv.xz")
    d.to_csv(p, index=False, lineterminator="\n", float_format="%.10g", compression={"method": "xz", "preset": 9})
    print(name, len(d), round(os.path.getsize(p) / 1e6, 2), "MB", d.filed.min(), d.filed.max())
print(f.filing_type.value_counts().to_string()); print(f.read_ok.value_counts().to_string())
