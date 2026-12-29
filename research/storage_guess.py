"""The guess written down in README (batch 3) before reading these five: computers and storage do WORSE after weaker words.   PYTHONPATH=. python storage_guess.py"""
from side_by_side import *
x = load(); NEW = ["WDC", "SNDK", "STX", "PSTG", "DELL_1571996"]; OLD_ = ["HPQ", "NTAP", "DELL_826083", "EMC", "HPE"]; rng = np.random.default_rng(5); c = "words weaker"
for n, L in (("the five it came from", OLD_), ("THE FIVE NEW ONES", NEW)):
    g = x[x.ticker.isin(L) & x[c].notna() & x[Y].notna()]; r = line(g, c); print(n, {k: round(float(v), 1) for k, v in r.items()})
    for w, h in (("before mid 2015", g[g.filed < "2015-06"]), ("since", g[g.filed >= "2015-06"])): r = line(h, c); print("   ", w, {k: round(float(v), 1) for k, v in r.items()})
    gap = lambda f: g.own[f == 1].mean() - g.own[f == 0].mean(); P = [v[c].to_numpy() for _, v in g.groupby("ticker", sort=False)]; real = gap(np.concatenate(P)) if False else gap(g[c].to_numpy()); g = g.sort_values(["ticker", "filed"]); P = [v[c].to_numpy() for _, v in g.groupby("ticker")]; s = [gap(np.concatenate([np.roll(p, rng.integers(len(p))) for p in P])) for _ in range(2000)]
    print(f"    gap {real:+.1f}; luck gives one this low {100 * np.mean(np.array(s) <= real):.0f}% of the time")
