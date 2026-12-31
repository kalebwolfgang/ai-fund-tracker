"""STEP 3 of k9/PLAN.md: fewer pieces, and mixes of changes. Fair choice: the best of one half judged on the other.      python k9/simple.py      results: k9/parts.csv, k9/mixes.csv"""
S_ = open("k9/changes.py").read()
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): exec(S_[:S_.index('pd.DataFrame(rows, columns=["change"]')])
import itertools
print("THE PARTS, every choice of them, with and without forecast jumps"); o = []
for n in (1, 2, 3, 4):
    for ps in itertools.combinations(ALLP, n):
        for j in (True, False): r = row(build7(parts=ps, jumps=j)); o.append(("+".join(ps) + (" + jumps" if j else ""), *r))
H_ = ["what"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall"]; P_t = pd.DataFrame(o, columns=H_); P_t.round(2).to_csv("k9/parts.csv", index=False); print(P_t.sort_values("all_score", ascending=False)[H_[:13]].round(1).to_string(index=False))
print("\nTHE SIMPLE K7: only what B says is needed"); V_ = dict(parts=("votes",), jumps=False, run=False); say("votes only, set back monthly, no jumps", row(build7(**V_))); say("votes only, winners grow", row(build7(parts=("votes",), jumps=False)))
SW = {"noclimb": "p", "nofar": "far", "norun": "run", "nojumps": "jumps", "D1": "cl", "D3": "cl", "D4": "cl", "E1": "rs", "E2": "rs", "F2": "f2", "G3": "hot", "A1": "vt"}; res = []
clv = {(): None, ("D1",): climbs(S1), ("D3",): climbs(extra=ST_), ("D4",): climbs(extra=pct(own126))}; rsv = {(): None, ("E1",): climbs(RS, extra=h_help(gsa - gr)), ("E2",): climbs(RS, extra=h_help(rel("operating profit up, against assets")))}; rcF = recipe(out=F2x); JF = jumps_for(heat(rcF)); g3 = lambda z, h: hist(h) & (h > 0)
for ck, cl in list(clv.items()) + [(("noclimb",), None)]:
    for rk, rs_ in rsv.items():
        for f2 in ((), ("F2",)):
            for a1 in ((), ("A1",)):
                cl_ = cl if not f2 else climbs(S1 if "D1" in ck else None, extra=ST_ if "D3" in ck else pct(own126) if "D4" in ck else None, out=F2x); rc_ = rcF if f2 else s
                vt = (sv if not a1 else vt_(nk_)) if not f2 else votes(lists(C1[0] if cl_ is None else cl_, C2[0], rc_), rc_, out=F2x) if not a1 else np.where(F2x, np.nan, vt_(nk_))
                for ff in ((), ("nofar",)):
                    for rn in ((), ("norun",)):
                        for jj in ((), ("nojumps",)):
                            for gg in ((), ("G3",)): k = ck + rk + f2 + a1 + ff + rn + jj + gg; res.append(("+".join(k) or "BASE", len(k), *row(build7(cl=cl_, rs=rs_, rc=rc_, vt=vt, far=NO if ff else None, run=not rn, jumps=not jj, hot=g3 if gg else None, J=JF if f2 else None, parts=ALLP if "noclimb" not in ck else ALLP[1:]))))
X_t = pd.DataFrame(res, columns=["mix", "n"] + H_[1:]); X_t.round(2).to_csv("k9/mixes.csv", index=False); b = X_t[X_t.mix == "BASE"].iloc[0]; print("\n", len(X_t), "MIXES. base", b[["old_points", "old_score", "new_points", "new_score", "all_points", "all_score", "all_worst"]].astype(float).round(2).tolist())
sh_ = ["mix", "old_points", "old_score", "new_points", "new_score", "all_points", "all_score", "all_worst"]; print("best by score over all years:\n", X_t.sort_values("all_score", ascending=False).head(8)[sh_].round(2).to_string(index=False))
ok_m = X_t[(X_t.old_score > b.old_score) & (X_t.new_score > b.new_score) & (X_t.all_worst > b.all_worst - 1)]; print("better in both halves and not deeper:", len(ok_m), "\n", ok_m.sort_values("all_score", ascending=False).head(12)[sh_].round(2).to_string(index=False))
for x, y in (("old", "new"), ("new", "old")):
    t = X_t.sort_values(x + "_score", ascending=False).head(10); print(f"FAIR: the 10 best of {x} make in the other half", t[y + "_score"].mean().round(2), "score,", t[y + "_points"].mean().round(1), "points | base", round(b[y + "_score"], 2), round(b[y + "_points"], 1), "| the very best:", t.iloc[0].mix, round(t.iloc[0][y + "_score"], 2))
print("alike: score of one half against the other over all mixes", round(float(X_t.old_score.corr(X_t.new_score)), 2))
print("what each adds on average, score old/new, points old/new:"); [print(f"   {k:9}", [round(float(X_t[X_t.mix.str.contains(k)][q].mean() - X_t[~X_t.mix.str.contains(k)][q].mean()), 2) for q in ("old_score", "new_score", "old_points", "new_points")]) for k in SW]
