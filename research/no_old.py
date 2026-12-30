"""ROUND 6: K6 without OLD climbs (Kaleb, Dec 29, 2026, 9:15pm: "why did big losers come up? can we apply any of that learning to K6?"). Plan: trend_rider/PLAN.md, saved to GitHub before the run.      python no_old.py      after k6_today.py's working files are there; results: no_old.csv
RULE A: above its 200-day line for more than 252 days without a break. RULE B: 150 log points or more ahead of SPY over 3 years. Such a stock can't be bought (or, "sold": is not held either)."""
SRCF = open("five_fixes.py").read(); exec(SRCF[:SRCF.index('print("SPY in the drops"')]); import subprocess as sp_, ctypes as ct_
sp_.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", "/tmp/no_old.so", "no_old.c"], check=True); LB = ct_.CDLL("/tmp/no_old.so"); NO = np.zeros((len(D), M), np.uint8); B_ = lambda x: np.ascontiguousarray(x.astype(np.uint8))
def order(score): x = np.where(np.isfinite(score), score, -np.inf); o = np.argsort(-x, 1, kind="stable"); return np.ascontiguousarray(np.where(np.take_along_axis(x, o, 1) > -np.inf, np.take_along_axis(COL, o, 1), -1).astype(np.int32))
def acc(score, n, keep, ban=None):
    p, b, tot = order(score), B_(NO if ban is None else ban), 0
    for f in OFF: out = np.zeros(N - A0); LB.account_b(ptr(R), ptr(GONE), ptr(SPY), M, A0, N - 1, ptr(ROW[f]), ptr(p), ptr(ONE), ptr(b), W, n, keep, ct_.c_double(meta["COST"]), ptr(out)); tot = tot + out
    return tot / 7
C1, C2 = Q9["third account"][0], Q9["third account"][1]; px = np.exp(CL); cs = np.cumsum(px, 0); ab = np.zeros(CL.shape, bool); ab[200:] = px[200:] > (cs[200:] - cs[:-200]) / 200; del px, cs; run_ = np.zeros(CL.shape, np.int32)
for t in range(200, N): run_[t] = np.where(ab[t], run_[t - 1] + 1, 0)
AGE = run_[D]; UP3 = np.stack([(CL[q] - CL[max(q - 756, 0)] - LS[q] + LS[max(q - 756, 0)]) * 100 for q in D]); A_ = lambda d=252: AGE > d; BB = lambda u=150: UP3 >= u; gone_ = lambda sc, ban: np.where(np.take_along_axis(ban, cj, 1) & ON, np.nan, sc)
def k6(ban, where="t", sell=False, parts=False, ban2=None):
    f = lambda sc, n, k, b: acc(gone_(sc, b), n, k) if sell else acc(sc, n, k, b); t = together([f(C1[0], 30, 90, ban) if where == "all" else acc(C1[0], 30, 90), acc(C2[0], 30, 90)]); r = wait(f(s, 10, 25, ban), BI, h_, .5); v = wait(f(sv, 10, 25, ban if ban2 is None else ban2), BI, hv_, .5)
    p = plate2(J0, together([t, together([r, v])]), [.05] * len(J0)); return (p, t, r, v) if parts else p
hv_ = heat(sv)
def stays(score, n, keep):
    p = order(score); o = []
    for f in OFF:
        own = {}
        for t in np.flatnonzero(ROW[f][:N] >= 0) if len(ROW[f]) >= N else sorted(when[f]):
            d = ROW[f][t]; x = [j for j in p[d] if j >= 0]; st = [j for j in x[:keep] if j in own][:n]; new = (st + [j for j in x if j not in own])[:n]
            for j in list(own):
                if j not in new or GONE[t, j]: a, i = own.pop(j); o.append((j, a, t, i, f))
            for j in new: own.setdefault(j, (t, d))
        o += [(j, a, N - 1, i, f) for j, (a, i) in own.items()]
    z = pd.DataFrame(o, columns=["j", "a", "e", "i", "f"]); z["rel"] = np.expm1((CL[z.e, z.j] - CL[z.a, z.j]) - (LS[z.e] - LS[z.a])) * 100; z["old"] = AGE[z.i, z.j] > 252; z["far"] = UP3[z.i, z.j] >= 150; z["late"] = DATES[z.a.values] >= "2019-01-01"; return z
