"""SALES JUMPS, steps 3 and 4 of the plan in jumps.py (run that first).      python jumps2.py       results: jumps_plate.csv
Clue sets, fixed by step 2: sales: alone | hot (25+ ahead over 6 months) | profit up | recipe's best 25 | all three.   forecast: alone | above 200 days | ahead of SPY | good money | all three.   both: alone. Four exits. = 44 plates. 5% each, at most 6 at a time, taken from K5. FAIR: the plate with the best score of 2012-18 looked at in 2019-26, and the other way round."""
import pickle, sys
SRCX = open("two_scores.py").read(); exec(SRCX[:SRCX.index('if __name__ == "__main__":')].replace("sys.argv = [sys.argv[0], \"none\"]", "sys.argv = ['x', 'none']")); J9 = pickle.load(open("/tmp/jumps.pkl", "rb")); E, REP, C = J9["E"], J9["REP"], J9["C"]; s = Q9["recipe by script"][0][0]; br = lambda q, n=10, kp=25: wait(stakes(q, n, kp), BI, heat(q, n), .5); L10 = [top(q[0], q[1]).astype(float) for q in Q9["third account"]] + [top(v, 10).astype(float) for v in SMALL.values()] + [top(s, 10).astype(float)]; vv_ = sum(L10); K5 = together([T_, T_, br(s), br(np.where(TT & (vv_ > 0), vv_ + .5 * c(pct(s)), np.nan))]); rb = np.r_[np.zeros(A0), r_(K5)]
SETS = {"sales": ["NOT not hot", "profit up", "recipe's best 25"], "forecast": ["above 200 days", "ahead of SPY 6 months", "good money"], "both": []}; EX = ("126 days", "252 days", "while it speeds up", "the same + above 200 days"); below = {}
def out_day(r, ex, q=None, j=None):
    q, j = int(r.q) if q is None else q, int(r.j) if j is None else j
    if ex in ("126 days", "252 days"): e = q + int(ex[:3])
    else:
        t_, slow = REP[r.who]; k = [t_[i] for i in range(int(r.i) + 1, len(t_)) if slow[i]]; e = min(k[0] + 1 if k else N - 1, q + 504)
        if ex[-4:] == "days":
            if j not in below: x = CL[:, j]; below[j] = x < pd.Series(x).rolling(200).mean().values
            b = np.flatnonzero(below[j][q + 1:e]); e = q + 1 + b[0] + 1 if len(b) else e
    g = np.flatnonzero(GONE[q + 1:e + 1, j]); return min(e if not len(g) else q + 1 + g[0], N - 1)
def plate(cs, base=rb, sl=.05, mx=6):
    """cs: list of (day bought, day sold, column)."""
    w, x, act = np.zeros(N), np.zeros(N), {}; cost = np.zeros(N)
    for q, e, j in sorted(cs):
        act = {a: b for a, b in act.items() if b > q}
        if j in act: continue
        if len(act) >= mx: continue
        act[j] = e; w[q + 1:e + 1] += sl; x[q + 1:e + 1] += sl * np.nan_to_num(R[q + 1:e + 1, j]); cost[q + 1] += .003 * sl; cost[min(e, N - 1)] += .003 * sl
    return np.cumprod(1 + ((1 - w) * base + x - cost)[A0:]), w[A0:].mean()
rows = []; P = {}
def note(n, p): r = row(p); say(n, r); rows.append((n, *r)); return r
b = note("K5", K5); res = []
for kd, cl in SETS.items():
    for cs in [()] + [(a,) for a in cl] + ([tuple(cl)] if cl else []):
        m = E[kd].values.copy()
        for a in cs: m &= C[a]
        Z = E[m]
        for ex in EX:
            L = [(int(r.q), out_day(r, ex), int(r.j)) for r in Z.itertuples()]; p, u = plate(L); al, ua = plate(L, np.r_[np.zeros(A0), r_(SP)], .1, 10); r = row(p); ra = row(al); lead = np.array([np.expm1(CL[e, j] - CL[q, j] - LS[e] + LS[q]) * 100 for q, e, j in L]); ld = np.array([q >= day("2019-01-01") for q, e, j in L]); days_ = np.median([e - q for q, e, j in L]); res.append((kd, " + ".join(cs) or "alone", ex, len(L), days_, lead[~ld].mean(), lead[ld].mean(), u, *r, *ra[8:12], ra[1], ra[5])); P[kd, " + ".join(cs) or "alone", ex] = (L, p)
o = pd.DataFrame(res, columns=["kind", "clues", "exit", "cases", "days", "lead_old", "lead_new", "used"] + [a + b_ for a in ("old_", "new_", "all_") for b_ in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall", "alone_points", "alone_score", "alone_worst", "alone_fall", "alone_old_score", "alone_new_score"]); o.round(2).to_csv("jumps_plate.csv", index=False); pd.set_option("display.width", 300); print(o[["kind", "clues", "exit", "cases", "days", "lead_old", "lead_new", "used", "old_points", "old_score", "new_points", "new_score", "all_points", "all_score", "all_worst", "all_fall", "may_score", "alone_points", "alone_score", "alone_worst"]].round(1).to_string(index=False)); print("by exit:\n", o.groupby("exit")[["days", "lead_old", "lead_new", "old_score", "new_score", "all_points", "all_score", "all_worst", "alone_points", "alone_score"]].mean().round(2).to_string())
for x, y in (("old", "new"), ("new", "old")): t = o.sort_values(x + "_score", ascending=False).iloc[0]; print(f"FAIR chosen on {x}: {t.kind}, {t.clues}, {t.exit} | other half {t[y + '_points']:+.1f}, {t[y + '_score']:.2f} (K5 {b[4 if y == 'new' else 0]:+.1f}, {b[5 if y == 'new' else 1]:.2f})")
k = o[(o.old_score > b[1]) & (o.new_score > b[5]) & (o.all_worst >= b[10] - .1)]; print("better than K5 in both halves:", f"{((o.old_score > b[1]) & (o.new_score > b[5])).mean():.0%} of 44, no worse worst year too: {len(k)}"); k = k.assign(low=np.minimum(k.old_score - b[1], k.new_score - b[5])).sort_values("low", ascending=False).head(4)
for t in k.itertuples():
    L, p = P[t.kind, t.clues, t.exit]; a = []
    for q_ in range(100):
        g = np.random.default_rng(q_); a.append(row(plate([(q, e, int(g.choice(COL[at_day[q]][TT[at_day[q]]]))) for q, e, j in L])[0]))
    a = np.array(a); r = row(p); print(f"LUCK {t.kind}, {t.clues}, {t.exit}: {r[8]:+.1f}, {r[9]:.2f}, {r[10]:.0f} | random tech companies on the same days: {np.median(a[:, 8]):+.1f}, {np.median(a[:, 9]):.2f}, {np.median(a[:, 10]):.0f} | beats", [f"{np.mean(a[:, i] < r[i]):.0%}" for i in (1, 5, 8, 9)]); SY = [str(q) for q in meta["SYM"]]; g = sorted([(round(float(np.expm1(CL[e, j] - CL[q, j] - LS[e] + LS[q]) * 100)), SY[j], DATES[q][:7]) for q, e, j in L], reverse=True); print("    best", g[:8], "worst", g[-6:], "| ahead", f"{np.mean([v[0] > 0 for v in g]):.0%}", "| now held:", [SY[j] for q, e, j in L if e >= N - 1])
