"""Does what the SEC gives directly say the same as the open copy? Asks for a few companies that reported in December 2026 and lists who filed since the copy was made. Nothing is saved."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from collector import filings, market      # noqa: E402

names = {r["cik"].zfill(10): r["ticker"] for r in market._read(os.path.join("data", "labels", "all_companies.csv"))}
late = filings.filed_since("2026-12-23", filings.our_companies())
print("RESULT filed since Dec 23:", {names.get(k, k): d for k, d in late.items()})
mine = {k for k, t in names.items() if t in ("MU", "COST", "ORCL", "ADBE", "FDX", "NKE", "GIS", "ACN")}
direct = filings.from_sec(mine, "2026-11-25")
copy, to = filings.from_copy("2026-11-25", ciks=mine)
copy = copy[copy.cik.isin(mine)]
a, b = ({(r.cik, r.tag, r.unit, str(r.a or ""), r.b, r.accn): r.val for r in x.where(x.notna(), None).itertuples()} for x in (direct, copy))
both = a.keys() & b.keys()
print("RESULT numbers from the SEC:", len(a), "from the copy:", len(b), "in both:", len(both), "the same:", sum(a[k] == b[k] for k in both), "| reports:", sorted({(names[r.cik], r.form, r.filed) for r in direct.itertuples()}))
