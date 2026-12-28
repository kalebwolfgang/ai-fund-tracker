"""Looks at open copies of public records before gathering them: what is in them, how far back, how they are laid out. Saves nothing."""
import sys, glob, duckdb
from huggingface_hub import snapshot_download, HfApi
api = HfApi()
for repo in sys.argv[1:]:
    info = api.dataset_info(repo, files_metadata=True)
    print("\n\n#########", repo, info.last_modified, info.card_data.get("license"))
    sizes = {}
    for f in info.siblings:
        k = "/".join(f.rfilename.split("/")[:2]); n, s = sizes.get(k, (0, 0)); sizes[k] = (n + 1, s + (f.size or 0))
    for k, (n, s) in sorted(sizes.items()): print(f"  {k:45} {n:5} files {s/1e6:9.1f} MB")
    d = snapshot_download(repo, repo_type="dataset", allow_patterns=["*.md", "NOTICE", "data/*"], ignore_patterns=["data/facts*"], local_dir="look/" + repo.split("/")[1])
    print(open(d + "/README.md").read()[:22000])
    db = duckdb.connect()
    for t in sorted({p.split("/data/")[1].split("/")[0] for p in glob.glob(d + "/data/**/*.parquet", recursive=True)}):
        try:
            q = f"read_parquet('{d}/data/{t}/**/*.parquet', union_by_name=true)"
            print("\n##", t, db.execute(f"select count(*) from {q}").fetchone()); print(db.execute(f"describe select * from {q}").df()[["column_name", "column_type"]].to_string())
            print(db.execute(f"select * from {q} using sample 3").df().T.to_string())
        except Exception as e: print(t, repr(e)[:300])
