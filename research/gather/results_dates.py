"""The minute each company announced its results (8-K, item 2.02), usually days before the full report. Goes with company_results.py.
By hand: GitHub > Actions > Research data > script: results_dates. Plain Python and SQL, no AI.

From the open copy of SEC filings (Apache 2.0): https://huggingface.co/datasets/ZipLime/earnings-calendar
SAVES data/outside/results_dates.csv.xz: cik, public (New York time), form, items, ticker the company had then. 2017 on.
"""
import os

import duckdb
import pandas as pd
from huggingface_hub import snapshot_download

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "outside")
snapshot_download("ZipLime/earnings-calendar", repo_type="dataset", local_dir="w3", allow_patterns=["data/announcements/*"])
db = duckdb.connect()
db.execute("set timezone='America/New_York'")
m = pd.read_csv(os.path.join(OUT, "results_companies.csv"), dtype=str)
db.register("m", m[["cik"]].drop_duplicates())
x = db.execute("""select cik, strftime(announced_at, '%Y-%m-%d %H:%M') public, form, items, ticker from read_parquet('w3/data/announcements/*.parquet')
                  where cik in (select cik from m) and announced_at >= timestamptz '2017-01-01' order by cik, public""").df()
x.to_csv(os.path.join(OUT, "results_dates.csv.xz"), index=False, lineterminator="\n", compression={"method": "xz", "preset": 9})
print(len(x), "announcements |", x.cik.nunique(), "companies |", x.public.min(), "to", x.public.max())
print(x.groupby(x.public.str[:4]).agg(n=("cik", "size"), companies=("cik", "nunique")).to_string())
print(x[x.public >= "2026"].groupby(x.public.str[:7]).size().to_string())
