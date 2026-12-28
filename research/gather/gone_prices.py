"""Daily prices of companies that failed, were bought or changed their number, which our price table leaves out. One time, by hand:
GitHub > Actions > Research data > script: gone_prices. Plain Python and SQL, no AI.

HOW. The SEC's failed-delivery files (public domain) list, for every stock with a failed delivery on a day, its closing price the trading day
before. Stocks funds own have one on most days. The files go on after a company leaves the exchange, so a collapse is in here to the end.
Copy: https://huggingface.co/datasets/XOOMAR/sec-fails-to-deliver

SAVES data/outside/gone_prices_{year}.csv.xz: day (the trading day the price is the close of), k (CUSIP), price. Raw: splits are not taken out, no dividends.
      data/outside/gone_companies.csv: k, symbols it had, name, first and last day, days with a price, most active funds that held it at once
Only stocks 5+ active US funds held at some time (data/sec_funds), whose CUSIP isn't in research/data/cusip_to_stock.pkl.
"""
import glob
import os
import pickle

import duckdb
import numpy as np
import pandas as pd
from huggingface_hub import hf_hub_download, snapshot_download

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "data", "outside")
with open(os.path.join(ROOT, "research", "data", "cusip_to_stock.pkl"), "rb") as f:
    have = set(pickle.load(f))
if not os.path.exists(os.path.join(ROOT, "data", "sec_funds", "moves.csv.xz")):
    os.system(f"cd {ROOT} && git sparse-checkout add data/sec_funds")
v = pd.read_csv(os.path.join(ROOT, "data", "sec_funds", "moves.csv.xz"))
v = v[(v.kind == "active") & (v.k.str.len() == 9)]
h = v.groupby("k").holders.max()
h = h[(h >= 5) & ~h.index.isin(have)]
print("missing stocks that 5+ active funds held:", len(h))
snapshot_download("XOOMAR/sec-fails-to-deliver", repo_type="dataset", local_dir="f", allow_patterns=["*.csv", "*.gz", "*.parquet"])
files = [p for p in glob.glob("f/**/*", recursive=True) if p.endswith((".csv", ".csv.gz"))]
db = duckdb.connect()
w = pd.DataFrame({"k": h.index})
db.register("w", w)
db.execute(f"""create table f as select try_cast(settlement_date as date) d, upper(cusip) k, upper(symbol) symbol, description, try_cast(price as double) p from read_csv({files}, all_varchar=true, header=true)
               where settlement_date >= '2018-01-01' and upper(cusip) in (select k from w)""")
db.execute(f"create table days as select distinct try_cast(settlement_date as date) d from read_csv({files}, all_varchar=true, header=true) where settlement_date >= '2017-12-15'")
days = sorted(pd.to_datetime(db.execute("select d from days where d is not null").df().d).dt.strftime("%Y-%m-%d"))
before = dict(zip(days[1:], days))                  # the settlement day before is the trading day before (bond holidays aside)
x = db.execute("select d, k, median(p) price from f where p > 0 group by 1, 2 order by 1, 2").df()
x["day"] = pd.to_datetime(x.d).dt.strftime("%Y-%m-%d").map(before)
x = x.dropna(subset=["day"])
for y in range(2017, 2027):
    g = x[x.day.str[:4] == str(y)][["day", "k", "price"]]
    if len(g):
        p = os.path.join(OUT, f"gone_prices_{y}.csv.xz")
        g.to_csv(p, index=False, lineterminator="\n", float_format="%.8g", compression={"method": "xz", "preset": 9})
        print(y, len(g), g.k.nunique(), round(os.path.getsize(p) / 1e6, 2), "MB")
c = db.execute("select k, string_agg(distinct symbol, ' ') symbols, mode(description) as company from f group by 1").df().set_index("k")
c["first"], c["last"], c["days"] = x.groupby("k").day.min(), x.groupby("k").day.max(), x.groupby("k").size()
c["most_funds"] = h
c.sort_values("most_funds", ascending=False).to_csv(os.path.join(OUT, "gone_companies.csv"), lineterminator="\n")
n = c.dropna(subset=["days"]).copy()
n["span"] = [np.searchsorted(days, b) - np.searchsorted(days, a) + 1 for a, b in zip(n["first"], n["last"])]
for lo, hi in ((5, 20), (20, 50), (50, 100), (100, 999)):
    g = n[(n.most_funds >= lo) & (n.most_funds < hi)]
    print(f"held by {lo}-{hi} funds: {len(g)} stocks, usual share of days with a price {(g.days / g.span).median():.0%}, worst tenth {(g.days / g.span).quantile(.1):.0%}")
print("no price at all:", len(h) - len(n))
print(n.sort_values("most_funds", ascending=False).head(12).to_string())
