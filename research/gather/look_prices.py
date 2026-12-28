"""Looks for a free daily price history that includes companies that are gone. Saves nothing."""
import re
from huggingface_hub import HfApi
api = HfApi(); seen = {}
for q in ("stock prices", "daily stock", "ohlcv", "survivorship", "delisted", "us stocks daily", "stock market historical", "yahoo finance", "stocks daily price", "nasdaq nyse", "eod prices", "equities daily", "stooq", "wiki prices", "quandl", "crsp", "us equities"):
    for d in api.list_datasets(search=q, limit=60, sort="downloads"): seen[d.id] = d
print(len(seen))
rows = []
for i, d in seen.items():
    t = " ".join(d.tags or [])
    rows.append((d.downloads or 0, i, str(d.last_modified)[:10], [x for x in d.tags or [] if x.startswith(("license", "size"))], getattr(d, "gated", None), re.sub(r"\s+", " ", (d.description or ""))[:170]))
for r in sorted(rows, reverse=True)[:170]: print(*r, sep=" | ")
