"""What do two more open copies hold? (Dec 29, 2026)"""
import time
import duckdb
from huggingface_hub import HfApi, hf_hub_download
a = HfApi(); db = duckdb.connect(); db.execute("install httpfs; load httpfs")
print("ALEA:", [d.id for d in a.list_datasets(author="alea-institute", limit=200) if "edgar" in d.id]); print("FINAI:", [d.id for d in a.list_datasets(author="TheFinAI", limit=300) if any(w in d.id.lower() for w in ("edgar", "sec", "8k", "8-k", "earn"))])
for q in ("ex-99", "EX-99.1", "press releases sec", "8-K exhibits", "sec 8-K filings text", "earnings releases 8-K", "edgar feed", "edgar exhibits"):
    print(q, [(d.id, d.downloads) for d in a.list_datasets(search=q, limit=30)])
N = "lfqian/sec-edgar-feed"; f = [x for x in a.list_repo_files(N, repo_type="dataset") if x.endswith(".parquet")]; print(len(f)); u = lambda x: f"hf://datasets/{N}/{x}"
for day in ("20140423", "20181101", "20260430"):
    x = [z for z in f if day in z]; print(day, x)
    if not x: continue
    t = time.time(); s = db.execute(f"describe select * from read_parquet('{u(x[0])}')").fetchall(); print([(c[0], c[1]) for c in s]); print(db.execute(f"select count(*), count(distinct row_group_id) from parquet_metadata('{u(x[0])}')").fetchall())
    c = [z[0] for z in s]; low = {z.lower(): z for z in c}; form = next((low[k] for k in ("form_type", "form", "type", "submission_type") if k in low), None)
    if form: print(db.execute(f'select "{form}", count(*) from read_parquet(\'{u(x[0])}\') group by 1 order by 2 desc limit 25').fetchall())
    r = db.execute(f"select * from read_parquet('{u(x[0])}') limit 2").fetchall(); [print([str(v)[:500] for v in z]) for z in r]; print("seconds", time.time() - t, flush=True)
