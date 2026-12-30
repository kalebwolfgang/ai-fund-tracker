"""The 3-month VIX (VIX3M), day by day since 2009, from Cboe, the index's official home. One file, once; Kaleb said yes on Dec 30, 2026, 12:50am.      GitHub: Actions > Research data > vix3m
Saves data/outside/vix3m.csv: day, close."""
import csv
import io
import os

import requests

URL = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv"
r = requests.get(URL, timeout=60)
print(r.status_code, len(r.content), r.text[:80].replace("\n", " | "))
r.raise_for_status()
rows = []
for x in csv.DictReader(io.StringIO(r.text)):
    m, d, y = x["DATE"].split("/")
    rows.append((f"{y}-{int(m):02d}-{int(d):02d}", float(x["CLOSE"])))
rows.sort()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "outside", "vix3m.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["day", "close"])
    w.writerows(rows)
print(len(rows), "days,", rows[0], "to", rows[-1])
