"""Looks for public domain signs of bets against stocks: funds' own short positions, stocks lent out, and put options. Saves nothing."""
import duckdb, glob
from huggingface_hub import snapshot_download, HfApi
api = HfApi(); db = duckdb.connect(); run = lambda q, n=60: print(db.execute(q).df().head(n).to_string())
for repo in ("ZipLime/fund-holdings-nport", "ZipLime/institutional-portfolio-13f"):
    s = {}
    for f in api.dataset_info(repo, files_metadata=True).siblings:
        k = "/".join(f.rfilename.split("/")[:2]); a, b = s.get(k, (0, 0)); s[k] = (a + 1, b + (f.size or 0))
    print("\n###", repo); [print(f"  {k:45} {a:5} {b/1e6:9.1f} MB") for k, (a, b) in sorted(s.items()) if b > 1e5]
    fs = [f.rfilename for f in api.dataset_info(repo).siblings if f.rfilename.startswith("data/")]
    print(fs[:3], fs[len(fs)//2:len(fs)//2+3], fs[-3:])
files = [f.rfilename for f in api.dataset_info("ZipLime/fund-holdings-nport").siblings if f.rfilename.startswith("data/holdings/")]
pick = sorted(files)[len(files)//2]; print("picked", pick)
snapshot_download("ZipLime/fund-holdings-nport", repo_type="dataset", local_dir="n", allow_patterns=[pick])
H = f"read_parquet('n/{pick}')"; run(f"describe select * from {H}"); run(f"select payoff_profile, asset_category, count(*) n, count(distinct cusip) stocks, sum(value_usd)/1e9 bn from {H} group by 1,2 order by 3 desc", 40)
run(f"select issuer_name, ticker, cusip, count(*) funds, sum(value_usd)/1e6 mn from {H} where payoff_profile='Short' and asset_category='EC' group by 1,2,3 order by 4 desc", 25)
f13 = [f.rfilename for f in api.dataset_info("ZipLime/institutional-portfolio-13f").siblings if f.rfilename.startswith("data/") and f.rfilename.endswith(".parquet")]
seen = set()
for f in sorted(f13):
    k = f.split("/")[1]
    if k in seen: continue
    seen.add(k); g = [x for x in sorted(f13) if x.split("/")[1] == k]; p = g[len(g)//2]
    snapshot_download("ZipLime/institutional-portfolio-13f", repo_type="dataset", local_dir="t", allow_patterns=[p]); print("\n##", k, len(g), p)
    try:
        run(f"describe select * from read_parquet('t/{p}')"); run(f"select * from read_parquet('t/{p}') limit 2")
        for c in ("put_call", "option_type"):
            if c in db.execute(f"select * from read_parquet('t/{p}') limit 0").df().columns: run(f"select {c}, count(*) from read_parquet('t/{p}') group by 1")
    except Exception as e: print(repr(e)[:200])
for q in ("fails-to-deliver", "fails to deliver", "failure to deliver", "ftd sec", "short interest", "short volume", "reg sho", "threshold securities", "securities lending"):
    for d in api.list_datasets(search=q, limit=15): print("SEARCH", q, "|", d.id, d.last_modified, [t for t in (d.tags or []) if t.startswith("license")], d.downloads)
