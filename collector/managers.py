"""How many active managers own each US stock, from funds' own SEC reports (added Dec 27, 2026).

  data/sec_funds/managers.csv   ticker, managers: actively run US funds that held the stock in the
                                reports filed over the last three months; through: the newest month

The 24-vote account (collector/votes.py) only buys stocks in the top half by this. Funds report every
quarter and about two months late, so it is a slow number and is meant to be: in the test it was read
three months late. Refreshed every quarter by .github/workflows/sec-funds.yml.

data/labels/sec_numbers.csv says which SEC stock number (CUSIP) is which ticker today, made by comparing
prices and names, because the SEC files keep a company's old ticker (Block is still SQ). A stock that
isn't in it is matched when both the ticker and the first word of the name are the same.

Run with:  python -m collector.managers
"""
import csv
import lzma
import os
from collections import defaultdict

from collector.headlines import _read, _write, core_name

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
FOLDER = os.path.join(DATA, "sec_funds")
OUT = os.path.join(FOLDER, "managers.csv")
MONTHS = 3


def _packed(name, folder):
    with lzma.open(os.path.join(folder, name), "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def count(folder=FOLDER, labels=os.path.join(DATA, "labels")):
    """({ticker: active managers}, newest month)."""
    ticker = {r["sec_number"]: r["ticker"] for r in _read(os.path.join(labels, "sec_numbers.csv"))}
    live = {r["us_ticker"]: core_name(r["name"]).split(" ")[0] for r in _read(os.path.join(labels, "trend_stocks.csv")) if r["us_ticker"]}
    newest, found = "", set(ticker.values())
    stocks = list(_packed("stocks.csv.xz", folder))
    new = max(s["last"] for s in stocks)[:4]
    for s in stocks:
        t = s["ticker"]
        if s["k"] not in ticker and t in live and t not in found and s["last"][:4] == new and core_name(s["name"]).split(" ")[0] == live[t]:
            ticker[s["k"]] = t
    by = defaultdict(lambda: defaultdict(int))
    for r in _packed("moves.csv.xz", folder):
        if r["kind"] == "active" and r["mon"] >= f"{int(new) - 1}":
            newest = max(newest, r["mon"])
            if r["k"] in ticker:
                by[r["mon"]][r["k"]] += int(r["holders"])
    months = sorted(by)[-MONTHS:]
    out = defaultdict(int)
    for k, t in ticker.items():                  # two numbers for one ticker: the one more funds hold
        out[t] = max(out[t], sum(by[m].get(k, 0) for m in months))
    return dict(out), newest


def saved(path=OUT):
    """({ticker: managers}, newest month) as last written."""
    rows = _read(path)
    return {r["ticker"]: int(r["managers"]) for r in rows}, max((r["through"] for r in rows), default="")


def main():
    n, through = count()
    if len(n) < 1500 or through < saved()[1]:
        raise RuntimeError(f"only {len(n)} stocks through {through}: the old file stays")
    _write(OUT, ["ticker", "managers", "through"], [[t, v, through] for t, v in sorted(n.items())])
    print(f"{len(n)} stocks, active managers through {through}")


if __name__ == "__main__":
    main()
