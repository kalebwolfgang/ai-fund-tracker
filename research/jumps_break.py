"""BREAK THE SALES JUMPS (after jumps2.py; saved before the run).      python jumps_break.py       results: jumps_break.csv
 1 HINDSIGHT: the 240 companies were read because they were at SOME time among the 100 biggest tech companies. A company that was still smaller on the day of its jump is in the list only because it grew later. So: only cases that were among the 100 biggest tech companies THAT day.
 2 SLOW PRICES: our free long prices are not fresh every day, so the jump of the report day could show up after we bought. So: buy 1, 3, 5, 10, 21 trading days later.
 3 both together: that is the honest number from now on. Then all 44 plates again, honest (in the list that day, bought 5 days later).
 4 the honest best without its 5 best cases, without each year, 3 and 10% a case, 0.5% a trade; against random companies of the list on the same days."""
SRC5 = open("jumps2.py").read(); exec(SRC5[:SRC5.index("rows = []; P = {}")]); rows = []; E["intt"] = [bool(TT[k, m]) for k, m in zip(E.k, E.m)]; print("cases that were among the 100 biggest tech that day:", f"{E.intt.mean():.0%}")
def note(n, p): r = row(p); say(n, r); rows.append((n, *r)); return r
def cases(kd, cs, ex, tt=False, late=0):
    m = E[kd].values.copy()
    for a in cs: m &= C[a]
    if tt: m &= E.intt.values
    L = []
    for r in E[m].itertuples():
        q = int(r.q) + late; e = out_day(r, ex, q)
        if q < N - 2 and e > q: L.append((q, e, int(r.j)))
    return L
b = note("K5", K5); best = ("sales", ("profit up",), "126 days"); ld = lambda L: np.array([np.expm1(CL[e, j] - CL[q, j] - LS[e] + LS[q]) * 100 for q, e, j in L])
note("as found", plate(cases(*best))[0]); note("1 only in the list that day", plate(cases(*best, tt=True))[0])
for d in (1, 3, 5, 10, 21): note(f"2 bought {d} days later", plate(cases(*best, late=d))[0])
for d in (0, 1, 3, 5, 10, 21): L = cases(*best, tt=True, late=d); note(f"3 in the list that day, {d} days later ({len(L)} cases, {ld(L).mean():+.1f} each)", plate(L)[0])
print("jump on the first 10 days after buying, average against SPY by day:", np.round([np.mean([np.expm1(np.log1p(R[q + i, j]) - np.log1p(SPY[q + i])) * 100 for q, e, j in cases(*best, tt=True) if q + 10 < N]) for i in range(1, 11)], 2))
print("\nALL 44, honest"); res = []; PP = {}
for kd, cl in SETS.items():
    for cs in [()] + [(a,) for a in cl] + ([tuple(cl)] if cl else []):
        for ex in EX: L = cases(kd, cs, ex, True, 5); p, u = plate(L); v = ld(L); l = np.array([q >= day("2019-01-01") for q, e, j in L]); r = row(p); res.append((kd, " + ".join(cs) or "alone", ex, len(L), v[~l].mean(), v[l].mean(), u, *r)); PP[kd, " + ".join(cs) or "alone", ex] = (L, p)
o = pd.DataFrame(res, columns=["kind", "clues", "exit", "cases", "lead_old", "lead_new", "used"] + [a + b_ for a in ("old_", "new_", "all_") for b_ in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall"]); o.round(2).to_csv("jumps_break.csv", index=False); pd.set_option("display.width", 300); print(o[["kind", "clues", "exit", "cases", "lead_old", "lead_new", "used", "old_points", "old_score", "new_points", "new_score", "all_points", "all_score", "all_worst", "all_fall", "may_points", "may_score"]].round(1).to_string(index=False)); print("better points in both halves", f"{((o.old_points > b[0]) & (o.new_points > b[4])).mean():.0%}", "better score in both", f"{((o.old_score > b[1]) & (o.new_score > b[5])).mean():.0%}", "| average of all 44:", o[["old_points", "old_score", "new_points", "new_score", "all_points", "all_score", "all_worst", "all_fall"]].mean().round(1).to_dict())
for x, y in (("old", "new"), ("new", "old")): t = o.sort_values(x + "_score", ascending=False).iloc[0]; print(f"FAIR chosen on {x}: {t.kind}, {t.clues}, {t.exit} | other half {t[y + '_points']:+.1f}, {t[y + '_score']:.2f}")
L = PP["sales", "profit up", "126 days"][0]; v = ld(L); print("\n4"); r0 = note("honest: sales jump + profit up, 126 days", plate(L)[0]); SY = [str(q) for q in meta["SYM"]]; o_ = np.argsort(-v); print("  best", [(SY[L[i][2]], DATES[L[i][0]][:7], round(v[i])) for i in o_[:8]], "worst", [(SY[L[i][2]], DATES[L[i][0]][:7], round(v[i])) for i in o_[-6:]], "ahead", f"{np.mean(v > 0):.0%}", "middle", round(np.median(v), 1)); note("without its 5 best cases", plate([L[i] for i in o_[5:]])[0]); note("without its 10 best cases", plate([L[i] for i in o_[10:]])[0]); [note(f"{z:.0%} a case", plate(L, sl=z)[0]) for z in (.03, .1)]; [note(f"without cases of {y}", plate([x for x in L if DATES[x[0]][:4] != y])[0]) for y in ("2013", "2016", "2017", "2020", "2021", "2023", "2024", "2025", "2026")]
a = np.array([row(plate([(q, e, int(np.random.default_rng(1000 * z + i).choice(COL[k_][TT[k_]]))) for i, (q, e, j) in enumerate(L) for k_ in [min(int(np.searchsorted(D, q)), len(D) - 1)]])[0]) for z in range(100)]); print("  random tech companies of the list, same days: middle", np.median(a[:, [0, 1, 4, 5, 8, 9, 10]], 0).round(1), "| ours beats", [f"{np.mean(a[:, i] < r0[i]):.0%}" for i in (0, 1, 4, 5, 8, 9, 10)])
