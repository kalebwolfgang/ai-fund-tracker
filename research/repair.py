"""ROUND 4 OF THE AUTOPSY: repairs for the two patterns that came back in both halves (Dec 29, 2026, 4:10pm). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python autopsy.py   first;   python repair.py       results: repair.csv
PATTERNS (autopsy2.py). 1 Our wildest third of stocks costs 2 to 4% a month in falls, and over all months hardly pays more than the calm third. 2 The recipe is flat or worse in the next 3 months when its own ten stocks are far ahead of SPY over 6 months. (NOT a pattern: many of one industry, moving alike.) Three stocks make half of a fall of the recipe.
REPAIRS, 10 and no more:
  1 STAKES by calm: money split by 1 / daily swings of the last 63 days, instead of equal              2 the same, softer: by 1 / root of the swings
  3 HOT STOCKS brake: when the recipe's ten stocks are on average more than 25 points ahead of SPY over 126 days, half of the recipe's money waits in the bank and industry rules (every 21 days, the day after, 0.15%)      4 all of it waits      5 half waits in the third account
  6 = 1 + 3      7 = 1 + 4      8 no stock above 25 points on its own? no: 15 stocks instead of 10 (kept to 38)      9 = 8 + 1 + 3      10 stakes by calm in the third account too, with 6 in the recipe
ON the recipe by script (the honest one: that is how it would run), then checked on the recipe read by hand; alone and as half of the mix with the third account. Then the full plate: 15% always in banks and industry (as before, without the old brake).
KEPT = higher score AND shallower worst 12 months AND shallower deepest fall in 2012-18 and in 2019-26, for both recipes (alone).
OTHER ACCOUNTS that had no say in finding the brake: the 300 random tech mixes: stakes by calm and the hot stocks brake on each. Holds if better score in two thirds of them in both halves, also without June 2026 on.
LUCK of the brake: moved to 300 other dates."""
import pickle, subprocess, ctypes, sys
sys.argv = [sys.argv[0], "none"]; K9 = open("kitchen.py").read(); exec(K9[:K9.index('if STEP_ == "valves":')]); Q9 = pickle.load(open("/tmp/autopsy_scores.pkl", "rb")); subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", "/tmp/stakes.so", "stakes.c"], check=True); LW = ctypes.CDLL("/tmp/stakes.so"); Z9 = np.load("/tmp/sleeves.npz"); BI = together([Z9["area finance"], Z9["area industry"]]); CL = np.cumsum(np.log1p(np.nan_to_num(R)), 0, dtype=np.float64); LS = np.cumsum(np.log1p(SPY)); r_ = lambda p: np.r_[0, p[1:] / p[:-1] - 1]
SD = np.stack([np.clip(R[max(q - 62, 0):q + 1].std(0), .004, 1) for q in D]).astype(np.float32); ONE = np.ones_like(SD); CALM = np.ascontiguousarray(1 / SD); SOFT = np.ascontiguousarray(1 / np.sqrt(SD)); UP = np.stack([(CL[q] - CL[max(q - 126, 0)] - LS[q] + LS[max(q - 126, 0)]) * 100 for q in D])


def stakes(score, n=10, keep=25, size=ONE, cost=None):
    s = np.where(np.isfinite(score), score, -np.inf); o = np.argsort(-s, 1, kind="stable"); pick = np.ascontiguousarray(np.where(np.take_along_axis(s, o, 1) > -np.inf, np.take_along_axis(COL, o, 1), -1).astype(np.int32)); tot = 0
    for f in OFF: out = np.zeros(N - A0); LW.account_w(ptr(R), ptr(GONE), ptr(SPY), M, A0, N - 1, ptr(ROW[f]), ptr(pick), ptr(size), W, n, keep, ctypes.c_double(cost or meta["COST"]), ptr(out)); tot = tot + out
    return tot / 7


def heat(score, n=10):
    """How far the n best of the list are ahead of SPY over 126 days, on average, for every day (known at its close)."""
    s = np.where(np.isfinite(score), score, -np.inf); o = np.argsort(-s, 1, kind="stable")[:, :n]; ok = np.take_along_axis(s, o, 1) > -np.inf; v = np.where(ok, np.take_along_axis(UP, np.maximum(np.take_along_axis(COL, o, 1), 0), 1), np.nan); return np.nan_to_num(np.nanmean(v, 1))


