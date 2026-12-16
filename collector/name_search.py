"""One-off helper: find the real listing for stock lines that come with a name
but no code (Invesco's CQQQ lists about 90 mainland China shares this way,
e.g. "WUS PRINTED A (HK-C)").

Run with:  python -m collector.name_search   (manual workflow "Name search")

Uses OpenFIGI's public search (https://www.openfigi.com/api#post-v3-search),
limited to Shanghai and Shenzhen listings, and writes the top candidates for
each name to data/status/name_search.csv. Nothing is linked automatically:
the candidates are checked by hand and the right ones go into
company_links.csv. Plain lookups, no AI.
"""

import csv
import glob
import os
import re
import time

import requests

from collector import common

URL = "https://api.openfigi.com/v3/search"
API_KEY = os.environ.get("OPENFIGI_API_KEY", "").strip()
PAUSE = 3.2 if API_KEY else 12.5      # search allows 20 a minute with a key, 5 without
OUT = os.path.join(common.DATA, "status", "name_search.csv")
DROP = r"\((HK-C|SC SH|SC SZ|A)\)|\(HK-C\)|HK-C|\bCLASS A\b|\bSHARES\b|\bORDINARY\b|\bSHS A\b|\bREGS\b|\bSHS\b|\bCO\b|\bLTD\b|\bINC\b|\bCORP\b|\bA\b|[^A-Z0-9 ]"


def wanted():
    """Code-less stock lines in each fund's latest file that look like listed China shares."""
    names = {}
    for fund_dir in glob.glob(os.path.join(common.DATA, "holdings", "*")):
        files = sorted(glob.glob(os.path.join(fund_dir, "*.csv")))
        if not files:
            continue
        with open(files[-1], encoding="utf-8") as f:
            for r in csv.DictReader(f):
                n = r["name"] or ""
                if (r["line_type"] == "stock" and r["security_id"].startswith(("PRIVATE:", "UNMATCHED:"))
                        and re.search(r"HK-C|\(SC S[HZ]\)|CLASS A|SHS A|\(A\)", n.upper())):
                    names[n] = r["fund"]
    return names


def query(name):
    q = re.sub(DROP, " ", name.upper().replace("&", " "))
    return " ".join(q.split()[:2])


def main():
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["X-OPENFIGI-APIKEY"] = API_KEY
    names = wanted()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["fund_name", "fund", "query", "rank", "security_id", "ticker", "exch_code", "name", "security_type"])
        for name, fund in sorted(names.items()):
            q = query(name)
            hits = []
            up = name.upper()
            exchanges = ("CG",) if "SC SH" in up else ("CS",) if "SC SZ" in up else ("CG", "CS")
            if "OPENAI" in up:
                exchanges = ()   # a private company, not a China listing
            for exch in exchanges:
                for attempt in range(3):
                    r = requests.post(URL, json={"query": q, "exchCode": exch, "marketSecDes": "Equity"}, headers=headers, timeout=60)
                    if r.status_code == 429:
                        time.sleep(30)
                        continue
                    if r.ok:
                        hits += r.json().get("data", [])
                    break
                time.sleep(PAUSE)
            seen = set()
            rank = 0
            for h in hits:
                sid = h.get("shareClassFIGI") or h.get("compositeFIGI") or h.get("figi")
                if not sid or sid in seen:
                    continue
                seen.add(sid)
                rank += 1
                w.writerow([name, fund, q, rank, sid, h.get("ticker"), h.get("exchCode"), h.get("name"), h.get("securityType")])
                if rank >= 4:
                    break
            if not rank:
                w.writerow([name, fund, q, 0, "", "", "", "", ""])
            f.flush()
            print(name, "->", rank, "candidates")


if __name__ == "__main__":
    main()
