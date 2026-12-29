"""FIVE FIXES for K6 (Kaleb, Dec 29, 2026, 5:30pm: "lets try all 5"). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python five_fixes.py       results: five_fixes.csv
BASE  K6 cool: half third account; a quarter recipe and a quarter votes, each with the hot stocks brake; on top 5% for 126 days in each forecast jump at a big tech company with good money, 6 at most, none bought while the recipe is hot. +13.1, 4.9, 10 behind, deepest fall 14.
Its report card: weak when tech trails SPY and when the market falls; recipe and votes are nearly one bet; winners make 42, losers lose 12.
 1 TECH SWITCH   while the tech ETF is behind SPY over the last 126 days, the money of recipe and votes sits in the third account (looked at every 21 days, a day later, 0.15% each way)
 2 CASH          while SPY is below its own 200-day average, half of ALL money is in cash at the Fed's rate
 3 TWO BETS      votes may not hold the ten stocks the recipe likes best that day
 4 LET WINNERS RUN  a jump is sold as soon as it is 15 points behind SPY since it was bought; after 126 days it is kept while it is above its 200-day average, at most 504 days
 5 BET MORE WHEN THE GROUP CONFIRMS  10% in place of 5% when at least a third of the company's industry (3 SIC digits, 4 or more companies) shows a jump on the day it is bought; all jumps together never more than 30%
EACH ALONE, then ALL 32 MIXES. Also shown: lead in quarters with tech 2+ behind, and in the six big drops.
HELD = better score than the base in 2012-18 AND 2019-26, worst 12 months not more than 1 deeper.   FAIR: the mix with the best score in one half looked at in the other.
LUCK  1, 2: the same switch moved to 300 other dates. 3: ten random other stocks of the list banned instead (40). 4: the same number of days held, handed to other jumps (100). 5: the double size handed to other jumps (100).
NEIGHBORS of what holds: 1: 63 and 189 days; 2: 25 and 100% cash, 150 and 250 days; 4: 10 and 25 points, 252 days at most; 5: 7.5 and 15%, a quarter of the industry."""
SRCM = open("margins.py").read(); exec(SRCM[:SRCM.index('if __name__ == "__main__":')]); rows = []; GM_ = CLU["good money"]; h_ = heat(s); COOLM = np.repeat(~(h_ > 25)[:, None], ON.shape[1], 1); NQ = len(SP); xl = np.load("/tmp/etf_curves.npz")["XLK"]; lx, ls = np.log(xl), np.log(SP); fr_ = pd.read_csv("../data/long/fed_rate.csv"); fr_.columns = ["day", "rate"] + list(fr_.columns[2:]); fr_ = fr_.set_index("day").rate.astype(float).sort_index(); rate = fr_.reindex(sorted(set(fr_.index) | set(DATES[A0:]))).ffill().reindex(DATES[A0:]).values; CASH = np.cumprod(np.r_[1, 1 + rate[:-1] / 100 / 252]); print("Fed rate, middle", np.median(rate)); RB = br(s); JB = TT & FS_ & GM_ & COOLM; J0 = cases(JB); sv = np.where(TT & (vv_ > 0), vv_ + .5 * c(pct(s)), np.nan)
def sw(p, q, w, shift=0):
    """w: 0 to 1 for every day, known at its close."""
    w = np.roll(w, shift) if shift else w; a, b, tot = r_(p), r_(q), 0
    for k in (0, 7, 14): t = np.arange(NQ); last = ((t - 1 - k) // 21) * 21 + k; g = np.where(last >= 0, w[np.maximum(last, 0)], 0); mv = np.abs(np.diff(np.r_[g[0], g])); tot = tot + np.cumprod(1 + (1 - g) * a + g * b - .003 * mv)
    return tot / 3
bk = lambda x, k: np.r_[np.full(k, np.nan), x[:-k]]; techw = lambda k=126: np.nan_to_num(((lx - ls) - bk(lx - ls, k)) < 0).astype(float) * (np.arange(NQ) >= k); cashw = lambda k=200, sh=.5: (np.log(SP) < pd.Series(np.log(SP)).rolling(k).mean().values).astype(float) * sh; ban10 = top(s, 10); votes2 = lambda ban: br(np.where(ban, np.nan, sv))
def run_out(L, cut=15, cap=504, after=126):
    out = []
    for q, e, j, i in L:
        x = (CL[q:min(q + cap, N - 1) + 1, j] - CL[q, j]) - (LS[q:min(q + cap, N - 1) + 1] - LS[q]); bad = np.flatnonzero(np.expm1(x) * 100 < -cut)
        if j not in below: y = CL[:, j]; below[j] = y < pd.Series(y).rolling(200).mean().values
        low = np.flatnonzero(below[j][q + after:min(q + cap, N - 1) + 1]); e2 = min(q + cap, N - 1); e2 = min(e2, q + bad[0] + 1) if len(bad) else e2; e2 = min(e2, q + after + low[0] + 1) if len(low) else e2; g = np.flatnonzero(GONE[q + 1:e2 + 1, j]); out.append((q, min(e2 if not len(g) else q + 1 + g[0], N - 1), j, i))
    return out
MI = {}
def group(j, i, th=1 / 3): return any(SH[i][m] >= th for m in np.flatnonzero(COL[i] == j))
def plate2(L, base, size, cap=.3):
    w, x, act, cost = np.zeros(N), np.zeros(N), {}, np.zeros(N)
    for (q, e, j, i), z in sorted(zip(L, size)):
        act = {a: b for a, b in act.items() if b[0] > q}
        if j in act or sum(b[1] for b in act.values()) + z > cap + 1e-9: continue
        act[j] = (e, z); w[q + 1:e + 1] += z; x[q + 1:e + 1] += z * np.nan_to_num(R[q + 1:e + 1, j]); cost[q + 1] += .003 * z; cost[min(e, N - 1)] += .003 * z
    return np.cumprod(1 + ((1 - w) * np.r_[np.zeros(A0), r_(base)] + x - cost)[A0:])
VO = {0: br(sv), 1: votes2(ban10)}
def build(f, tk=126, ck=200, cs=.5, cut=15, cap=504, big=.1, th=1 / 3, sh1=0, sh2=0, V=None, L=None, size=None):
    fast = together([RB, VO[int(3 in f)] if V is None else V]); fast = sw(fast, T_, techw(tk), sh1) if 1 in f else fast; b = together([T_, fast]); L = (run_out(J0, cut, cap) if 4 in f else J0) if L is None else L; size = [(big if 5 in f and group(j, i, th) else .05) for q, e, j, i in L] if size is None else size; p = plate2(L, b, size); return sw(p, CASH, cashw(ck, cs), sh2) if 2 in f else p
qi = np.arange(0, NQ, 63); lg = lambda p: np.diff(np.log(np.asarray(p)[qi])) * 100; lag = (lg(xl) - lg(SP)) < -2; DT_ = DATES[A0:]; DROP = (("2015-06-01", "2016-02-15"), ("2018-09-20", "2018-12-24"), ("2020-02-19", "2020-03-23"), ("2022-01-03", "2022-10-12"), ("2025-02-19", "2025-04-08"), ("2026-06-22", "2026-11-25")); drops = lambda p: [int(round((p[min(np.searchsorted(DT_, b), NQ - 1)] / p[np.searchsorted(DT_, a)] - 1) * 100)) for a, b in DROP]; low_ = lambda p: (np.exp((np.log(p) - np.maximum.accumulate(np.log(p))).min()) - 1) * 100
NAME = {1: "tech switch", 2: "cash", 3: "two bets", 4: "winners run", 5: "more for the group"}; import itertools
def note(n, p): r = row(p); say(n[:44], r); rows.append((n, *r, (lg(p) - lg(SP))[lag].mean(), low_(p), *drops(p))); print(f"        tech lagging {(lg(p) - lg(SP))[lag].mean():+.1f} a quarter | in the drops {drops(p)} | deepest loss of money {low_(p):.0f}%"); return r
print("SPY in the drops", drops(SP), f"{low_(SP):.0f}%", "| switch on", f"{techw().mean():.0%}", "cash on", f"{(cashw() > 0).mean():.0%}", "| jumps", len(J0), "with the group", sum(group(j, i) for q, e, j, i in J0)); B0 = build(()); b0 = note("BASE", B0); ok = {}
for k in NAME: r = note(f"{k} {NAME[k]}", build((k,))); ok[k] = r[1] > b0[1] and r[5] > b0[5] and r[10] >= b0[10] - 1; print("        HELD" if ok[k] else "        no")
import contextlib, io; res = {}
for n in range(0, 6):
    for f in itertools.combinations(NAME, n):
        with contextlib.redirect_stdout(io.StringIO()): res[f] = note("+".join(map(str, f)) or "base", build(f))
o = pd.DataFrame([(("+".join(map(str, f)) or "base"), *r) for f, r in res.items()], columns=["mix"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall"]); print("\nALL 32, best by score:\n", o.sort_values("all_score", ascending=False)[["mix", "old_points", "old_score", "new_points", "new_score", "all_points", "all_score", "all_worst", "all_fall", "may_score"]].round(1).to_string(index=False)); print("what each adds on average over the 16 mixes with and without it:")
for k in NAME: a = o[o.mix.str.contains(str(k))]; b = o[~o.mix.str.contains(str(k))]; print(f"   {k} {NAME[k]:20}", {c_: round(float(a[c_].mean() - b[c_].mean()), 2) for c_ in ("old_points", "old_score", "new_points", "new_score", "all_points", "all_worst", "all_fall")})
for x, y in (("old_score", "new"), ("new_score", "old")): t = o.sort_values(x, ascending=False).iloc[0]; print(f"FAIR best {x}: {t.mix} | other half {t[y + '_points']:+.1f}, {t[y + '_score']:.2f} (base {b0[4 if y == 'new' else 0]:+.1f}, {b0[5 if y == 'new' else 1]:.2f})")
print("\nLUCK"); bt = lambda n, a, r: print(f"   {n}: middle", np.median(a[:, [1, 5, 8, 9, 10]], 0).round(1), "| real one beats", [f"{np.mean(a[:, i] < r[i]):.0%}" for i in (1, 5, 8, 9, 10)], "(score old, new, points, score, worst)"); g = np.random.default_rng(3); SHF = g.integers(126, NQ - 126, 300); bt("1 other dates", np.array([row(build((1,), sh1=int(k))) for k in SHF]), res[(1,)]); bt("2 other dates", np.array([row(build((2,), sh2=int(k))) for k in SHF]), res[(2,)]); a = []
for z in range(40): u = np.where(TT, np.random.default_rng(z).random(M)[cj], np.nan); a.append(row(build((), V=votes2(top(np.where(ban10, np.nan, u), 10)))))
bt("3 ten others banned", np.array(a), res[(3,)]); L4 = run_out(J0); a = []; hd = [e - q for q, e, j, i in L4]
for z in range(100): p_ = np.random.default_rng(z).permutation(hd); a.append(row(build((), L=[(q, min(q + int(h), N - 1), j, i) for (q, e, j, i), h in zip(J0, p_)])))
bt("4 holding times dealt", np.array(a), res[(4,)]); s5 = [.1 if group(j, i) else .05 for q, e, j, i in J0]; bt("5 double sizes dealt", np.array([row(build((), size=list(np.random.default_rng(z).permutation(s5)))) for z in range(100)]), res[(5,)]); print("   held days, middle", np.median(hd), "| sold early", sum(h < 126 for h in hd), "kept longer", sum(h > 126 for h in hd))
print("\nNEIGHBORS"); [say(n, row(build(f, **k))) for n, f, k in (("1: 63 days", (1,), dict(tk=63)), ("1: 189 days", (1,), dict(tk=189)), ("2: 25% cash", (2,), dict(cs=.25)), ("2: all cash", (2,), dict(cs=1.)), ("2: 150 days", (2,), dict(ck=150)), ("2: 250 days", (2,), dict(ck=250)), ("4: cut at 10", (4,), dict(cut=10)), ("4: cut at 25", (4,), dict(cut=25)), ("4: never cut", (4,), dict(cut=999)), ("4: 252 days at most", (4,), dict(cap=252)), ("5: 7.5%", (5,), dict(big=.075)), ("5: 15%", (5,), dict(big=.15)), ("5: a quarter of the industry", (5,), dict(th=.25)))]
pd.DataFrame(rows, columns=["what"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall", "tech_lags", "deepest_loss"] + [a[:7] for a, b in DROP]).round(2).to_csv("five_fixes.csv", index=False)
