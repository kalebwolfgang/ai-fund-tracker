"""The other end of the same answers (Dec 28, 2026): when a bucket is surest that a stock will NOT fall 20%+ in a year (or 10%+ in 3 months), how often is that right? Uses the chances conviction.py saved, all about years the learner had not seen.
Also: how many of those were up, up 5%+, and what the middle one made; year by year for the worst year. And the surest losers by name, to see that they are real falls and not splits.        results: safe_side.csv"""
from conviction import *
Q, yr = questions(), YEAR[DAYS]
cum = np.cumsum(np.log1p(returns()), 0, dtype=np.float64)
R = np.full((len(DAYS), M), np.nan, np.float32)
for a, t in enumerate(DAYS):
    if t + 253 < N:
        R[a] = np.expm1(cum[t + 253] - cum[t + 1])
rows = []
for b in ("prices", "results", "managers", "insiders", "congress", "against", "news", "groups", "funds", "ALL TOGETHER"):
    for q, h in (("drop 1y", 252), ("drop 3m", 63)):
        p = CACHE.replace(".pkl", f"_P_{b.replace(' ', '_')}_{q.replace(' ', '_')}.npy")
        if not os.path.exists(p):
            continue
        P, Y = np.load(p), Q[q]
        for share in (.10, .05, .01):
            d = []
            for t in range(len(DAYS)):
                g = np.where(np.isfinite(P[t]) & np.isfinite(Y[t]))[0]
                if len(g) < 60:
                    continue
                o = g[np.argsort(P[t, g], kind="stable")[:max(int(len(g) * share), 5)]]
                d.append((yr[t], 1 - Y[t, o].mean(), 1 - Y[t, g].mean(), np.nanmean(R[t, o] > 0), np.nanmean(R[t, g] > 0), np.nanmean(R[t, o] >= .05), np.nanmedian(R[t, o]), np.nanmedian(R[t, g])) )
            d = np.array(d); ys = {int(y): d[d[:, 0] == y, 1].mean() for y in np.unique(d[:, 0])}
            m = d.mean(0)
            rows.append(dict(bucket=b, question="no " + q, share=share, right=m[1] * 100, usual=m[2] * 100, worst_year=min(ys.values()) * 100, up=m[3] * 100, usual_up=m[4] * 100, up5=m[5] * 100, middle=m[6] * 100, usual_middle=m[7] * 100))
            if q == "drop 1y" or share == .05:
                print(f"{b:13} no {q}, safest {share:4.0%}: right {m[1]:.1%} (usual {m[2]:.0%}), worst year {min(ys, key=ys.get)} {min(ys.values()):.0%}" + (f" | up {m[3]:.0%} (usual {m[4]:.0%}), up 5%+ {m[5]:.0%}, middle return {m[6]:+.1%} (usual {m[7]:+.1%})" if q == "drop 1y" else ""), flush=True)
pd.DataFrame(rows).round(2).to_csv(os.path.join(HERE, "safe_side.csv"), index=False)
P, Y = np.load(CACHE.replace(".pkl", "_P_prices_drop_1y.npy")), Q["drop 1y"]
for d in ("2015-06-30", "2019-06-28", "2021-06-30", "2024-06-28"):
    t = np.searchsorted(DAYS, day(d)); g = np.where(np.isfinite(P[t]) & np.isfinite(Y[t]))[0]; o = g[np.argsort(P[t, g])]
    print(d, "surest losers:", " ".join(f"{CO.symbol.iloc[j]}{R[t, j]:+.0%}" for j in o[::-1][:14]), "| safest:", " ".join(f"{CO.symbol.iloc[j]}{R[t, j]:+.0%}" for j in o[:14]))
