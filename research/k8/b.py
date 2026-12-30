exec(open("k8/base.py").read()); out = []; T = lambda n, p, e="": out.append(tell(n, p, e)); P0 = plan(dd)
climb = [set(x) for x in BEST["Climb"]]
def dc(d, t, f, b, k=2, z=.05): return {j: z for j in ok_list(d, k) if j in climb[d]} if False else dict([(j, z) for j in ok_list(d, k) if j in climb[d]][:int(.4 / z + 1e-9)])
PC0 = plan(dc); T("K7", K7P); T("DD", DDP); T("(found by looking) DD, Climb has to be one of them", pay(PC0))
for nm, PL, r in (("DD", P0, dd), ("DD+Climb", PC0, dc)):
    print("\n==", nm)
    for c in (.003, .006): T(f"{nm}: costs {c:.1%} on the extras", pay(PL, c))
    for l in (1, 3, 5, 10): T(f"{nm}: {l} days later", pay(plan(r, late=l)))
    for st, n in ((3, "every 9 days"), (14, "every 42 days"), (21, "every 63 days")): T(f"{nm}: looked at {n}", pay(plan(r, checks={f: [int(x) for x in D[(i * st) // 7::st]] for i, f in enumerate(OFF)})))
    for z in (.03, .07): T(f"{nm}: extra {z:.0%}", pay(plan(lambda d, t, f, b: r(d, t, f, b, 2, z))))
    for a, b_, n in ((20, 7, "a third shorter"), (40, 13, "a third longer")):
        L_ = {k: [[int(j) for j in LISTS[k][0][d][:m_] if j >= 0] for d in range(nD_)] for k, m_ in (("Climb", a), ("Research", a), ("Votes", b_))}; cc = [collections.Counter(j for k in L_ for j in L_[k][d]) for d in range(nD_)]; cl_ = [set(x) for x in L_["Climb"]]
        T(f"{nm}: lists {n}", pay(plan(lambda d, t, f, b: dict([(j, .05) for j in ok_list(d, 2, cc) if nm == "DD" or j in cl_[d]][:8]))))
    who = collections.Counter(); [who.update({j: float((R[t + 1:e + 1, j] - K7R[t + 1 - A0:e + 1 - A0]).sum())}) for p in PL.values() for t, e, b in p for j in b]; best = [j for j, _ in who.most_common(20)]
    for k in (1, 2, 5, 10, 20): ban = set(best[:k]); T(f"{nm}: no extras on its best {k}", pay(plan(lambda d, t, f, b: {j: .05 for j in [j for j in ok_list(d) if j not in ban and (nm == 'DD' or j in climb[d])][:8]})), " ".join(SM[best[:5]]) if k == 5 else "")
    worst = [j for j, _ in who.most_common()[-5:]]; T(f"{nm}: no extras on its worst 5", pay(plan(lambda d, t, f, b: {j: .05 for j in [j for j in ok_list(d) if j not in worst and (nm == 'DD' or j in climb[d])][:8]})), " ".join(SM[worst]))
    p = pay(PL); g = np.log(p) - np.log(K7P); dg = np.diff(g); yy = np.array([x[:4] for x in DATES[A0 + 1:N]]); print("without one year, points a year ahead of K7:", {y: round(100 * (np.exp(dg[yy != y].mean() * 252) - 1) * 1.28, 1) for y in sorted(set(yy))})
    print("one start day at a time:", [round(gap(pay({f: PL[f]}))[2], 1) for f in OFF], "| single start day's worst fall", round(min(ddown(pay({f: PL[f]})) for f in OFF), 1))
    rg = np.random.default_rng(4); n = len(dg); B = 63; res = {}
    lk, ls_, lp = np.diff(np.log(K7P)), np.diff(np.log(SP)), np.diff(np.log(p)); c1, c2, c3 = (np.r_[0, np.cumsum(np.r_[x, x[:B]])] for x in (lp, lk, ls_))
    for y in (1, 3, 5, 10):
        i = rg.integers(0, n, (5000, 4 * y)); s1, s2, s3 = ((c[i + B] - c[i]).sum(1) for c in (c1, c2, c3)); res[y] = (f"ahead of K7 {np.mean(s1 > s2):.0%}", f"ahead of SPY {np.mean(s1 > s3):.0%} (K7 {np.mean(s2 > s3):.0%})", f"unlucky tenth against K7 {100 * (np.exp(np.quantile(s1 - s2, .1) / y) - 1):+.1f} a year")
    for y, v in res.items(): print("  after", y, "years:", v)
pd.DataFrame(out).to_csv("k8/b.csv", index=False)
