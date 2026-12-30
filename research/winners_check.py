"""After round 7, looked at AFTER the results: does "no trimming, 25% at most" hang on a few giants? And how big can one stock get?      python winners_check.py"""
SRCW = open("winners.py").read(); exec(SRCW[:SRCW.index('\nif __name__')]); K_ = VERS["5 no trimming, 25% at most"]
H_ = []
def held(score, ban, run):          # rebuild of the stakes, start day 0, to see which stocks made the money
    p, w, rows = order(score), {}, np.zeros((N, M), np.float32)
    for t in range(A0, N - 1):
        for j in w: w[j] *= 1 + float(R[t + 1, j])
        for j in [j for j in w if GONE[t + 1, j]]: w.pop(j)
        d = ROW[0][t]
        if d >= 0:
            x = [j for j in p[d] if j >= 0]; st = [j for j in x[:25] if j in w]; nw = [j for j in x if j not in w and not ban[d, j]][:10 - len(st)]; tot = sum(w.values()) or 1.
            if not run: w = {j: tot / 10 for j in st + nw}
            else: z = {j: min(w[j], .25 * tot) for j in st}; c_ = tot - sum(z.values()); z.update({j: c_ / len(nw) for j in nw}); w = z if nw else {j: v * tot / sum(z.values()) for j, v in z.items()}
        T_t = sum(w.values()) or 1.
        for j, v in w.items(): rows[t, j] = v / T_t
    return rows
HR, HV = held(s, FAR, 1), held(sv, FAR, 1); con = ((HR[:-1] + HV[:-1]) * (R[1:] - SPY[1:, None])).sum(0); best = np.argsort(-con)[:10]; print("biggest helpers:", [str(SY[j]) for j in best])
both = (HR + HV) / 4; mx = both[A0:].max(1); print("one stock's share of ALL money (before the jumps): usual biggest", f"{np.median(mx):.0%}", "ever", f"{mx.max():.0%}", str(SY[both[A0 + int(mx.argmax())].argmax()]), DATES[A0 + int(mx.argmax())])
s0_, sv0_ = s.copy(), sv.copy(); TC.clear()
for k in (0, 3, 5, 10):
    bad = np.isin(COL, best[:k]); s, sv = np.where(bad, np.nan, s0_), np.where(bad, np.nan, sv0_)
    for rule in (False, True):
        a, b = row(k6h(rule)[0]), row(k6h(rule, **K_)[0]); print(f"without the {k} best {'+rule' if rule else '     '} trimmed {a[8]:+.1f} {a[9]:.1f} {a[10]:.0f} | not trimmed {b[8]:+.1f} {b[9]:.1f} {b[10]:.0f} | halves {a[1]:.1f}/{a[5]:.1f} to {b[1]:.1f}/{b[5]:.1f}")
s, sv = s0_, sv0_
for rule in (False, True):
    for nm, k in (("trimmed", {}), ("not trimmed", K_)): p = k6h(rule, **k)[0]; y = np.array([DATES[A0 + i][:4] for i in range(len(p))]); print(f"{'+rule' if rule else '     '} {nm:12} deepest loss of money {low_(p):.0f}% (SPY {low_(SP):.0f}%) | years ahead", sum((p[y == v][-1] / p[max(np.where(y == v)[0][0] - 1, 0)]) > (SP[y == v][-1] / SP[max(np.where(y == v)[0][0] - 1, 0)]) for v in sorted(set(y))), "of", len(set(y)))
a, b = np.diff(np.log(k6h(False)[0] / SP)[::63]), np.diff(np.log(k6h(True, **K_)[0] / SP)[::63]); rg = np.random.default_rng(3); ix = rg.integers(0, len(a), (4000, len(a))); sc_ = lambda x: x.mean() / x.std(); print("K6 now against both changes: points better in", f"{((b - a)[ix].mean(1) > 0).mean():.0%}", "score better in", f"{np.mean([sc_(b[i]) > sc_(a[i]) for i in ix]):.0%}")
