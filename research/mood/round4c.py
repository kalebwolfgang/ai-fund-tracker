"""Only the confidence half (125/100/100), which came out best after splitting round 4: the other bars. Looked at AFTER seeing it, so it has to be clearly better than luck."""
SR4 = open("mood/round4.py").read(); exec(SR4[:SR4.index('\nif __name__ == "__main__":')])
yr = lambda p, a=0, b=None: ((p[-1 if b is None else b - 1] / p[a]) ** (252 / ((NQ_ if b is None else b) - a)) - 1) * 100
def meas(hi, speed="21 days", lag=1, v=(1.25, 1.), cost=1.):
    w = share(np.where(hi, v[0], v[1]).astype(float), speed, v[1], lag); p = c1_(w * rK + np.where(w <= 1, (1 - w) * CASHR, (1 - w) * A15) - .0015 * cost * np.abs(np.diff(np.r_[w[0], w]))); f = money(rK, np.full(NQ_, w.mean())); return p, f, w.mean()
def show(n, hi, **k):
    p, f, m = meas(hi, **k); q = quick(p); print(f"{n:44} in {m:.2f} | bar 1 {'yes' if ok(q) else 'no '} gain {gain(q):+.2f} | points against always that share: all {yr(p) - yr(f):+.2f}, old {yr(p, 0, X7) - yr(f, 0, X7):+.2f}, new {yr(p, X7) - yr(f, X7):+.2f} | worst 12 months {q[2]:.1f} {q[5]:.1f} | lost {low_(p):.0f} against {low_(f):.0f}")
print("K7", np.round(B0, 2)); hv, h3, hm = FEAR["VIX"][0], FEAR["VIX / 3-month VIX"][0], FEAR["VIX and fear/greed"][0]
for n, h in (("VIX", hv), ("VIX / 3-month VIX", h3), ("VIX and fear/greed", hm)): show(n, h); show(n + ", every day", h, speed="daily"); show(n + ", a day later", h, lag=2); show(n + ", twice the cost", h, cost=2)
for z in (.7, .75, .85, .9): show(f"VIX over {z:.0%}", VP > z)
for z in (.7, .75, .85, .9): show(f"VIX / 3-month over {z:.0%}", BP > z)
for n, h in (("VIX", hv), ("VIX / 3-month VIX", h3)):
    for lab, a, b in (("Feb to Jun 2020", "2020-02-15", "2020-07-01"), ("all 2020", "2020-01-01", "2021-01-01"), ("2026", "2026-01-01", "2027-01-01"), ("2025", "2025-01-01", "2026-01-01")): g = h.copy(); g[np.array([a <= d < b for d in DATES])] = False; show(f"{n}, not in {lab}", g)
rng = np.random.default_rng(9); L_, P_ = [], []; fam = [(x[0]) for x in FEAR.values()]; real = [meas(h)[:2] for h in fam]; rs = [yr(p) - yr(f) for p, f in real]; rm = [min(yr(p, 0, X7) - yr(f, 0, X7), yr(p, X7) - yr(f, X7)) for p, f in real]
for u in range(1000):
    m = int(rng.integers(252, NQ_ - 252)); z = [meas(np.r_[np.zeros(A0, bool), np.roll(h[A0:], m)])[:2] for h in fam]; L_.append([yr(p) - yr(f) for p, f in z]); P_.append([min(yr(p, 0, X7) - yr(f, 0, X7), yr(p, X7) - yr(f, X7)) for p, f in z])
L_, P_ = np.array(L_), np.array(P_); print("\nLUCK, points against always the same share:", {k: (round(r, 2), f"beats {np.mean(L_[:, i] < r):.0%}") for i, (k, r) in enumerate(zip(FEAR, rs))}, "| best of the four:", round(max(rs), 2), f"beats {np.mean(L_.max(1) < max(rs)):.0%}", "| worse half:", round(max(rm), 2), f"beats {np.mean(P_.max(1) < max(rm)):.0%}")
