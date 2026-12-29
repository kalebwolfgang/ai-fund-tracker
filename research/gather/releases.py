"""Earnings press releases of the largest companies, whole text (Dec 29, 2026).      python research/gather/releases.py look | find | get
From an open copy of the SEC's filings, Apache-2.0: huggingface.co/datasets/TeraflopAI/SEC-EDGAR (made with datamule by John Friedman, Teraflop AI and Eventual)."""
import json
import os
import sys
import time

import duckdb
from huggingface_hub import HfApi

N = "TeraflopAI/SEC-EDGAR"; db = duckdb.connect(); db.execute("install httpfs; load httpfs"); f = sorted(x for x in HfApi().list_repo_files(N, repo_type="dataset") if x.startswith("8-K/")); print(len(f), "8-K files", f[:2])
u = lambda x: f"hf://datasets/{N}/{x}"
if sys.argv[1] == "look":
    t = time.time(); print(db.execute(f"describe select * from read_parquet('{u(f[0])}')").fetchall()); print(db.execute(f"select row_group_id, any_value(row_group_num_rows) from parquet_metadata('{u(f[0])}') group by 1 order by 1").fetchall()[:20])
    c = [x[0] for x in db.execute(f"describe select * from read_parquet('{u(f[0])}')").fetchall()]; small = [x for x in c if x not in ("content", "text")]; print(small)
    for r in db.execute(f"select {', '.join(chr(34) + x + chr(34) for x in small)} from read_parquet('{u(f[0])}') limit 3").fetchall():
        print([str(v)[:1500] for v in r])
    print("seconds", time.time() - t); print(db.execute(f"select min(\"metadata_filing-date\"), max(\"metadata_filing-date\"), count(*) from read_parquet('{u(f[0])}')").fetchall(), time.time() - t)
    r = db.execute(f"select text from read_parquet('{u(f[0])}') where text ilike '%results of operations and financial condition%' limit 2").fetchall(); [print("\n#####", len(x[0]), x[0][:1500], "\n.....\n", x[0][len(x[0]) // 2:len(x[0]) // 2 + 1200]) for x in r]; print(time.time() - t)
