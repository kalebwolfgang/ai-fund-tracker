"""Buying LESS of what is dangerous, and the teams on smaller companies (Kaleb's go-ahead, Dec 28, 2026). RULES AND VERSIONS SAVED TO GITHUB BEFORE ANY RUN.     LAB= python sizes.py size | python sizes.py small      results: sizes.csv, small.csv

SIZE. The picks stay the same (30 stocks a team, 1,000 biggest); only how much of each changes. Danger = the plain card of points.py (0 safest, 1 most dangerous). Calm = 1 / last year's daily swings.
  1 equal, as now     2 by calm: calmer stocks get more, all money in stocks     3 danger 70%+ gets half, the rest shared by the others     4 danger 70%+ gets half, the rest waits in SPY     5 danger 70%+ gets a quarter, the rest in SPY
  CONTROLS: 6 the same share of the money in SPY as version 4 used, all stocks equal (does 4 do more than just own less?)      7 half for a RANDOM 30-70% of the picks, as many as 4 had, rest in SPY (10 times)
  BETTER = a higher score than equal in BOTH 2012-18 and 2019-26 for the two-team account, and than control 6.
SMALL. The same teams on the 1,001st to 2,000th and the 2,001st to 4,000th biggest company, 30 and 60 stocks. Cost of all that is traded: 0.15% for the big, 0.5% for the middle, 1% for the small ones (wide gaps between buyer and seller), and half and double
  that. A stock can only be bought on a day it really had a new price. Teams: strength; research against price; fewer shares than a year ago; each also without the 30% most dangerous (danger is told better among small companies); and strength / research side by side.
  CONTROL: 20 random teams from the same companies at the same cost.      WORTH IT = ahead of SPY and of the same team on big companies, in both spans, after costs."""
import sys
if sys.argv[1] == "small":
    import os
    os.environ["LAB"] = "wide"
from lab import *

T, V = table(), value()
P = np.cumsum(LR, 0, dtype=np.float64); S_ = np.cumsum(np.log1p(SPY))[:, None]
b = lambda k: (P - S_) - np.r_[np.full((k, M), np.nan), (P - S_)[:-k]]
year = np.r_[np.full((21, M), np.nan), b(231)[:-21]].astype(np.float32); half = b(126).astype(np.float32); above = (P - pd.DataFrame(P).rolling(200).mean().values).astype(np.float32); del P
vol = pd.DataFrame(LR).rolling(252, min_periods=200).std().values.astype(np.float32)
z = np.load("/tmp/points_card.npz")
wide_keys = list(pickle.load(open("/tmp/lab_wide.pkl", "rb"))["keep"]) if sys.argv[1] == "size" else KS
at = {k: i for i, k in enumerate(wide_keys)}; col = np.array([at.get(k, -1) for k in KS])
dg = np.where(col >= 0, z["danger"][:, np.maximum(col, 0)], np.nan); DAN = np.full((N, M), np.nan, np.float32); dd = z["days"]
for i, t in enumerate(dd):
    DAN[t:dd[i + 1] if i + 1 < len(dd) else N] = dg[i]
RET, UNI = returns(), universe()
PARTS = (("old", "2012-01-03", day("2018-12-31")), ("new", "2019-01-02", N - 1))


def acc(score, start, end, off, n=30, how="equal", cost=COST, uni=None, spy_share=None, pick=None, rng=None):
    """lab.account with sizes, a choice of universe, and buying only at a new price."""
    U = UNI if uni is None else uni
    w, idle, out, stat = np.zeros(M), 1., [1.], []
    for t in range(start, end):
        gone = np.isnan(PRICE[t + 1]) & (w > 0)
        w = w * (1 + RET[t + 1]); idle = idle * (1 + SPY[t + 1]) + w[gone].sum(); w[gone] = 0
        if t == start or (t - start - 1) % 21 == off:
            s = np.where(U[t], score[t], np.nan); o = np.argsort(-np.nan_to_num(s, nan=-9e9))[:np.isfinite(s).sum()]
            new = [j for j in o[:3 * n] if w[j] > 0][:n]
            for j in o:
                if len(new) >= n: break
                if w[j] == 0 and LR[t + 1, j] != 0: new.append(j)
            tot, zz = w.sum() + idle, np.zeros(M)
            if len(new) >= 10:
                q = np.ones(len(new)); d = np.nan_to_num(DAN[t, new], nan=.5); full = len(new) / n
                if how == "calm": q = 1 / np.clip(vol[t, new], .005, .1); q = q / q.sum() * full
                elif how == "half": q = np.where(d >= .7, .5, 1.); q = q / q.sum() * full
                elif how in ("half spy", "quarter spy"): q = np.where(d >= .7, .5 if how[0] == "h" else .25, 1.) / n; stat.append(q.sum())
                elif how == "random spy": k = int((d >= .7).sum()); q = np.ones(len(new)); q[rng.permutation(len(new))[:k]] = .5; q = q / n
                elif how == "less": q = np.full(len(new), spy_share / n)
                else: q = q / n
                zz[new] = q * tot
            tr = np.abs(zz - w).sum(); idle = (tot - zz.sum()) * (1 - cost * tr / tot); w = zz * (1 - cost * tr / tot)
        out.append(w.sum() + idle)
    acc.share = np.mean(stat) if stat else 1.
    return np.array(out)


