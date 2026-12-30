"""Does the SEC answer our GitHub computers? A handful of polite requests with a real contact address, as its rules ask (the hidden setting SEC_CONTACT). If it says no, that is the answer: no tricks.
Dec 29, 2026, with a no-reply address: 403 four times. Asked again Dec 30, 2026 with Kaleb's yes and his address."""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from collector import filings      # noqa: E402

print("contact address set:", "@" in os.environ.get("SEC_CONTACT", ""))
try:
    for u in ("https://www.sec.gov/files/company_tickers_exchange.json", "https://data.sec.gov/submissions/CIK0000320193.json", "https://www.sec.gov/Archives/edgar/daily-index/2026/QTR4/form.20261229.idx", "https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json"):
        r = filings.ask(u)
        print("answered", None if r is None else (r.status_code, len(r.content)), u, flush=True)
except filings.No as e:
    print("NO:", e, "|", re.sub(r"<[^>]+>|\s+", " ", filings.LAST.get("text", ""))[:900])
