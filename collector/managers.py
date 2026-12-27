"""What active managers are doing with each US stock, from funds' own SEC reports (added Dec 27, 2026).

  data/sec_funds/managers.csv   one row per ticker, from the reports filed over the last three months:
    managers     actively run US funds that hold it
    first_time   share of them buying it for the first time, compared with what is usual for this stock
    more_buyers  share of them buying at all, compared with usual
    bigger_bet   how big their buys are as a part of the fund, compared with usual and with how much that jumps around
    conviction   how much the average position grew as a part of the fund over three months
    through      the newest month in it

"Usual" is the same stock 3, 6, 9 and 12 months before. The pretend account (collector/votes.py) only buys stocks in
the top half by managers, and its third team buys where managers act out of character, by the other four. Funds report
once a quarter and about two months late. In the test the picks held up with this file up to 5 months behind.
Refreshed every month by .github/workflows/sec-funds.yml.

data/labels/sec_numbers.csv says which SEC stock number (CUSIP) is which ticker today, made by comparing
prices and names, because the SEC files keep a company's old ticker (Block is still SQ). A stock that
isn't in it is matched when both the ticker and the first word of the name are the same.

Run with:  python -m collector.managers
"""
import csv
import lzma
import math
import os
import sys
from collections import defaultdict

from collector.headlines import _read, _write, core_name

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
FOLDER = os.path.join(DATA, "sec_funds")
OUT = os.path.join(FOLDER, "managers.csv")
MONTHS = 3
PARTS = ["holders", "weight", "n_new", "n_up", "pts"]
COLUMNS = ["ticker", "managers", "first_time", "more_buyers", "bigger_bet", "conviction", "through"]


def _packed(name, folder):
    with lzma.open(os.path.join(folder, name), "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def count(folder=FOLDER, labels=os.path.join(DATA, "labels")):
    """({ticker: {column: number}}, newest month)."""
    ticker = {r["sec_number"]: r["ticker"] for r in _read(os.path.join(labels, "sec_numbers.csv"))}
    live = {r["us_ticker"]: core_name(r["name"]).split(" ")[0] for r in _read(os.path.join(labels, "trend_stocks.csv")) if r["us_ticker"]}
    newest, found = "", set(ticker.values())
    stocks = list(_packed("stocks.csv.xz", folder))
    new = max(s["last"] for s in stocks)[:4]
    for s in stocks:
        t = s["ticker"]
        if s["k"] not in ticker and t in live and t not in found and s["last"][:4] == new and core_name(s["name"]).split(" ")[0] == live[t]:
            ticker[s["k"]] = t
    by = defaultdict(lambda: defaultdict(lambda: [0.0] * len(PARTS)))
    for r in _packed("moves.csv.xz", folder):
        if r["kind"] == "active" and r["mon"] >= f"{int(new) - 2}":
            newest = max(newest, r["mon"])
            if r["k"] in ticker:
                for i, c in enumerate(PARTS):
                    by[r["k"]][r["mon"]][i] += float(r[c] or 0)
    most, total = defaultdict(int), defaultdict(lambda: defaultdict(lambda: [0.0] * len(PARTS)))
    for k, months in by.items():                 # two numbers for one ticker: a changed one, so their moves belong together
        t = ticker[k]
        most[t] = max(most[t], int(sum(months[_back(newest, i)][0] for i in range(MONTHS) if _back(newest, i) in months)))
        for d, v in months.items():
            total[t][d] = [x + y for x, y in zip(total[t][d], v)]
    return {t: dict(zip(COLUMNS[1:6], [most[t]] + unusual(total[t], newest))) for t in set(ticker.values())}, newest


def _back(month, n):
    y, m = divmod(int(month[:4]) * 12 + int(month[5:]) - 1 - n, 12)
    return f"{y}-{m + 1:02d}"


def unusual(months, newest):
    """[first_time, more_buyers, bigger_bet, conviction] of one stock. months: month -> its numbers in PARTS."""
    def at(n):                                   # three months of reports together, n months ago: every fund once
        x = [months.get(_back(newest, n + i), [0.0] * len(PARTS)) for i in range(MONTHS)]
        h, weight, new, up, pts = map(sum, zip(*x))
        return new / (h + 3), (new + up) / max(h, 1), pts / max(h, 1), math.log(max(weight, 0.01) / max(h, 1))
    now, old = at(0), [at(n) for n in (3, 6, 9, 12)]
    mean = [sum(o[i] for o in old) / 4 for i in range(3)]
    sd = (sum((o[2] - mean[2]) ** 2 for o in old) / 4) ** 0.5
    return [now[0] - mean[0], now[1] - mean[1], (now[2] - mean[2]) / (sd + 0.01), now[3] - old[0][3]]


def saved(path=OUT):
    """({ticker: {column: number}}, newest month) as last written."""
    rows = _read(path)
    return {r["ticker"]: {c: float(r.get(c) or 0) for c in COLUMNS[1:6]} for r in rows}, max((r["through"] for r in rows), default="")


def main():
    n, through = count()
    if len(n) < 1500 or through < saved()[1]:
        raise RuntimeError(f"only {len(n)} stocks through {through}: the old file stays")
    _write(OUT, COLUMNS, [[t, v["managers"]] + [f"{v[c]:.5g}" for c in COLUMNS[2:6]] + [through] for t, v in sorted(n.items())])
    print(f"{len(n)} stocks, active managers through {through}")


def history():
    """All months of the stocks whose two ID numbers were joined, to test the picks again with every fund counted."""
    known = {r["sec_number"] for r in _read(os.path.join(DATA, "labels", "sec_numbers.csv"))}
    joined = {r["cusip"] for r in _read(os.path.join(FOLDER, "joined.csv"))} & known
    with lzma.open(os.path.join(FOLDER, "joined_moves.csv.xz"), "wt", encoding="utf-8", newline="", preset=9) as f:
        w = csv.writer(f, lineterminator="\n")
        cols = ["k", "mon", "kind", "holders", "weight", "n_new", "n_up", "n_down", "n_out", "pts"]
        w.writerow(cols)
        w.writerows([r[c] for c in cols] for r in _packed("moves.csv.xz", FOLDER) if r["k"] in joined)
    print(len(joined), "joined stocks saved")


if __name__ == "__main__":
    history() if "history" in sys.argv else main()