def wait(p, q, h, share, lim=25, shift=0):
    """share of p's money waits in q while h is above lim; h on the deciding days."""
    w = np.zeros(N - A0); w[D - A0] = (h > lim) * share; w = pd.Series(np.where(np.isin(np.arange(N - A0), D - A0), w, np.nan)).ffill().fillna(0).values; w = np.roll(w, shift) if shift else w; a, b, tot = r_(p), r_(q), 0
    for s in (0, 7, 14): t = np.arange(N - A0); last = ((t - 1 - s) // 21) * 21 + s; g = np.where(last >= 0, w[np.maximum(last, 0)], 0); mv = np.abs(np.diff(np.r_[g[0], g])); tot = tot + np.cumprod(1 + (1 - g) * a + g * b - .003 * mv)
    return tot / 3


fall = lambda p, a, b: (lambda l: (l - np.maximum.accumulate(l)).min() * 100)((np.log(p) - np.log(SP))[a:b]); w12_ = lambda p, a, b: (lambda l: (l[252:] - l[:-252]).min() * 100)((np.log(p) - np.log(SP))[a:b]); X_ = day("2019-01-01") - A0; J_ = day("2026-06-01") - A0
def row(p): g = g6(p); m = grade(p, "2012-01-03", "2026-06-01"); return [g[0], g[1], w12_(p, 0, X_), fall(p, 0, X_), g[2], g[3], w12_(p, X_, len(p)), fall(p, X_, len(p)), g[4], g[5], w12(p), fall(p, 0, len(p)), m[0], m[1], fall(p, 0, J_)]
say = lambda n, r: print(f"{n:44} old {r[0]:+5.1f} {r[1]:.1f} {r[2]:4.0f} {r[3]:4.0f} | new {r[4]:+5.1f} {r[5]:.1f} {r[6]:4.0f} {r[7]:4.0f} | ALL {r[8]:+5.1f} {r[9]:.1f} {r[10]:4.0f} {r[11]:4.0f} | to May 2026 {r[12]:+5.1f} {r[13]:.1f} {r[14]:4.0f}", flush=True)
tt = lambda size=ONE: together([stakes(*q, size) for q in Q9["third account"]]); T_ = tt(); TC = tt(CALM); rows = []; print("points, score, worst 12 months, deepest fall")
for nm in ("recipe by script", "recipe"):
    s = Q9[nm][0][0]; p0, h, h15 = stakes(s), heat(s), heat(s, 15); c1 = stakes(s, 10, 25, CALM); w15 = stakes(s, 15, 38); c15 = stakes(s, 15, 38, CALM); o = {"0 as it is": p0, "1 stakes by calm": c1, "2 stakes by calm, softer": stakes(s, 10, 25, SOFT), "3 hot stocks: half waits": wait(p0, BI, h, .5), "4 hot stocks: all waits": wait(p0, BI, h, 1), "5 hot stocks: half to the third account": wait(p0, T_, h, .5), "6 = 1 + 3": wait(c1, BI, h, .5), "7 = 1 + 4": wait(c1, BI, h, 1), "8 fifteen stocks": w15, "9 = 8 + 1 + 3": wait(c15, BI, h15, .5)}; print(f"\n{nm}: ten stocks hot {np.mean(h > 25):.0%} of the time (2012-18 {np.mean(h[D < X_ + A0] > 25):.0%})"); base = row(p0)
    for k, p in o.items(): r = row(p); kept = all(r[i] > base[i] for i in (1, 2, 3, 5, 6, 7)); say(k + (" KEPT" if kept else ""), r); rows.append((nm, "alone", k, *r, kept))
    print("  half and half with the third account:"); o["10 calm in both + 3"] = o["6 = 1 + 3"]
    for k, p in o.items(): x = together([TC if k[:2] == "10" else T_, p]); r = row(x); say(k, r); rows.append((nm, "mix", k, *r, None))
    print("  the same + 15% always in banks and industry:")
    for k in ("0 as it is", "1 stakes by calm", "3 hot stocks: half waits", "4 hot stocks: all waits", "6 = 1 + 3", "7 = 1 + 4", "9 = 8 + 1 + 3", "10 calm in both + 3"): x = together([together([TC if k[:2] == "10" else T_, o[k]]), BI], share=lambda t: np.array([.85, .15])); r = row(x); say(k, r); rows.append((nm, "plate", k, *r, None))
    a = np.array([row(wait(p0, BI, h, .5, shift=int(q))) for q in np.random.default_rng(2).integers(126, N - A0 - 126, 300)]); r = row(o["3 hot stocks: half waits"]); print("  brake moved to other dates: middle", np.median(a[:, [8, 9, 10, 11]], 0).round(1), "| the real one beats", [f"{np.mean(a[:, i] < r[i]):.0%}" for i in (8, 9, 10, 11)])
pd.DataFrame(rows, columns=["recipe", "plate", "repair"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall", "kept"]).round(2).to_csv("repair.csv", index=False)
RD = ready("tech"); o = pd.read_csv("kitchen_tech.csv"); o = o[o.parts >= 2].sample(300, random_state=7); a = []
for m in o.mix:
    s = dish("tech", m.split(" + "), RD); p = stakes(s); q = [p, stakes(s, 10, 25, CALM), wait(p, BI, heat(s), .5)]; a.append([v for z in q for v in (g6(z)[1], g6(z)[3], grade(z, "2019-01-01", "2026-06-01")[1], w12(z), fall(z, 0, len(z)), g6(z)[4])])
a = np.array(a).reshape(300, 3, 6); print("\n300 other tech mixes, share that got better: score 2012-18, score 2019-26, score 2019 to May 2026, worst 12 months, deepest fall, points"); [print(f"  {k:22}", " ".join(f"{np.mean(a[:, i, j] > a[:, 0, j]):.0%}" for j in range(6)), "| middle", np.median(a[:, i], 0).round(1), "for", np.median(a[:, 0], 0).round(1)) for i, k in ((1, "stakes by calm"), (2, "hot stocks: half waits"))]
