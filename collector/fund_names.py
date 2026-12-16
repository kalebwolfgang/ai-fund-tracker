"""Fills in the `name` column of funds.csv from the Nasdaq symbol directory.

Run with:  python -m collector.fund_names   (manual workflow "Fund names")

The directory (https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqtraded.txt)
is a public pipe-separated list of every US-listed security, ETFs included,
with its full name. Plain download, no AI. Run again when funds are added.
"""

import csv
import os

import requests

from collector import common

URL = "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqtraded.txt"
FUNDS = os.path.join(common.ROOT, "funds.csv")


def main():
    r = requests.get(URL, headers=common.HEADERS, timeout=60)
    r.raise_for_status()
    names = {}
    lines = r.text.splitlines()
    head = lines[0].split("|")
    for line in lines[1:]:
        parts = line.split("|")
        if len(parts) != len(head):
            continue
        row = dict(zip(head, parts))
        names[row["Symbol"].strip().upper()] = row["Security Name"].strip()

    with open(FUNDS, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cols = list(rows[0].keys())
    if "name" not in cols:
        cols.insert(1, "name")
    missing = []
    for row in rows:
        name = names.get(row["ticker"].upper(), "")
        if name:
            row["name"] = name
        else:
            row.setdefault("name", "")
            missing.append(row["ticker"])
    with open(FUNDS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"names filled: {len(rows) - len(missing)} of {len(rows)}; missing: {missing}")


if __name__ == "__main__":
    main()
