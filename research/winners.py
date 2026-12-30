"""ROUND 7: does K6 sell its big winners too early? (Kaleb, Dec 29, 2026.) Plan: trend_rider/PLAN.md, saved to GitHub before the run.      python winners.py      after k6_today.py; results: winners.csv"""
SRCN = open("no_old.py").read(); exec(SRCN[:SRCN.index('if __name__ == "__main__":')])
sp_.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", "/tmp/winners.so", "winners.c"], check=True); LH = ct_.CDLL("/tmp/winners.so"); ABO = np.ascontiguousarray(ab[D].astype(np.uint8)); FAR = BB(); INFO = np.zeros(5)
def acch(score, ban, extra=0, keep2=40, win=1.5, run=0, cap=1., luck=0, above=None, keep=25):
    p, b, tot = order(score), B_(ban), 0; INFO[:] = 0
    for f in OFF: out = np.zeros(N - A0); LH.account_h(ptr(R), ptr(GONE), ptr(SPY), M, A0, N - 1, ptr(ROW[f]), ptr(p), ptr(b), ptr(ABO if above is None else above), W, 10, keep, keep2, extra, ct_.c_double(win), run, ct_.c_double(cap), luck * 10 + f if luck else 0, ct_.c_double(meta["COST"]), ptr(out), ptr(INFO)); tot = tot + out
    return tot / 7
TC = {}
def k6h(rule, **k):
    ban = FAR if rule else NO
    if rule not in TC: TC[rule] = together([acc(C1[0], 30, 90, ban), acc(C2[0], 30, 90)])
    a = acch(s, ban, **k); inf = INFO.copy(); r, v = wait(a, BI, h_, .5), wait(acch(sv, ban, **k), BI, hv_, .5); return plate2(J0, together([TC[rule], together([r, v])]), [.05] * len(J0)), inf
