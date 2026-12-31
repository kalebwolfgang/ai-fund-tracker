"""How many shares does one ADS stand for? Read from the front page of each company's newest yearly report (20-F) at the SEC, for the stocks in data/status/missing.csv that wait for it. Plain Python, no AI.
SAVES data/outside/adr_found.csv: ticker, cik, filed, link, the sentences. A person looks at them and enters the number in data/labels/adr_ratio.csv."""
import csv
import html
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
from collector import filings, market      # noqa: E402

D = lambda *a: os.path.join(ROOT, "data", *a)
number = {r["ticker"]: r["cik"].zfill(10) for r in market._read(D("labels", "all_companies.csv")) if r["cik"]}
want = [r["ticker"] for r in market._read(D("status", "missing.csv")) if r["missing"] == "size" and "several shares" in r["why"]] if len(sys.argv) < 2 else sys.argv[1:]
out = []
for t in want:
    r = filings.ask(f"https://data.sec.gov/submissions/CIK{number[t]}.json")
    q = r.json()["filings"]["recent"] if r is not None else {"form": []}
    i = next((i for i, f in enumerate(q["form"]) if f in ("20-F", "20-F/A", "40-F")), None)
    if i is None:
        print(t, "no yearly report"); continue
    link = f"https://www.sec.gov/Archives/edgar/data/{int(number[t])}/{q['accessionNumber'][i].replace('-', '')}/{q['primaryDocument'][i]}"
    r = filings.ask(link)
    x = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", r.text))) if r is not None else ""
    x = re.sub(r"\S*(?:Member|iso4217|xbrl|ifrs-full|us-gaap)\S*(?: \d{4}-\d\d-\d\d| \d{10})*", " ", x)          # the hidden list of labels at the top
    n = r"(?:one|two|three|four|five|six|eight|ten|twelve|fifteen|twenty|thirty|forty|fifty|hundred|half|[\d.,/]+)"
    said = [x[max(0, m.start() - 60):m.end() + 60] for m in re.finditer(r"(?i)(?:ADSs?|ADRs?|Depositary (?:Shares?|Receipts?))[^.]{0,80}?(?:represent\w*|equal\w*|equivalent)[^.]{0,30}?\b" + n + r"\b[^.]{0,50}?(?:share|stock)", x)][:3]
    out.append(dict(ticker=t, cik=number[t], filed=q["filingDate"][i], link=link, said=" || ".join(said)))
    print(t, q["filingDate"][i], "|", " || ".join(said)[:620], flush=True)
with open(D("outside", "adr_found.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, ["ticker", "cik", "filed", "link", "said"], lineterminator="\n"); w.writeheader(); w.writerows(out)
