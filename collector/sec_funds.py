"""look at the source: list files and columns (temporary first step)"""
import sys
from huggingface_hub import HfApi, HfFileSystem
import pyarrow.parquet as pq
R = "ZipLime/fund-holdings-nport"
api = HfApi()
files = [(f.path, getattr(f, "size", 0)) for f in api.list_repo_tree(R, repo_type="dataset", recursive=True) if hasattr(f, "size")]
from collections import defaultdict
d = defaultdict(lambda: [0, 0])
for p, s in files:
    k = "/".join(p.split("/")[:3]); d[k][0] += 1; d[k][1] += s
for k, v in sorted(d.items()): print(k, v[0], round(v[1] / 1e6, 1), "MB")
fs = HfFileSystem()
for part in ("holdings", "filings", "flows", "quarters", "returns"):
    x = [p for p, _ in files if p.startswith(f"data/{part}") and p.endswith(".parquet")]
    if not x: continue
    print("==", part, len(x), x[0], x[-1])
    with fs.open(f"datasets/{R}/{x[len(x)//2]}") as f:
        t = pq.ParquetFile(f); print(t.schema_arrow, t.metadata.num_rows, t.num_row_groups); print(t.read_row_group(0).slice(0, 3).to_pandas().T.to_string())
for n in ("PIPELINE.md", "quality_report.json", "NOTICE"):
    print("=====", n); print(api.hf_hub_download(R, n, repo_type="dataset") and open(api.hf_hub_download(R, n, repo_type="dataset")).read()[:6000])
