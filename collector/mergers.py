"""Stock deals: shares a fund was handed are not shares it chose to buy.

When company A buys company T with its own stock, every fund that owned T wakes up with A shares instead.
On paper that looks like "sold out of T, bought more A". Rocket Lab and Iridium, Dec 17, 2026, is why this
exists: BlackRock's defense fund got 40,274 Rocket Lab shares for its 100,686 Iridium shares (0.4 each) and
was counted as a buyer.

FOUND FROM THE HOLDINGS THEMSELVES, no list to keep up. A deal is written down when, on the day T left a
fund, that fund's A shares went up by the same number per T share in funds from 3+ companies that ALL owned A
already, and nobody's newer file still has T. (Index funds swapping one stock for another also move
together, but there A starts from zero.) Once a deal is known it applies to every fund.

WHAT COUNTS. Up to the number of shares the deal hands over, a rise in A is "from a deal". Anything beyond that
is real buying, and A shares falling below what the fund had before is real selling. T leaving is not a sale.
A fund that gets its A shares a few days late still has them recognized (WAIT files).

data/status/mergers.csv keeps every deal found. Plain Python, no AI.
"""
import csv
import os
import statistics
from collections import defaultdict

from collector import common

COLUMNS = ["old", "new", "ratio", "first_day", "last_day", "old_name", "new_name", "companies"]
SAME = 0.003             # ratios this close are the same deal
COMPANIES = 3            # companies whose funds must agree
WAIT = 5                 # files a fund may wait for its new shares
MIN_SHARES = 100         # smaller holdings round too much to show a ratio


def _path():
    return os.path.join(common.DATA, "status", "mergers.csv")


def find(days, company):
    """days: fund -> [(date, {stock: shares})] in order. Returns [{old, new, ratio, first_day, last_day, companies}]."""
    cands, last = defaultdict(list), {}          # last: stock -> the newest file it is in
    for f, ds in days.items():
        for d, b in ds:
            for t in b:
                if d > last.get(t, ""):
                    last[t] = d
        for (d0, a), (d1, b) in zip(ds, ds[1:]):
            gone = [t for t in a if t not in b and (a[t] or 0) >= MIN_SHARES]
            if not gone:
                continue
            rose = [(k, b[k] - a[k]) for k in a.keys() & b.keys() if a[k] and b[k] and b[k] - a[k] >= MIN_SHARES * 0.02]
            for t in gone:
                for k, up in rose:
                    cands[(t, k)].append((up / a[t], company[f], d1, a[t]))
    out = []
    for (t, k), xs in cands.items():
        if len({c for _, c, _, _ in xs}) < COMPANIES:
            continue
        best = []
        for r, *_ in xs:
            # whole shares only: a small holding's ratio can be off by half a share
            same = [x for x in xs if abs(x[0] - r) <= max(SAME * r, 0.6 / x[3])]
            size = lambda ys: (len({c for _, c, _, _ in ys}), statistics.median(y[0] for y in ys) if ys else 0)
            if size(same) > size(best):         # a tie goes to the higher ratio: some funds sell part of what they get
                best = same
        # A file from after the deal that still has T means T wasn't bought out.
        if len({c for _, c, _, _ in best}) >= COMPANIES and last[t] <= max(x[2] for x in best):
            big = max(best, key=lambda x: x[3])
            out.append({"old": t, "new": k, "ratio": round(big[0], 4), "first_day": min(x[2] for x in xs), "last_day": max(x[2] for x in best),
                        "companies": len({c for _, c, _, _ in best}), "spread": statistics.pstdev([x[0] for x in best])})
    # one buyer per company bought: the one most funds agree on
    pick = {}
    for m in sorted(out, key=lambda m: (-m["companies"], m["spread"])):
        pick.setdefault(m["old"], m)
    return list(pick.values())


def load():
    if not os.path.exists(_path()):
        return []
    with open(_path(), newline="", encoding="utf-8") as f:
        return [dict(r, ratio=float(r["ratio"]), companies=int(r["companies"])) for r in csv.DictReader(f)]


def known(days, company, names):
    """Deals found before plus any new ones, which are written down."""
    old = load()
    have = {m["old"] for m in old}
    new = [m for m in find(days, company) if m["old"] not in have]
    for m in new:
        m.pop("spread", None)
        m["old_name"], m["new_name"] = names.get(m["old"], ("", ""))[0], names.get(m["new"], ("", ""))[0]
        print(f"deal found: each {m['old_name']} share became {m['ratio']} {m['new_name']} shares ({m['companies']} companies' funds agree)")
    if new:
        os.makedirs(os.path.dirname(_path()), exist_ok=True)
        fresh = not os.path.exists(_path())
        with open(_path(), "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
            if fresh:
                w.writeheader()
            w.writerows(new)
    return {m["old"]: m for m in old + new}


def handed(deals, days):
    """One fund's files in order -> {date: {A: shares handed over by a deal since the file before}} and {date: {T}}.
    days: [(date, {stock: shares})]."""
    got, gone, owed = {}, {}, {}
    for i, (d, b) in enumerate(days):
        if not i:
            continue
        a = days[i - 1][1]
        for t, m in deals.items():
            if t in a and t not in b:
                gone.setdefault(d, set()).add(t)
                n, _ = owed.get(m["new"], (0.0, 0))
                owed[m["new"]] = (n + (a[t] or 0) * m["ratio"], i + WAIT)
        if not owed:
            continue
        even = [b[k] / a[k] for k in a.keys() & b.keys() if a[k] and b[k]]
        even = statistics.median(even) if len(even) >= 5 else 1.0        # new money lifts every holding a little
        for k, (n, until) in list(owed.items()):
            up = (b.get(k) or 0) - (a.get(k) or 0) * max(even, 1.0)
            if up > 0:
                x = min(up, n + 1)               # a share either way is rounding
                got.setdefault(d, {})[k] = x
                n -= x
            if n < 1 or i >= until:              # all here, or some were sold before we saw them
                del owed[k]
            else:
                owed[k] = (n, until)
    return got, gone
