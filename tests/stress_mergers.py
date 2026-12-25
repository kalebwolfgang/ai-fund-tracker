"""Stress test for merger shares (collector/mergers.py). Run with:  python tests/stress_mergers.py

Makes up 300 small worlds of funds where every deal and every real trade is known, then checks that the tracker
finds the real deals and only those, never calls handed-over shares a purchase, and still sees real buying and
selling on the same day. Nothing here touches the real data folder."""
import datetime as dt
import os
import random
import sys
import tempfile
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collector import buildup, common, mergers, site_data      # noqa: E402

common.DATA = tempfile.mkdtemp()
BAD, N = [], Counter()


def bad(ok, what):
    N[what.split(":")[0]] += 1
    if not ok:
        BAD.append(what)


def world(seed):
    r = random.Random(seed)
    stocks = [f"S{i}" for i in range(60)]
    price = {s: r.uniform(10, 300) for s in stocks}
    days = [(dt.date(2027, 1, 4) + dt.timedelta(i)).isoformat() for i in range(12)]
    funds = {f"F{i}": f"C{i % 9}" for i in range(r.randint(14, 30))}
    kind = r.choice(["stock deal", "stock deal", "cash deal", "index swap", "nothing", "two deals"])
    old, new, old2, new2 = "S0", "S1", "S2", "S3"
    ratio = {old: r.choice([0.4, 0.2875, 1.37, 2.05, 0.0613, 1.0]), old2: r.choice([0.55, 3.2])}
    deals = {old: new} if kind == "stock deal" else {old: new, old2: new2} if kind == "two deals" else {}
    out, real = {}, {}
    for f in funds:
        have = {s: r.randint(3000, 90000) for s in r.sample(stocks[4:], r.randint(8, 30))}
        for s in (old, new, old2, new2):
            if r.random() < 0.7:
                have[s] = r.randint(3000, 90000)
        if kind == "index swap":                  # every index fund replaces S0 with S1, in the same proportion
            have[old] = r.randint(3000, 90000)
            have.pop(new, None)
        late, wait, ds = r.choice([5, 5, 5, 6]), r.choice([0, 0, 0, 1, 2]), []
        due = {}
        for i, d in enumerate(days):
            if i:
                money = r.choice([1, 1, 1, 1.03, 0.97, 1.2])
                have = {s: max(1, round(n * money)) for s, n in have.items()}
            for t in (old, old2) if kind in ("stock deal", "cash deal", "two deals") else (old,) if kind == "index swap" else ():
                if i == late and t in have:
                    n = have.pop(t)
                    if t in deals:
                        due[deals[t]] = (i + wait, int(prev[t] * ratio[t]))
                    elif kind == "index swap":
                        have[new] = round(n * 0.8)
            for a, (when, n) in list(due.items()):
                if i == when:
                    extra = r.choice([0, 0, 0, 0.5, -1.0, 1.5])            # real buying, or the new shares sold at once
                    had = have.get(a, 0)
                    have[a] = max(1, had + n + round((had + n) * extra) if extra > 0 else had + (n if extra == 0 else round(n * r.uniform(0.1, 0.6))))
                    real[(f, d, a)] = (extra, had, n, money)
                    del due[a]
            if i == 9 and r.random() < 0.3:
                s = r.choice([x for x in have if x not in (new, new2)])
                have[s] *= 3
                real[(f, d, s)] = ("buy", 0, 0, money)
            ds.append((d, dict(have)))
            prev = dict(have)
        out[f] = ds
    return kind, deals, ratio, funds, out, real, price


