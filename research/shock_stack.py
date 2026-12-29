"""STACK what held (Dec 29, 2026, 4:40pm). PLAN SAVED BEFORE THE RUN.      python shock_stack.py       results: shock_stack.csv
Engines: mix | K2 | mix with research 30 (a third each) x always in banks + industry: 0, 15, 25, 33% x hot brake (10 ahead, 126 days, every 21 days) moving another 0, 25, 50, 75% of the rest there = 48 versions, nothing else.
JUDGED: chosen on one half by points per point of worst 12 months (at least 6 points a year), looked at in the other. Everything also without June 2026 on. The dream: +10, above 3.5, worst 5 behind. LUCK: the best one with 200 other pairs of ten-stock teams at random from finance and industry as absorber."""
from shock import *
import swarm_bench as sb
BI = ABS["banks + industry"]; ENG["mix + research"] = even([T_, K_, Z["research 30"]]); no26 = int(np.searchsorted(DT, "2026-06-01")); rows = []
def stack(p, q, a, b): h = brakes(p)[0]["hot 10"]; return braked(p, q, a + (1 - a) * b * h)
for e, p in ENG.items():
    for a in (0, .15, .25, .33):
        for b in (0, .25, .5, .75): x = stack(p, BI, a, b); rows.append((e, a, b, *grade(x, 0, SPLIT_), *grade(x, SPLIT_, n), *grade(x), *grade(x, 0, no26)))
o = pd.DataFrame(rows, columns=["engine", "always", "brake"] + [h + x for h in ("old_", "new_", "all_", "may_") for x in ("points", "score", "worst", "fall")]); o.round(2).to_csv("shock_stack.csv", index=False); pd.set_option("display.width", 250); print(o[[c for c in o if not c.endswith("fall") or c == "all_fall"]].round(1).to_string(index=False))
for x, y in (("old_", "new_"), ("new_", "old_")): u = o[o[x + "points"] >= 6].copy(); u["k"] = u[x + "points"] / -u[x + "worst"]; r = u.sort_values("k", ascending=False).iloc[0]; print(f"chosen on {x}: {r.engine}, always {r.always:.0%}, brake {r.brake:.0%} | other half {r[y + 'points']:+.1f}, {r[y + 'score']:.1f}, {r[y + 'worst']:.0f}")
o["gap"] = (10 - o.all_points).clip(lower=0) + (-5 - o.all_worst).clip(lower=0); r = o.sort_values("gap").iloc[0]; F, I = sb.Pack("finance", full=True), sb.Pack("industry", full=True); a = []
for k in range(200):
    g = np.random.default_rng(k); t = []
    for P in (F, I):
        x = g.standard_normal((len(P.D), P.m)).astype(np.float32)
        for i in range(1, len(x)): x[i] = .99 * x[i - 1] + .141 * x[i]
        t.append(P.team(x))
    a.append(grade(stack(ENG[r.engine], even(t), r.always, r.brake)))
a = np.array(a); print(f"nearest: {r.engine}, always {r.always:.0%}, brake {r.brake:.0%}: {r.all_points:+.1f}, {r.all_score:.1f}, {r.all_worst:.0f} | random bank and industry teams instead: {np.median(a[:, 0]):+.1f}, {np.median(a[:, 1]):.1f}, {np.median(a[:, 2]):.0f}; ours beats {np.mean(a[:, 0] < r.all_points):.0%}, {np.mean(a[:, 1] < r.all_score):.0%}, {np.mean(a[:, 2] < r.all_worst):.0%}"); x = stack(ENG[r.engine], BI, r.always, r.brake); Y_ = np.array([d[:4] for d in DT]); print({y: round(float((x[j] / x[i] - SP[j] / SP[i]) * 100)) for y in sorted(set(Y_)) for i, j in [(max(np.flatnonzero(Y_ == y)[0] - 1, 0), np.flatnonzero(Y_ == y)[-1])]})
