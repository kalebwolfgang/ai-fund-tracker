"""The quarterly reports of the largest companies, as text (Dec 29, 2026).      python research/gather/reports.py look TICKER | get
The SEC's own site refuses our GitHub computers (sec_try.py), so this reads an open copy: huggingface.co/datasets/BatuhanECB/sec-filings-forward-return-2026, table "corpus" (8-K, 10-Q and 10-K text of about 610 current large US companies, 2000 on; the filing text is public record, given on under CC0).
get: SAVES data/long/reports/TICKER.csv.xz for each company of data/labels/largest50.csv: accession, form, day, period, chars, text (8-K: only those that report results; 10-Q and 10-K: only the part where management explains the quarter, MD&A)."""
import os
import sys

import duckdb
from huggingface_hub import hf_hub_download

N = "BatuhanECB/sec-filings-forward-return-2026"; files = [hf_hub_download(N, f"data/corpus/{p}.parquet", repo_type="dataset") for p in ("train", "validation", "test")]; db = duckdb.connect(); src = f"read_parquet({files!r})"
if sys.argv[1] == "look":
    print(open(hf_hub_download(N, "README.md", repo_type="dataset"), encoding="utf-8").read()[2500:9000]); print(open(hf_hub_download(N, "NOTICE.md", repo_type="dataset"), encoding="utf-8").read()[:2500])
    print(db.execute(f"describe select * from {src}").fetchall()); print(db.execute(f"select form, count(*), min(file_date), max(file_date), median(length(text)) from {src} group by 1").fetchall())
    t = sys.argv[2]; print(db.execute(f"select form, year(file_date::date) y, count(*), median(length(text))::int from {src} where ticker = '{t}' group by 1, 2 order by 1, 2").fetchall())
    r = db.execute(f"select accession, form, file_date, length(text), text from {src} where ticker = '{t}' and form like '8-K%' and (text ilike '%results of operations and financial condition%' or text ilike '%item 2.02%' or text ilike '%item 12.%') order by file_date").fetchall(); print(len(r), "8-K with results")
    for x in (r[0], r[len(r) // 2], r[-1]):
        print("\n#####", x[:4]); print(x[4][:7000])
    print(db.execute(f"select ticker, count(*) from {src} where ticker in ('AAPL','GOOGL','GOOG','MSFT','NVDA','AMZN','AVGO','META','TSLA','LLY','BRK-B','BRK.B','WMT','V','MU','JPM','AMD','XOM','JNJ','MA','CSCO','ABBV','PLTR','COST','CVX','PANW','PG','KO','GE','ORCL','MRK','HD','BAC','UNH','INTC','ANET','PM','RTX','TMO','IBM','CAT','TXN','MS','CRWD','NFLX','AMGN','WFC','LIN','GS','AMAT','DIS','AXP','C','TSM','ASML') group by 1 order by 1").fetchall())
