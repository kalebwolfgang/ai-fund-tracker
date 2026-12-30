S2 = open("k8/f.py").read(); exec(S2[:S2.index('if __name__ == "__main__":')]); out = []
Q_ = {"both 7.5%": ("both", .075, False), "6 months 5%": ("last 6 months", .05, False), "both 5%": ("both", .05, False)}
for nm, a in Q_.items():
    print("\n==", nm); PL = ver(*a); p0 = pay(PL); b = tell(nm, p0); S_ = lambda n, p, e="": tell(f"   {n}", p, e)
    for c in (.003, .006): S_(f"costs {c:.1%} on the extras", pay(PL, c))
    for l in (3, 10): S_(f"{l} days later", pay(ver(*a, late=l)))
    for st, n in ((14, "every 42 days"), (21, "every 63 days")): S_(f"looked at {n}", pay(ver(*a, checks={f: [int(x) for x in D[(i * st) // 7::st]] for i, f in enumerate(OFF)})))
    who = collections.Counter(); [who.update({j: float((R[t + 1:e + 1, j] - K7R[t + 1 - A0:e + 1 - A0]).sum())}) for p in PL.values() for t, e, w in p for j in w]; best = [j for j, _ in who.most_common(20)]
    for k in (2, 5, 10): S_(f"no extras on its best {k}", pay(ver(*a, ban=set(best[:k]))), " ".join(SM[best[:k]]) if k == 5 else "")
    g = np.log(p0) - np.log(K7P); dg = np.diff(g); yy = np.array([x[:4] for x in DATES[A0 + 1:N]]); print("   by year against K7:", {str(y): round(100 * float(np.expm1(dg[yy == y].sum())), 1) for y in sorted(set(yy))}); print("   one start day at a time:", [round(gap(pay({f: PL[f]}))[2], 1) for f in OFF], "| months under its best lead over K7:", round(max(np.diff(np.flatnonzero(np.r_[True, g >= np.maximum.accumulate(g), True]))) / 21), "| extras on average", round(np.mean([len(w) for p in PL.values() for _, _, w in p]), 1), "money in them", f"{np.mean([sum(w.values()) for p in PL.values() for _, _, w in p]):.0%}")
    n = len(dg); lp, lk, ls_ = np.diff(np.log(p0)), np.diff(np.log(K7P)), np.diff(np.log(SP)); c1, c2, c3 = (np.r_[0, np.cumsum(np.r_[x, x[:63]])] for x in (lp, lk, ls_)); rg = np.random.default_rng(4)
    for y in (1, 3, 5): i = rg.integers(0, n, (5000, 4 * y)); s1, s2, s3 = ((c[i + 63] - c[i]).sum(1) for c in (c1, c2, c3)); print(f"   after {y} years ahead of K7 {np.mean(s1 > s2):.0%}, ahead of SPY {np.mean(s1 > s3):.0%} (K7 {np.mean(s2 > s3):.0%})")
    L_ = []; get = lambda d: half(a[0], d, g_(d))
    for _ in range(100): q = pay(plan(lambda d, t, f, b: (lambda js: {js[i]: a[1] for i in rg.permutation(len(js))[:len(get(d))][:int(.4 / a[1])]})(g_(d)))); L_.append((gap(q)[2], row(q)[9]))
    L_ = np.array(L_); print(f"   luck, as many of the same agreeing stocks: beats {np.mean(L_[:, 0] < b['g']):.0%} by points, {np.mean(L_[:, 1] < b['s']):.0%} by score", flush=True)
d = nD_ - 1; print("\nlast looked-at day", DATES[D[d]], "agree with Climb:", list(SM[g_(d)]), "| better half:", list(SM[half("both", d, g_(d))]), "| by 6 months:", list(SM[half("last 6 months", d, g_(d))]))
# what drives it: the lead of climbing stocks and of tech
OS = pd.read_csv("../data/long/osap_vw.csv.xz", usecols=["month", "Mom12m|10", "Mom12m|1"] if "Mom12m|1" in open("../data/long/osap_doc.csv").read() else ["month", "Mom12m|10"]).set_index("month"); pickle.dump((DATES[A0:N], np.log(pay(ver("last 6 months", .05, False))) - np.log(K7P), np.log(DDP) - np.log(K7P)), open("/tmp/k8_leads.pkl", "wb"))
