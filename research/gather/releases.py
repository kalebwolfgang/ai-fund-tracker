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
import pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); OUT = os.path.join(ROOT, "data", "long", "reports", "")
if sys.argv[1] == "find":
    """Every 8-K of the 50 companies: when, which attachments, in which file. SAVES data/long/reports/list.csv"""
    os.makedirs(OUT, exist_ok=True); L = pd.read_csv(os.path.join(ROOT, "data", "labels", "largest50.csv"), dtype=str); k = {c.zfill(10): t for t, cs in zip(L.ticker, L.ciks) for c in cs.split()}; ks = ", ".join(f"'{c}'" for c in k); rows = []
    for i, x in enumerate(f):
        for n in range(4):
            try:
                rows += [(x, *r) for r in db.execute(f"""select "metadata_accession-number", "metadata_filing-date", metadata_period, json_extract_string(metadata_filer, '$."company-data".cik') cik, metadata_documents, length(text) from read_parquet('{u(x)}')
                    where json_extract_string(metadata_filer, '$."company-data".cik') in ({ks}) or regexp_matches(metadata_filer, '{"|".join(k)}')""").fetchall()]; break
            except Exception as e:
                print(x, repr(e)[:150], flush=True); time.sleep(15)
        if i % 20 == 0:
            print(i, len(rows), flush=True)
    d = pd.DataFrame(rows, columns=["file", "accession", "day", "period", "cik", "documents", "chars"]); d["ticker"] = d.cik.map(k)
    d["attached"] = d.documents.map(lambda s: "; ".join(f"{z.get('type')} {z.get('description') or ''}".strip()[:60] for z in json.loads(s) if not str(z.get("type")).upper().startswith(("GRAPHIC", "XML", "ZIP", "EX-101", "EXCEL", "JSON"))))
    d.drop(columns=["documents"]).sort_values(["ticker", "day"]).to_csv(OUT + "list.csv", index=False); print(len(d)); print(d.groupby("ticker").agg(n=("day", "size"), a=("day", "min"), z=("day", "max"), with99=("attached", lambda s: s.str.contains("EX-99").sum()), chars=("chars", "median")).to_string())