def runs(score, offs=(0, 7, 14), **k):
    out = {}; sh = []
    for nm, a, e in PARTS:
        out[nm] = np.mean([acc(score, day(a), e, o, **k) for o in offs], 0); sh.append(acc.share)
    runs.share = np.mean(sh)
    return out


def together(A, B):
    out = {}
    for nm in A:
        r = np.array([np.r_[0, p[1:] / p[:-1] - 1] for p in (A[nm], B[nm])]); w = np.ones(2) / 2; v = [1.]
        for t in range(1, r.shape[1]):
            w = w * (1 + r[:, t]); v.append(w.sum())
            if t % 63 == 0: w = np.full(2, w.sum() / 2)
        out[nm] = np.array(v)
    return out


rows = []


def tell(name, A, quiet=False):
    g = {nm: grade(A[nm], day(a)) for nm, a, e in PARTS}; o, n = g["old"], g["new"]
    if not quiet:
        print(f"{name:58} 2012-18 {o['all']:+5.1f}, won {o['won']} of 7, score {o['score']:+.1f}, worst {o['worst12']:+.0f} | 2019-26 {n['all']:+5.1f}, won {n['won']} of 8, score {n['score']:+.1f}, worst 12 months {n['worst12']:+.0f}, deepest fall {n['drop']:.0f}%", flush=True)
        rows.append(dict(name=name, **{f"{k}_{a}": round(float(g[a][k]), 2) for a in ("old", "new") for k in ("all", "won", "score", "worst12", "drop")}))
    return g


STR = lambda: mean_rank([year, half, above], 3)
RES = lambda: np.where(T["research_and_development"] > 0, T["research_and_development"], np.nan) / V
if sys.argv[1] == "size":
    s, r = STR(), rk(RES())
    share = {}
    for how, nm in (("equal", "1 equal"), ("calm", "2 by calm"), ("half", "3 dangerous half, rest to the others"), ("half spy", "4 dangerous half, rest SPY"), ("quarter spy", "5 dangerous a quarter, rest SPY")):
        A = runs(s, how=how); share[how, 0] = runs.share; B = runs(r, how=how); share[how, 1] = runs.share
        tell(nm + ": strength", A); tell(nm + ": research", B); tell(nm + ": TWO TEAMS", together(A, B))
    print("money in stocks in version 4:", {("strength", "research")[k[1]]: round(float(v), 2) for k, v in share.items() if k[0] == "half spy"})
    tell("6 control, less of everything: TWO TEAMS", together(runs(s, how="less", spy_share=share["half spy", 0]), runs(r, how="less", spy_share=share["half spy", 1])))
    c = [tell("", together(runs(s, offs=(0, 10), how="random spy", rng=np.random.default_rng(i)), runs(r, offs=(0, 10), how="random spy", rng=np.random.default_rng(50 + i))), True) for i in range(10)]
    print("7 control, a random few half (10 times): 2012-18 %+.1f, score %.1f | 2019-26 %+.1f, score %.1f (best %.1f), worst 12 months %+.0f" % tuple([np.median([g["old"][k] for g in c]) for k in ("all", "score")] + [np.median([g["new"][k] for g in c]) for k in ("all", "score")] + [max(g["new"]["score"] for g in c), np.median([g["new"]["worst12"] for g in c])]))
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "sizes.csv"), index=False)
else:
    order = np.full((N, M), 9999, np.int16)
    for t in range(245, N, 21):
        o = np.argsort(-np.where(UNI[t], np.nan_to_num(V[t]), -1)); x = np.empty(M, np.int16); x[o] = np.minimum(np.arange(M), 9999); order[t:t + 21] = x
    FEW = -(T["shares"][:] / T["shares_ago"][:])
    for nm, lo, hi, cost in (("big 1,000", 0, 1000, .0015), ("1,001 to 2,000", 1000, 2000, .005), ("2,001 to 4,000", 2000, 4000, .01)):
        u = UNI & (order >= lo) & (order < hi); rr = lambda x: rk(x, u); print("\n" + nm, "cost", cost)
        s = (rr(year) + rr(half) + rr(above)) / 3; r = rr(RES()); f = rr(FEW); d = np.nan_to_num(rr(DAN), nan=.5)
        for n in (30, 60):
            A, B = runs(s, uni=u, cost=cost, n=n), runs(r, uni=u, cost=cost, n=n)
            tell(f"{nm}: strength, {n}", A); tell(f"{nm}: research, {n}", B); tell(f"{nm}: strength / research, {n}", together(A, B)); tell(f"{nm}: fewer shares, {n}", runs(f, uni=u, cost=cost, n=n))
        for x, y in ((s, "strength"), (r, "research"), (f, "fewer shares")):
            tell(f"{nm}: {y}, not the 30% most dangerous, 30", runs(np.where(d <= .7, x, np.nan), uni=u, cost=cost))
        if lo:
            for k in (.5, 2):
                tell(f"{nm}: strength / research, 30, cost x{k}", together(runs(s, uni=u, cost=cost * k), runs(r, uni=u, cost=cost * k)))
        c = [tell("", runs(np.random.default_rng(i).random((1, M)).repeat(N, 0).astype(np.float32), offs=(0,), uni=u, cost=cost), True) for i in range(20)]
        print("20 random teams: 2012-18 middle %+.1f, best %+.1f | 2019-26 middle %+.1f, best %+.1f" % (np.median([g["old"]["all"] for g in c]), max(g["old"]["all"] for g in c), np.median([g["new"]["all"] for g in c]), max(g["new"]["all"] for g in c)))
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "small.csv"), index=False)
