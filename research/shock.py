"""THE SHOCK ABSORBER (Dec 29, 2026, 4pm). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python when_behind.py   first;   python shock.py       results: shock.csv
WHY. when_behind.py: the seven big falls of our tech mix against SPY each came after a hot half year (+7 to +34 ahead, usually about +5), and in them calm companies, banks, utilities, food and health led. A high always comes after a rise, so part of that is no news. Does it help to know it BEFORE?
FIRST A PLAIN FACT: the next 6 months of the mix against SPY after a cool, usual, warm and hot half year; after small and big swings; both halves.
ENGINES (2)     mix = half third account's rules, half Kaleb's recipe | K2 = a third each of these and the seven small tech teams
ABSORBERS (7)   SPY | calm = the 30 calmest of the 1,000 biggest | banks = the finance rule | industry = the industry rule | banks + industry | calm + banks | boring ETFs = XLP, XLU, XLV a third each
BRAKES (18), looked at every 21 days (three starts: 0, 7, 14 days), acting the day after, 0.15% on every dollar sold and bought:
  always on (1) | HOT: engine more than 6, 10, 15 points ahead of SPY over 126 days | WILD: its swings against SPY over 63 days above 10, 13, 16% a year | STRETCHED: tech ETF against SPY more than 3, 6, 9% above its own 200-day average | CRACK: engine against SPY below its own 42, 63, 126-day average | HOT AND CRACKING: more than 10 ahead at some look of the last 126 days and now below the 42 or 63-day average
  | WEAK MARKET: SPY below its 200-day average | HOT AND WILD: 10 points and 13% | SLIDING: the hotter the more, 0 at 0 ahead, full at 20 ahead
HOW MUCH (3)    25, 50, 75% of the money goes to the absorber while the brake is on. 2 x 7 x 18 x 3 = 756 versions.
MEASURED        points a year, score, worst 12 months, and the deepest fall from a high against SPY (worst 12 months can hide a fast one).
JUDGED          (1) chosen on 2012-18 (most points per point of worst 12 months, among those with at least 6 points a year), looked at in 2019-26, and the other way round. (2) What does each brake and absorber do on average in both halves? (3) TIMING LUCK for the best: the same brake moved to other dates (500 shifts): is the timing worth anything, or just having some absorber? 
THE DREAM: +10, above 3.5, worst 5 behind."""
import itertools, os, sys
import numpy as np, pandas as pd
Z = np.load("/tmp/sleeves.npz"); E = np.load("/tmp/etf_curves.npz"); SP = Z["SPY"]; n = len(SP); meta = pd.read_pickle("/tmp/allin/meta.pkl"); DT = np.array(meta["DATES"])[-n:]; assert DT[0] == "2012-01-03"; ret = lambda p: np.r_[0, p[1:] / p[:-1] - 1]; curve = lambda r: np.cumprod(1 + r); rs = ret(SP); SPLIT_ = int(np.searchsorted(DT, "2019-01-01"))


def even(ps):
    r = np.array([ret(p) for p in ps]); v = [1.]
    for a in range(1, n, 63): v += list(v[-1] * np.cumprod(1 + r[:, a:a + 63], 1).mean(0))
    return np.array(v)


T_, K_ = Z["third account"], Z["recipe"]; STN = even([Z["tech: " + k] for k in "trend climb speeding profit research news talk".split()]); ENG = {"mix": even([T_, K_]), "K2": even([T_, K_, STN])}
ABS = {"SPY": SP, "calm": Z["big: calm"], "banks": Z["area finance"], "industry": Z["area industry"], "banks + industry": even([Z["area finance"], Z["area industry"]]), "calm + banks": even([Z["big: calm"], Z["area finance"]]), "boring ETFs": even([E["XLP"], E["XLU"], E["XLV"]])}
roll = lambda x, k: pd.Series(x).rolling(k).mean().values; back = lambda x, k: np.r_[np.full(k, np.nan), x[:-k]]


def grade(p, a=0, b=n):
    i, j = max(a - 1, 0), b - 1; q = 252 / (j - i); d = np.diff(np.log(p[i:j + 1])) - np.diff(np.log(SP[i:j + 1])); k = len(d) // 63; z = d[:k * 63].reshape(k, 63).sum(1); l = np.r_[0, np.cumsum(d)]; return ((p[j] / p[i]) ** q - (SP[j] / SP[i]) ** q) * 100, z.mean() * 4 / (z.std() * 2) * (len(d) / 252) ** .5, (l[252:] - l[:-252]).min() * 100, (l - np.maximum.accumulate(l)).min() * 100


def brakes(p):
    """Every brake as a number 0 to 1 for each day, known at that day's close."""
    l = (np.log(p) - np.log(SP)) * 100; hot = l - back(l, 126); wild = pd.Series(np.r_[0, np.diff(l)]).rolling(63).std().values * 252 ** .5; tx = (np.log(E["XLK"]) - np.log(SP)) * 100; st = tx - roll(tx, 200); was = pd.Series(hot).rolling(126, min_periods=1).max().values; o = {"always on": np.ones(n)}
    for k in (6, 10, 15): o[f"hot {k}"] = hot > k
    for k in (10, 13, 16): o[f"wild {k}"] = wild > k
    for k in (3, 6, 9): o[f"stretched {k}"] = st > k
    for k in (42, 63, 126): o[f"crack {k}"] = l < roll(l, k)
    for k in (42, 63): o[f"hot and cracking {k}"] = (was > 10) & (l < roll(l, k))
    o["weak market"] = SP < roll(SP, 200); o["hot and wild"] = (hot > 10) & (wild > 13); o["sliding"] = np.clip(np.nan_to_num(hot) / 20, 0, 1); return {k: np.nan_to_num(np.asarray(v, float)) for k, v in o.items()}, hot, wild