VERS = {"1 best 40": dict(extra=1, keep2=40), "2 best 60": dict(extra=1, keep2=60), "3 above 200-day line": dict(extra=2), "4 no trimming": dict(run=1), "5 no trimming, 25% at most": dict(run=1, cap=.25), "6 = 3 + 5": dict(extra=2, run=1, cap=.25), "7 big winners while above the line": dict(extra=3), "8 = 7 + 5": dict(extra=3, run=1, cap=.25)}
if __name__ == "__main__":
    rows = []
    def note3(n, p):
        r = row(p); say(n[:44], r); rows.append((n, *r, low_(p), *drops(p))); return r
    e = lambda j, a, b: np.expm1((CL[b, j] - CL[a, j]) - (LS[b] - LS[a])) * 100
    print("same as before?", np.abs(np.log(acch(s, NO)) - np.log(acc(s, 10, 25))).max().round(5), np.abs(np.log(k6h(False)[0]) - np.log(k6(NO))).max().round(5), np.abs(np.log(k6h(True)[0]) - np.log(k6(FAR, "all"))).max().round(5))
    print("\nLOOK 1: after the sale, lead over SPY; in its place = what was bought that day")
    AL = {}
    for nm, sc, n, kp in (("recipe", s, 10, 25), ("votes", sv, 10, 25), ("climbing team", C1[0], 30, 90), ("research team", C2[0], 30, 90)):
        z = stays(sc, n, kp); AL[nm] = z; q = z[z.e < N - 1].copy(); by = {k: g.j.values for k, g in z.groupby(["f", "a"])}; big = q.rel >= 25
        for w in (63, 126, 252): q[f"s{w}"] = [e(j, x, x + w) if x + w < N else np.nan for j, x in zip(q.j, q.e)]; q[f"p{w}"] = [np.mean([e(b, x, x + w) for b in by[(f, x)]]) if (f, x) in by and x + w < N else np.nan for f, x in zip(q.f, q.e)]
        for l in (False, True):
            for b in (True, False):
                g = q[(q.late == l) & (big == b)]; print(f"{nm:14} {'2019-26' if l else '2012-18'} {'big winners' if b else 'the rest   '} sold {len(g) / 7:4.0f} | " + " | ".join(f"{w} days: sold one {g[f's{w}'].mean():+5.1f} (middle {g[f's{w}'].median():+5.1f}) in its place {g[f'p{w}'].mean():+5.1f}" for w in (63, 126, 252)))
        g = q[big]; o = []
        for j, a, x in zip(g.j, g.a, g.e):
            lo, hi = max(a - 126, 0), min(x + 252, N - 1); l = (CL[lo:hi + 1, j] - LS[lo:hi + 1]); k = np.arange(len(l)); mn = np.minimum.accumulate(l); t1 = int(np.argmax(l - mn)); t0 = int(np.argmin(l[:t1 + 1])); f = lambda u: float(np.interp(min(max(u - lo, t0), t1), k, l)); T_o = l[t1] - l[t0]
            if T_o > 0: o.append(((f(a) - l[t0]) / T_o, (f(x) - f(a)) / T_o, (l[t1] - f(x)) / T_o, np.expm1(T_o) * 100))
        o = np.array(o); print(f"   LOOK 2 {nm}: of the whole climb came before {o[:, 0].mean():.0%}, while held {o[:, 1].mean():.0%}, after the sale {o[:, 2].mean():.0%} | middle climb {np.median(o[:, 3]):+.0f}%")
        inlist = [j in COL[at_day[x]][np.isfinite(sc[at_day[x]])] if x in at_day else False for j, x in zip(q.j, q.e)]; q["inl"] = inlist; bk = [((z.f == f) & (z.j == j) & (z.a > x) & (z.a <= x + 252)).any() for f, j, x in zip(g.f, g.j, g.e)]; print(f"   LOOK 3 big winners: still on the list when sold {q[big].inl.mean():.0%}, above the 200-day line when sold {np.mean([ab[x, j] for j, x in zip(g.j, g.e)]):.0%}, bought back within a year {np.mean(bk):.0%}, days held {g.eval('e-a').median():.0f}")
        if n == 10: t = q[big & (q.s252 > 60)].groupby("j").agg(n=("s252", "size"), after=("s252", "mean")).sort_values("after", ascending=False).head(8); print("   sold too early most:", [(str(SY[j]), round(a)) for j, a in t.after.items()])
    print("LOOK 4 the ten without trimming:", {nm: (round(row(acch(sc, NO))[8], 1), round(row(acch(sc, NO, run=1))[8], 1)) for nm, sc in (("recipe", s), ("votes", sv))}, "points a year, trimmed and not")
    for rule in (False, True):
        print("\n" + ("WITH the rule of round 6" if rule else "K6 AS IT IS")); b = note3("base" + " +rule" * rule, k6h(rule)[0]); R_ = {}
        ok = lambda r: r[9] > b[9] and r[10] > b[10] and r[1] - b[1] > -.15 and r[5] - b[5] > -.15 and r[2] - b[2] > -1 and r[6] - b[6] > -1
        for n, k in VERS.items(): p, f = k6h(rule, **k); R_[n] = note3(n + " +rule" * rule, p); print(f"      {'PASSES, luck next' if ok(R_[n]) else 'no'} | kept longer a check {f[1] / f[0]:.1f} | biggest stake, usual {f[2] / f[0]:.0%}, ever {f[4]:.0%} | traded {f[3] / f[0]:.0%} a month")
        can = [n for n in R_ if ok(R_[n])]; best = max(can or R_, key=lambda n: R_[n][9]); k = VERS[best]; r = R_[best]; L_ = np.array([row(k6h(rule, luck=z, **k)[0]) for z in range(1, 41)]); print("LUCK for", best, ": points", L_[:, 8].mean().round(1), "score", L_[:, 9].mean().round(2), "worst", L_[:, 10].mean().round(1), "| ours beats", f"{(L_[:, 8] < r[8]).mean():.0%}, {(L_[:, 9] < r[9]).mean():.0%}, {(L_[:, 10] < r[10]).mean():.0%} (points, score, worst 12 months)")
        for u in ([dict(k, keep2=k["keep2"] + x) for x in (-8, 8, 15)] if k.get("extra") == 1 else [dict(k, cap=c_) for c_ in (.15, .2, .35)] if k.get("cap", 1) < 1 and not k.get("extra") else [dict(k, win=w_) for w_ in (1.25, 2., 3.)] if k.get("extra") == 3 else [dict(k, cap=.4)]): note3("  neighbor " + str(u)[:34], k6h(rule, **u)[0])
    pd.DataFrame(rows).round(2).to_csv("winners.csv", index=False)
