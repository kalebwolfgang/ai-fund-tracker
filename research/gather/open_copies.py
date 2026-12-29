"""Which open copies of SEC filings (8-K press releases, 10-Q, 10-K text) are on Hugging Face, how big, which licence, which files?      python research/gather/open_copies.py search | show NAME ..."""
import sys
from huggingface_hub import HfApi
a = HfApi()
if sys.argv[1] == "search":
    seen = {}
    for q in ("edgar", "sec filings", "8-K", "8k", "10-Q", "10q", "earnings press release", "exhibit 99", "sec-edgar", "10-K", "earnings release", "earnings call", "financial reports sec", "MD&A"):
        for d in a.list_datasets(search=q, limit=150, full=True):
            seen[d.id] = d
    for d in sorted(seen.values(), key=lambda d: -(d.downloads or 0)):
        t = [x for x in (d.tags or []) if x.startswith(("license", "size"))]; print(d.id, d.downloads, str(d.last_modified)[:10], t, (d.description or "").replace("\n", " ").replace("\t", " ")[:170] if hasattr(d, "description") else "", flush=True)
else:
    for n in sys.argv[2:]:
        try:
            i = a.dataset_info(n, files_metadata=True); f = i.siblings; print("=====", n, len(f), "files", round(sum((x.size or 0) for x in f) / 1e9, 2), "GB", i.card_data.to_dict().get("license") if i.card_data else None)
            for x in f[:25] + f[-15:]:
                print("  ", x.rfilename, round((x.size or 0) / 1e6, 1))
            c = a.hf_hub_download(n, "README.md", repo_type="dataset"); print(open(c, encoding="utf-8").read()[:3500])
        except Exception as e:
            print(n, repr(e)[:200])