for seed in range(300):
    kind, truth, ratio, funds, days, real, price = world(seed)
    found = {m["old"]: m for m in mergers.find(days, funds)}
    for t, m in found.items():
        bad(t in truth and truth[t] == m["new"] and abs(m["ratio"] / ratio[t] - 1) < 0.004, f"no false deals: world {seed} {kind} {m}")
    clean = Counter()
    for (f, d, a), (x, had, n, money) in real.items():
        for t, k in truth.items():
            if k == a and x == 0 and money == 1 and had and dict(days[f]).get(d):
                i = [z for z, _ in days[f]].index(d)
                if t in days[f][i - 1][1]:          # new shares on the very day the old ones left
                    clean[(t, funds[f])] += 1
    for t in truth:
        if len({c for (o, c) in clean if o == t}) >= mergers.COMPANIES:
            bad(t in found, f"real deals found: world {seed} {t}")
    deals = {t: found.get(t) or {"old": t, "new": a, "ratio": ratio[t]} for t, a in truth.items()}
    for f, ds in days.items():
        got, gone = mergers.handed(deals, ds)
        line = lambda s, n: {"shares": n, "price": price[s], "value": n * price[s], "weight": 1.0, "listing": s, "ticker": s, "name": s}
        for (d0, a), (d1, b) in zip(ds, ds[1:]):
            c = site_data.compare({s: line(s, n) for s, n in a.items()}, {s: line(s, n) for s, n in b.items()}, None, got.get(d1), gone.get(d1, ()))
            bought = {i["id"] for i in c["added"] + c["raised"]}
            for t, k in truth.items():
                bad(t not in {i["id"] for i in c["sold"]}, f"a bought-out company isn't a sale: world {seed} {f} {d1}")
                x = real.get((f, d1, k))
                if x and k in got.get(d1, {}) and not c["resize_pct"]:
                    if x[0] in (0, -1.0):
                        bad(k not in bought, f"handed-over shares aren't a purchase: world {seed} {f} {d1} {x} {[i for i in c['raised'] if i['id'] == k]}")
                    else:
                        bad(k in bought, f"real buying the same day still counts: world {seed} {f} {d1} {x}")
                        n = {i["id"]: i for i in c["raised"]}.get(k)
                        lo, hi = sorted(((1 + x[0]) / x[3] - 1, x[0]))         # new money that day blurs it a little
                        bad(n and lo - 0.06 < n["change_pct"] / 100 < hi + 0.06, f"... and by the right amount: world {seed} {x} {n}")
            if real.get((f, d1, next(iter(bought), None)), [None])[0] == "buy":
                N["other buys seen"] += 1
        # the same answer over a longer look back
        dates = [d for d, _ in ds]
        pos = {d: {s: {"shares": n, "price": price[s], "value": n * price[s], "main": True} for s, n in h.items()} for d, h in ds}
        size = {d: sum(x["value"] for x in p.values()) for d, p in pos.items()}
        w = buildup.compare(pos, dates, 11, 9, {}, size, {}, got, gone)
        for t, k in truth.items():
            bad(t not in w["sold"], f"... nor over two weeks: world {seed} {f}")
            xs = [x for (g, _, a), x in real.items() if g == f and a == k]
            if xs and any(k in v for v in got.values()):
                if xs[0][0] in (0, -1.0):
                    b = w["bought"].get(k)
                    bad(not b or (b["times"] or 9) < 1.1, f"handed-over shares aren't a build-up: world {seed} {f} {xs} {b}")
                elif xs[0][0] == 1.5:
                    bad(k in w["bought"], f"real buying is a build-up: world {seed} {f} {xs}")

# written down once, kept, and used again
common.DATA = tempfile.mkdtemp()
os.makedirs(os.path.join(common.DATA, "status"))
for seed in range(300):
    kind, truth, ratio, funds, days, real, price = world(seed)
    if kind == "stock deal" and mergers.find(days, funds):
        one = mergers.known(days, funds, {"S0": ("Old Co", "OLD"), "S1": ("New Co", "NEW")})
        two = mergers.known(days, funds, {})
        bad(set(one) == set(two) == {"S0"} and len(mergers.load()) == 1, "a deal is written down once: file")
        break
print(dict(N))
for b in BAD[:15]:
    print("PROBLEM", b)
print("ALL GOOD" if not BAD else f"{len(BAD)} PROBLEMS")
sys.exit(bool(BAD))
