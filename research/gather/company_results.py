"""Look at the open copy of SEC company results before gathering it. (Being built.)"""
import glob, sys, duckdb
from huggingface_hub import snapshot_download, HfApi
api = HfApi()
for repo in ("ZipLime/company-fundamentals", "ZipLime/security-master"):
    info = api.dataset_info(repo, files_metadata=True)
    print("\n", repo, info.last_modified, info.card_data.get("license"))
    sizes = {}
    for f in info.siblings:
        k = "/".join(f.rfilename.split("/")[:2]); n, s = sizes.get(k, (0, 0)); sizes[k] = (n + 1, s + (f.size or 0))
    for k, (n, s) in sorted(sizes.items()): print(f"  {k:45} {n:5} files {s/1e6:9.1f} MB")
a = snapshot_download("ZipLime/company-fundamentals", repo_type="dataset", allow_patterns=["data/fundamentals_wide/period_year=202[0-1]/*", "data/filings/*2026*/*", "data/quarters/*", "README.md"], local_dir="w1")
b = snapshot_download("ZipLime/security-master", repo_type="dataset", allow_patterns=["data/issuers/*", "data/identifiers/*", "data/cusip_map/*"], local_dir="w2")
db = duckdb.connect()
def show(t, n=4):
    print("\n##", t); print(db.execute(f"describe select * from {t}").df()[["column_name", "column_type"]].to_string())
    print(db.execute(f"select count(*) from {t}").fetchone()); print(db.execute(f"select * from {t} limit {n}").df().T.to_string())
W = "read_parquet('w1/data/fundamentals_wide/*/*.parquet')"
show(W); show("read_parquet('w1/data/filings/*/*.parquet')", 2); show("read_parquet('w1/data/quarters/**/*.parquet')", 2)
for t in ("issuers", "identifiers", "cusip_map"): show(f"read_parquet('w2/data/{t}/*.parquet')", 5)
print(db.execute(f"select * from {W} where cik in (320193, 1045810) or cast(cik as varchar) in ('0000320193','0001045810') order by cik, knowledge_date, period_end limit 40").df().T.to_string())
print(db.execute("select max(accepted_at), max(filed_date) from read_parquet('w1/data/filings/*/*.parquet')").fetchall())
i = "read_parquet('w2/data/identifiers/*.parquet')"
print(db.execute(f"select * from {i} where kind='ticker' and value in ('FB','META','SQ','XYZ','AAPL','WBD','DISCA','GPS','GAP') order by value").df().to_string())
print(open("w1/README.md").read()[:14000])
