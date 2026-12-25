"""Shares outstanding for US-listed companies, from the SEC.

Run with:  python -m collector.sec_shares   (part of the daily workflow; refreshes once a week)

Two public SEC files, no AI:
  https://www.sec.gov/files/company_tickers.json            ticker -> SEC company number (CIK)
  https://data.sec.gov/api/xbrl/frames/dei/EntityCommonStockSharesOutstanding/shares/CY{year}Q{q}I.json
      every company's share count from the cover of its latest report in that quarter
Saved to data/status/sec_shares.csv (ticker, cik, shares, as_of). The website uses it to show what
share of a company the tracked funds own together. Companies with more than one share class
report them differently, so treat those numbers as rough.
"""

import csv
import os
import time
from datetime import date

import requests

from collector import common

OUT = os.path.join(common.DATA, "status", "sec_shares.csv")
DONE = os.path.join(common.DATA, "status", "sec_shares_day.txt")
# The SEC asks automated users to say who they are.
# The SEC's fair-access rules ask for a name and email in the User-Agent and compressed downloads.
HEADERS = {"User-Agent": "AI Fund Tracker kalebwolfgang@users.noreply.github.com", "Accept-Encoding": "gzip, deflate"}
FRAME = "https://data.sec.gov/api/xbrl/frames/dei/EntityCommonStockSharesOutstanding/shares/CY{y}Q{q}I.json"


def quarters(n=5):
    t = date.today()
    y, q = t.year, (t.month - 1) // 3 + 1
    for _ in range(n):
        yield y, q
        q -= 1
        if q == 0:
            y, q = y - 1, 4


def main():
    # The day is kept in a file: on GitHub every file looks brand new on every run.
    if os.path.exists(OUT) and os.path.exists(DONE):
        with open(DONE, encoding="utf-8") as f:
            if (date.today() - date.fromisoformat(f.read().strip())).days < 6:
                print("sec shares: refreshed within the week")
                return
    r = requests.get("https://www.sec.gov/files/company_tickers.json", headers=HEADERS, timeout=60)
    if r.status_code == 403:
        # The SEC turned the request away. Don't try to get around it.
        print("sec shares: the SEC refused the request (403); crowding stays empty")
        return
    r.raise_for_status()
    tickers = [(v["ticker"].upper(), int(v["cik_str"])) for v in r.json().values()]
    shares = {}                                 # cik -> (value, end date)
    for y, q in quarters():
        time.sleep(0.5)
        resp = requests.get(FRAME.format(y=y, q=q), headers=HEADERS, timeout=120)
        if resp.status_code == 404:
            continue
        resp.raise_for_status()
        for row in resp.json().get("data", []):
            cik, val, end = int(row["cik"]), row.get("val"), row.get("end", "")
            if val and (cik not in shares or end > shares[cik][1]):
                shares[cik] = (val, end)
    rows = [{"ticker": t, "cik": c, "shares": shares[c][0], "as_of": shares[c][1]} for t, c in tickers if c in shares]
    if len(rows) < 1000:
        print(f"sec shares: only {len(rows)} companies came back; kept the old file")
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ticker", "cik", "shares", "as_of"])
        w.writeheader()
        w.writerows(sorted(rows, key=lambda x: x["ticker"]))
    with open(DONE, "w", encoding="utf-8") as f:
        f.write(date.today().isoformat() + "\n")
    print(f"sec shares: {len(rows)} tickers")


if __name__ == "__main__":
    main()
