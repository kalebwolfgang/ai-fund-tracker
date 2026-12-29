"""FDA decisions, for every company that ever applied (Dec 28, 2026).      python research/gather/fda.py
openFDA (open.fda.gov, public domain, CC0), bulk files. SAVES data/long/fda.csv.xz: kind, who (the applicant as written), day of the decision, id, what
  510k      a medical device cleared for sale (applicant as of the filing)
  pma       a high-risk device approved, or a change to one ("what" = kind of change)
  drug      a drug application approved: ORIG = new application (NDA, BLA; ANDA = generic), SUPPL = change or new use. CAREFUL: the sponsor is today's owner, not the one of that day, so buyers get credit for what they bought later
Decisions are public within about a week (510k: weekly list; drugs: same day to a few days)."""
import io
import json
import os
import zipfile

import pandas as pd
import requests

UA = {"User-Agent": "ai-fund-tracker/1.0 (https://github.com/kalebwolfgang/ai-fund-tracker; research, one-time)"}; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "long", "")
j = requests.get("https://api.fda.gov/download.json", headers=UA, timeout=60).json()["results"]; rows = []


def parts(a, b):
    print(a, b, j[a][b]["export_date"], j[a][b]["total_records"], flush=True)
    for p in j[a][b]["partitions"]:
        z = zipfile.ZipFile(io.BytesIO(requests.get(p["file"], headers=UA, timeout=600).content)); yield from json.loads(z.read(z.namelist()[0]))["results"]


for r in parts("device", "510k"):
    rows.append(("510k", r.get("applicant"), r.get("decision_date"), r.get("k_number"), f"{r.get('decision_code')} {r.get('advisory_committee')} received {r.get('date_received')}"))
for r in parts("device", "pma"):
    rows.append(("pma", r.get("applicant"), r.get("decision_date"), str(r.get("pma_number")) + str(r.get("supplement_number") or ""), f"{r.get('decision_code')} {'new' if not r.get('supplement_number') else r.get('supplement_type')}"))
for r in parts("drug", "drugsfda"):
    for s in r.get("submissions", []):
        if s.get("submission_status") == "AP":
            rows.append(("drug", r.get("sponsor_name"), s.get("submission_status_date"), r.get("application_number"), f"{s.get('submission_type')} {s.get('submission_class_code') or ''} {s.get('review_priority') or ''}".strip()))
d = pd.DataFrame(rows, columns=["kind", "who", "day", "id", "what"]).dropna(subset=["who", "day"]); d["day"] = d.day.astype(str).str.replace("-", ""); d = d[d.day >= "20080101"].sort_values(["kind", "day"])
d.to_csv(OUT + "fda.csv.xz", index=False); print(d.groupby("kind").agg(n=("who", "size"), names=("who", "nunique"), a=("day", "min"), z=("day", "max"))); print(d.groupby("kind").sample(4, random_state=1).to_string())
