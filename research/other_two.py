"""The two buckets that can't rank single stocks, with a number all the same (Dec 28, 2026). Saved before the run.      python other_two.py        results: other_two.csv
FED, July 2000 to now. Each month: has the Fed's target rate gone down, stood still or gone up over the last 3, 6 and 12 months? Then: how often was SPY up, up 5%+, or down 10%+ 3 and 12 months later, and did tech beat SPY?
  SCORE = of one month before a rise of SPY and one before a fall, how often the rule puts them right (50 = coin flip). The rule (falling = good or bad) is taken from 2000 to 2012 and scored on 2013 to now.
ETF MONEY. 33 funds with their share counts back to their start: the 5 that took in the most money in a month against the usual fund: up, up 5%+, ahead of the average fund a year later; older and newer half."""
import os
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); LONG = os.path.join(HERE, "..", "data", "long", "")
e = pd.read_csv(LONG + "funds_1999.csv"); f = pd.read_csv(LONG + "fed_rate.csv")
c = e.pivot(index="day", columns="etf", values="close"); d = e.pivot(index="day", columns="etf", values="dividend").fillna(0).astype(float)
lv = np.log((c + d.reindex(c.index).fillna(0)) / c.shift(1)).fillna(0).cumsum()
r = f.set_index("day").high.fillna(f.set_index("day").rate).reindex(sorted(set(f.day) | set(c.index))).ffill().reindex(c.index).values
D = c.index.values; N = len(D); rows = []


def auc(p, y):
    q = pd.Series(p).rank().values; a = y.sum(); b = len(y) - a
    return (q[y > 0].sum() - a * (a + 1) / 2) / (a * b) * 100 if a > 2 and b > 2 else np.nan


t0 = np.searchsorted(D, "2001-07-10")
T = np.arange(t0, N, 21)
print("FED, months", len(T), D[T[0]], "to", D[-1])
for h, hn in ((63, "3 months"), (252, "1 year")):
    t = T[T + 1 + h < N]
    y = lv.SPY.values[t + 1 + h] - lv.SPY.values[t + 1]; tech = lv.QQQ.values[t + 1 + h] - lv.QQQ.values[t + 1] - y
    for k, kn in ((63, "3 months"), (126, "6 months"), (252, "12 months")):
        x = r[t] - r[t - k]
        old = D[t] < "2013"
        for what, z in (("SPY up", y > 0), ("tech beats SPY", tech > 0)):
            side = 1 if (auc(x[old], z[old]) or 50) >= 50 else -1
            s = auc(side * x[~old], z[~old])
            g = {n: z[m] for n, m in (("falling", x < -.1), ("still", np.abs(x) <= .1), ("rising", x > .1))}
            st = np.where(x < -.1, -1, np.where(x > .1, 1, 0)); runs = {v: sum((st[1:] == v) & (st[:-1] != v)) + (st[0] == v) for v in (-1, 0, 1)}
            print(f"  rate over {kn:9} -> {what:14} in {hn:8}: 2001-12 {'rising' if side > 0 else 'falling'} was good, score {auc(side * x[old], z[old]):.0f}; 2013 on {s:.0f} | " + ", ".join(f"{n} {v.mean():.0%} of {len(v)}" for n, v in g.items()) + f" | usual {z.mean():.0%} | stretches falling {runs[-1]}, still {runs[0]}, rising {runs[1]}")
            rows.append(dict(bucket="fed", way=f"rate over {kn}", question=what, span=hn, old_score=auc(side * x[old], z[old]), new_score=s, falling=g["falling"].mean(), still=g["still"].mean(), rising=g["rising"].mean(), usual=z.mean()))
    lvl = r[t]
s = pd.read_csv(os.path.join(HERE, "..", "data", "fund_stats.csv"), usecols=["fund", "as_of", "shares_outstanding", "nav"], low_memory=False)
p = pd.concat([pd.read_csv(os.path.join(HERE, "..", "data", "outside", "etf_prices.csv.xz")), pd.read_csv(LONG + "etfs.csv")]).drop_duplicates(["day", "etf"]).pivot(index="day", columns="etf", values="close")
sh = s.pivot_table(index="as_of", columns="fund", values="shares_outstanding", aggfunc="last"); na = s.pivot_table(index="as_of", columns="fund", values="nav", aggfunc="last")
use = [x for x in sh if sh[x].notna().sum() > 500]
days = [x for x in D if "2010" <= x]
n = len(days)
X, K = np.full((n, len(use)), np.nan), np.full((n, len(use)), np.nan)
for i, u in enumerate(use):
    q = na[u].reindex(days) if u in na and na[u].notna().sum() > 500 else (p[u].reindex(days) if u in p else pd.Series(np.nan, days))
    a = np.log(q / q.shift(1)); a = a.where(a.abs() < .35, 0)
    k = np.log(sh[u].reindex(days).ffill(limit=5) / sh[u].reindex(days).ffill(limit=5).shift(1)); k = k.where(k.abs() < .4, 0)
    X[:, i], K[:, i] = np.where(q.notna(), a.fillna(0).cumsum(), np.nan), np.where(q.notna(), k.fillna(0).cumsum(), np.nan)
print("ETF MONEY,", len(use), "funds")
for w, wn in ((21, "month"), (63, "3 months")):
    for h, hn in ((63, "3 months"), (252, "1 year")):
        o = []
        for t in range(300, n - h - 2, 21):
            x, y = K[t] - K[t - w], np.expm1(X[t + 2 + h] - X[t + 2]); g = np.isfinite(x) & np.isfinite(y)
            if g.sum() < 12:
                continue
            x, y = x[g], y[g]; b = np.argsort(-x)[:5]; l = np.argsort(x)[:5]; m = y.mean()
            o.append((t, (y > 0).mean(), (y[b] > 0).mean(), (y >= .05).mean(), (y[b] >= .05).mean(), (y > m).mean(), (y[b] > m).mean(), (y[l] > m).mean(), auc(x, y > m), y[b].mean() - m))
        o = np.array(o); q = len(o) // 2; a = lambda c, s=slice(None): np.nanmean(o[s, c])
        print(f"  most money in over a {wn} -> {hn}: score {a(8):.1f} (older {a(8, slice(0, q)):.1f}, newer {a(8, slice(q, None)):.1f}) | top 5 up {a(2):.0%} (usual {a(1):.0%}), +5% {a(4):.0%} ({a(3):.0%}), beat the average fund {a(6):.0%} ({a(5):.0%}), the 5 losing most money {a(7):.0%} | extra {a(9):+.1%} | {len(o)} months")
        rows.append(dict(bucket="etf money", way=f"money in, {wn}", question="beats the average fund", span=hn, old_score=a(8, slice(0, q)), new_score=a(8, slice(q, None)), usual=a(5), top5=a(6), up=a(2), usual_up=a(1)))
pd.DataFrame(rows).round(3).to_csv(os.path.join(HERE, "other_two.csv"), index=False)
