"""Does the SEC answer our GitHub computers? A handful of polite requests, name and contact given as its rules ask. If it says no, that is the answer: no tricks."""
import time
import requests
H = {"User-Agent": "AI Fund Tracker kalebwolfgang@users.noreply.github.com", "Accept-Encoding": "gzip, deflate"}
for u in ("https://www.sec.gov/files/company_tickers.json", "https://data.sec.gov/submissions/CIK0000320193.json", "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0000320193&type=8-K&dateb=&owner=include&count=10&output=atom", "https://www.sec.gov/Archives/edgar/full-index/2020/QTR1/company.idx"):
    r = requests.get(u, headers=H, timeout=60); print(r.status_code, len(r.content), r.headers.get("Content-Type"), u, "|", r.text[:200].replace("\n", " ") if r.status_code != 200 else "", flush=True); time.sleep(1)
