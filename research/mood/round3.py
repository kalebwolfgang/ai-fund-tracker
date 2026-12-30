"""Round 3 of PLAN.md: combinations, forecast jumps by mood, and two controls that show the test can tell good from bad."""
SR2 = open("mood/round2.py").read(); exec(SR2[:SR2.index('\nif __name__ == "__main__":')])
sg = {k: np.nan_to_num(v).astype(bool) for k, v in signals().items()}; F1, F2, V1, V3, V4 = (sg[k] for k in ("F1 extreme fear", "F2 extreme greed", "V1 high", "V3 scared now", "V4 sleepy")); out = []
def add(n, p): q = quick(p); r = row(p); out.append((n, *[round(z, 2) for z in q], round(r[8], 1), round(r[9], 2), round(r[10], 1), round(low_(p), 1), ok(q), round(gain(q), 2)))
def waits(on, tech=None): return curve(TCK, c1_(move(r_1(TECHB if tech is None else tech), rBI, .5 * held(on, "21 days"), .003)))
for n, on in (("greed or fear", F2 | F1), ("greed or scared now", F2 | V3), ("fear or scared now", F1 | V3), ("fear and scared now", F1 & V3), ("greed and sleepy VIX", F2 & V4), ("greed, fear or scared now", F1 | F2 | V3)): add("tech half waits: " + n, waits(on))
rt = np.where(TT, pd.DataFrame(np.where(TT, at(LV), np.nan)).rank(axis=1, pct=True).values, np.nan); wt = np.zeros((len(D), M), bool); i_, k_ = np.nonzero(TT & (np.nan_to_num(rt, nan=.5) < .2)); wt[i_, cj[i_, k_]] = True; wt &= (VP[D] > .8)[:, None]; T2 = together([wait(acch(z, FAR | wt, **K_), BI, h, .5) for z, h in ((s, h_), (sv, hv_))])
for n, on in (("greed", F2), ("fear", F1), ("scared now", V3)): add(f"tech half waits: {n} + most fearful fifth not bought while VIX is high", waits(on, T2))
def jumps(keep): L = [z for z in J0 if keep(z[0])]; return plate2(L, together([TCK, TECHB]), [.05] * len(L)), len(L)
for n, on in (("fear", F1), ("greed", F2), ("high VIX", V1), ("sleepy VIX", V4)):
    for yes in (True, False): p, k = jumps(lambda q, on=on, yes=yes: bool(on[q]) == yes); add(f"jumps only {'in' if yes else 'outside'} {n} ({k} of {len(J0)})", p)
o = pd.DataFrame(out, columns=["version", "old points", "old score", "old worst", "new points", "new score", "new worst", "points", "score", "worst", "money lost at worst", "passes 1", "gain"]); o.to_csv("mood/round3.csv", index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80)
print("versions", len(o), "pass", int(o["passes 1"].sum()), "| K7", np.round(B0, 2)); print(o.sort_values("gain", ascending=False).to_string())
# controls
rb = r_1(TECHB) - rBI; fut = np.r_[pd.Series(rb).rolling(21).sum().values[23:], np.zeros(23)]; know = np.r_[np.zeros(A0), fut < -.03]; q = quick(waits(know)); print("\nCONTROL 1, a signal that knows the future:", np.round(q, 2), "passes", ok(q), "gain", round(gain(q), 2))
rng = np.random.default_rng(3)
for part in (.7, .6): z = np.where(rng.random(NQ_) < part, fut < -.03, rng.random(NQ_) < np.mean(fut < -.03)); q = quick(waits(np.r_[np.zeros(A0), z])); print(f"  the same, right only {part:.0%} of the time, guessing otherwise:", np.round(q, 2), "passes", ok(q), "gain", round(gain(q), 2))
q = quick(curve(TCK, together([RECN, VOTN]))); print("CONTROL 2, K7 without its own hot-stocks brake:", np.round(q, 2), "= the brake K7 has gains", round(-gain([2 * b - a for a, b in zip(q, B0)]) if False else min(B0[1] - q[1], B0[4] - q[4]), 2), "in score")
# the one thing Look 1 showed: money after a high VIX
print("\nafter a high VIX (top fifth of 3 years) against all other days, next 63 days, % a year")
for nm, p in (("K7", K7C), ("SPY", SP)):
    for lab, a, b in (("2012-18", 0, X7), ("2019-26", X7, NQ_ - 65)): t = np.arange(a, b); g = V1[A0:][t]; f = (np.log(p[t + 64]) - np.log(p[t + 1])) * 400; print(f"  {nm:4}{lab}: high {f[g].mean():+5.0f}  others {f[~g].mean():+5.0f}  | lost money after 63 days: high {np.mean(f[g] < 0):.0%} others {np.mean(f[~g] < 0):.0%}")
e = np.flatnonzero(np.diff(np.r_[0, V1[A0:].astype(int)]) == 1); print("  separate scares, 63 days apart:", len([i for k, i in enumerate(e) if k == 0 or i - e[k - 1] > 63]))
v = vix_long[vix_long.index < "2012"]; 