def braked(p, q, w, cost=.0015):
    """Money with w[t] (known at the close of t) in the absorber q; looked at every 21 days, average of three starts."""
    a, b = ret(p), ret(q); tot = 0
    for s in (0, 7, 14):
        t = np.arange(n); last = ((t - 1 - s) // 21) * 21 + s; h = np.where(last >= 0, w[np.maximum(last, 0)], w[0] if w.min() == w.max() else 0); h = np.r_[h[0], h[:-1]]; mv = np.abs(np.diff(np.r_[h[0], h])); tot = tot + curve((1 - h) * a + h * b - 2 * cost * mv)
    return tot / 3


if __name__ == "__main__":
    g_ = lambda p: grade(p, 0, SPLIT_) + grade(p, SPLIT_, n) + grade(p); print("points, score, worst 12 months, deepest fall")
    for k, p in {**ENG, **ABS}.items(): print(f"  {k:18}", " | ".join("%+.1f %.1f %.0f %.0f" % grade(p, a, b) for a, b in ((0, SPLIT_), (SPLIT_, n), (0, n))) if k != "SPY" else "")
    for e, p in ENG.items():
        B, hot, wild = brakes(p); l = (np.log(p) - np.log(SP)) * 100; nx = np.r_[l[126:] - l[:-126], np.full(126, np.nan)]
        for nm, x, cuts in (("last half year", hot, (-99, 0, 5, 10, 15, 99)), ("swings", wild, (0, 8, 10, 13, 16, 99))):
            for h, (a, b) in (("2012-18", (0, SPLIT_)), ("2019-26", (SPLIT_, n))): print(f"FACT {e}, {h}, next 6 months by {nm}:", " | ".join(f"{u} to {v}: {np.nanmean(nx[a:b][(x[a:b] > u) & (x[a:b] <= v)]):+.1f} ({np.mean((x[a:b] > u) & (x[a:b] <= v)):.0%})" if ((x[a:b] > u) & (x[a:b] <= v)).any() else f"{u} to {v}: none" for u, v in zip(cuts, cuts[1:])))
    rows = []
    for e, p in ENG.items():
        B = brakes(p)[0]
        for a, q in ABS.items():
            for b, w in B.items():
                for s in (.25, .5, .75): rows.append((e, a, b, s, w.mean() * s, *g_(braked(p, q, w * s))))
    c = ["engine", "absorber", "brake", "share", "used"] + [h + x for h in ("old_", "new_", "all_") for x in ("points", "score", "worst", "fall")]; o = pd.DataFrame(rows, columns=c); o.round(2).to_csv("shock.csv", index=False); print("versions", len(o)); f_ = lambda r: f"{r.engine}, {r.absorber}, {r.brake}, {r.share:.0%} (used {r.used:.0%}): old {r.old_points:+.1f} {r.old_score:.1f} {r.old_worst:.0f} | new {r.new_points:+.1f} {r.new_score:.1f} {r.new_worst:.0f} | all {r.all_points:+.1f}, {r.all_score:.1f}, worst {r.all_worst:.0f}, fall {r.all_fall:.0f}"
    for x, y in (("old_", "new_"), ("new_", "old_")): u = o[o[x + "points"] >= 6].copy(); u["k"] = u[x + "points"] / -u[x + "worst"].clip(upper=-1); u = u.sort_values("k", ascending=False); print(f"\n(1) CHOSEN on {x}: "); [print("   ", f_(r)) for r in u.head(5).itertuples()]; print(f"    the best 30 on average in the other half: {u.head(30)[y + 'points'].mean():+.1f}, score {u.head(30)[y + 'score'].mean():.1f}, worst {u.head(30)[y + 'worst'].mean():.0f}")
    for k in ("brake", "absorber", "engine", "share"): print(f"\n(2) by {k}:\n", o.groupby(k)[["used"] + [q for q in c[5:]]].mean().round(1).to_string())
    print("\nnearest the dream, all years known:"); u = o.copy(); u["gap"] = (10 - u.all_points).clip(lower=0) + (-5 - u.all_worst).clip(lower=0) + (3.5 - u.all_score).clip(lower=0) * 3; u = u.sort_values("gap"); [print("   ", f_(r)) for r in u.head(12).itertuples()]
    print("\n(3) TIMING LUCK")
    for r in list(u.head(3).itertuples()) + list(o[(o.brake != "always on")].assign(k=lambda x: x[["old_score", "new_score"]].min(axis=1)).sort_values("k", ascending=False).head(3).itertuples()):
        p, q = ENG[r.engine], ABS[r.absorber]; w = brakes(p)[0][r.brake] * r.share; a = np.array([grade(braked(p, q, np.roll(w, int(k)))) for k in np.random.default_rng(1).integers(126, n - 126, 500)]); print("   ", f_(r), f"\n        moved to other dates: {np.median(a[:, 0]):+.1f}, {np.median(a[:, 1]):.1f}, worst {np.median(a[:, 2]):.0f} | the real dates beat {np.mean(a[:, 0] < r.all_points):.0%} in points, {np.mean(a[:, 1] < r.all_score):.0%} in score, {np.mean(a[:, 2] < r.all_worst):.0%} in worst 12 months")