if __name__ == "__main__":
    rows = []
    def note2(n, p): r = row(p); say(n[:44], r); rows.append((n, *r, low_(p), *drops(p))); return r
    print("same third account?", np.abs(np.log(together([acc(C1[0], 30, 90), acc(C2[0], 30, 90)])) - np.log(T_)).max().round(4), "same K6?", np.abs(np.log(k6(NO)) - np.log(build(()))).max().round(4)); b = note2("K6 as it is", k6(NO))
    print("\nONLY LOOKING: K6's own stocks, lead over SPY from buying to selling")
    for nm, sc, n, kp in (("recipe", s, 10, 25), ("votes", sv, 10, 25), ("climbing team", C1[0], 30, 90)):
        z = stays(sc, n, kp)
        for w in ("old", "far"):
            g = z.groupby(["late", w]).rel; print(f"{nm:14} {w:4}", " | ".join(f"{'2019-26' if l else '2012-18'} {'YES' if o else 'no '} n {len(x) / 7:4.0f} mean {x.mean():+5.1f} middle {x.median():+5.1f} lost 25+ {(x <= -25).mean():4.0%} won 25+ {(x >= 25).mean():4.0%}" for (l, o), x in g))
    print("\n8 VERSIONS"); V = {"A recipe, votes": (A_(), "t", False), "B recipe, votes": (BB(), "t", False), "A+B recipe, votes": (A_() | BB(), "t", False), "A all": (A_(), "all", False), "B all": (BB(), "all", False), "A+B all": (A_() | BB(), "all", False), "B recipe, votes, sold too": (BB(), "t", True), "B all, sold too": (BB(), "all", True)}; R_ = {}
    ok = lambda r: r[1] > b[1] and r[2] > b[2] and r[5] > b[5] and r[6] > b[6]
    for n, (x, w, e) in V.items(): R_[n] = note2(n, k6(x, w, e)); print("      kept" if ok(R_[n]) else "      no", "| score halves", round(R_[n][1] - b[1], 2), round(R_[n][5] - b[5], 2), "| worst 12 months", round(R_[n][2] - b[2], 1), round(R_[n][6] - b[6], 1))
    best = max(R_, key=lambda n: R_[n][9]); x, w, e = V[best]; print("\nBEST BY SCORE:", best, "\nNEIGHBORS"); two = "A+B" in best
    for d in ((189, 315, 378) if "A" in best.split()[0] else (252,)):
        for u in ((100, 125, 200) if "B" in best.split()[0] else (150,)): m_ = (A_(d) if "A" in best.split()[0] else np.zeros_like(NO, bool)) | (BB(u) if "B" in best.split()[0] else np.zeros_like(NO, bool)); note2(f"  {d} days, {u} points", k6(m_, w, e))
    rg = np.random.default_rng(5); L_ = []; ords = [(order(s), 25), (order(sv), 25), (order(C1[0]), 90)]
    for z in range(40):
        bn = []
        for o, kp in ords:
            y = np.zeros((len(D), M), bool); u = None
            for i in range(len(D)):
                if i % 84 == 0: u = rg.random(M)
                c_ = o[i][:kp]; c_ = c_[c_ >= 0]; k = int(x[i][c_].sum()); y[i, c_[np.argsort(u[c_])[:k]]] = True
            bn.append(y)
        f = lambda sc, n, k, q: acc(gone_(sc, q), n, k) if e else acc(sc, n, k, q); t = together([f(C1[0], 30, 90, bn[2]) if w == "all" else acc(C1[0], 30, 90), acc(C2[0], 30, 90)]); L_.append(row(plate2(J0, together([t, together([wait(f(s, 10, 25, bn[0]), BI, h_, .5), wait(f(sv, 10, 25, bn[1]), BI, hv_, .5)])]), [.05] * len(J0))))
    L_ = np.array(L_); r = R_[best]; print("LUCK, as many banned at random, 40 times: points", L_[:, 8].mean().round(1), "score", L_[:, 9].mean().round(2), "worst 12 months", L_[:, 10].mean().round(1), "| ours beats", f"{(L_[:, 8] < r[8]).mean():.0%} by points, {(L_[:, 9] < r[9]).mean():.0%} by score, {(L_[:, 10] < r[10]).mean():.0%} by worst 12 months")
    pd.DataFrame(rows).round(2).to_csv("no_old.csv", index=False)
