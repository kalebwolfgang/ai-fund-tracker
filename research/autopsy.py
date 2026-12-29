"""AUTOPSY: where do our strategies break, stock by stock? (Kaleb, Dec 29, 2026, 3:48pm: "a couple rounds of reviews".) Only looking, no new strategy.      python autopsy.py
Rebuilds what every account held (7 start days, the same rules as all_in.c). Strategies: third account | recipe (reports read by hand) | recipe by script (the first 96 read by tech_numbers.py, the way it would really run) | small tech teams (trend, climb, sales speeding up, profit up, research, news, talk).
ROUND 1, every fall of 10 or more against SPY: how much came from the tech area, from the stock's own small industry (SIC 3 digits) and from the stock itself; how many stocks made half of the loss; how many of all held lost; slow slide or few bad days; which ones.
ROUND 2, every stock in every month held: 14 things known that day (table TR). In falls, and in all other months, how did the third of our stocks with the most of it do against the third with the least? A usable pattern costs in falls and does not pay as much in the other months, in 2012-18 AND 2019-26, in more than one strategy.
ROUND 3, the account as a whole: before the bad months, was it more alike (stocks moving together), more in one industry, hotter, wilder?"""
import sys, os
sys.argv = [sys.argv[0], "test"]; S9 = open("tech_numbers.py").read(); i = S9.index('if MODE == "test":'); body = S9[i:].split("\n"); exec(S9[:i]); READ_ = read; SCR = {}
for t_ in pd.read_csv(ROOT + "/data/labels/tech_buckets.csv").ticker:
    try: c_ = READ_(t_); SCR[t_] = c_ if len(c_) else None
    except Exception as e_: print(t_, "failed", str(e_)[:60])
k_ = next(n for n, q in enumerate(body) if q.strip().startswith("s0 = rec(rep=False)")); exec("\n".join(q[4:] for q in body[1:k_]))
def mix_(who, raw_): f = {k: pct(np.where(who, raw_[k][D[:, None], cj], np.nan)) for k in raw_}; return c(pct(np.nanmean(np.stack(list(f.values())), 0)))
def dish_(who, raw_):
    global READ
    READ = who; return places(s0, (s0 * 3 + mix_(who, raw_)) / 4)
r2_ = {k: np.full((N, M), np.nan, np.float32) for k in raw}
for n, z in SCR.items():
    if z is None: continue
    js = np.flatnonzero(np.isin(ck, [q.lstrip("0") for q in t.get(n, "").split()])); z = z.reset_index(drop=True); b = z.beat.where(z.beat.abs() <= 30); bb, ss, aa = b - b.shift(1).rolling(8, min_periods=4).median(), z.growth - z.growth.shift(1), z.promised_growth - z.growth; r_ = np.searchsorted(DATES, z.first_close.fillna("9999").astype(str).values) + 1
    for i_, a in enumerate(r_):
        e = min(a + 84, r_[i_ + 1] if i_ + 1 < len(r_) else N, N)
        if a < N: r2_["beat"][a:e, js], r2_["speed"][a:e, js], r2_["asks"][a:e, js] = bb[i_], ss[i_], aa[i_]
s0 = rec(rep=False); RD = ready("tech"); SC = {"recipe": [(dish_(OLD, raw), 10, 25)], "recipe by script": [(dish_(OLD, r2_), 10, 25)], "small tech teams": [(dish("tech", (k,), RD), 10, 25) for k in "trend climb speeding profit research news talk".split()]}; READ = OLD
# the third account's scores, caught where they are handed to team()
import builtins; CAUGHT = []; team0 = team
def team(score, n=30, keep=90, cost=None, **k): CAUGHT.append((np.array(score), n, keep)); return team0(score, n, keep, cost, **k)
T_ = go2()["T"]; CAUGHT = [q for q in CAUGHT if True]; print("teams caught:", len(CAUGHT)); team = team0; best = None
for u in ([CAUGHT[-2:]] + [CAUGHT[i:i + 2] for i in range(0, len(CAUGHT) - 1)] + [[q] for q in CAUGHT]):
    p = together([team0(*q) for q in u]); d_ = np.abs(np.log(p) - np.log(T_)).max(); best = min([b for b in (best, (d_, u)) if b], key=lambda q: q[0])
print("third account rebuilt within", round(float(best[0]) * 100, 3), "points"); SC["third account"] = [q for q in best[1]]; SC = {k: SC[k] for k in ("third account", "recipe", "recipe by script", "small tech teams")}


def holdings(s, n, keep):
    """Every month of every stock held: start day, day it ends, column, days held so far."""
    x = np.where(np.isfinite(s), s, -np.inf); o = np.argsort(-x, 1, kind="stable"); out = []
    for f in OFF:
        have = {}; ts = when[f]
        for i, a in enumerate(ts):
            r = at_day[a]; p = [COL[r, k] for k in o[r] if x[r, k] > -np.inf]; e = ts[i + 1] if i + 1 < len(ts) else N - 1; new_ = [j for j in p[:keep] if j in have and not GONE[a, j]][:n]; new_ += [j for j in p if j not in new_ and j not in have][:n - len(new_)] if len(new_) < n else []
            if len(new_) < 10: have = {}; continue
            have = {j: have.get(j, a) for j in new_}; out += [(a, e, j, a - have[j], r) for j in new_]
    return out


H = {}; CL = np.cumsum(np.log1p(np.nan_to_num(R)), 0, dtype=np.float64); LS = np.cumsum(np.log1p(SPY)); etf = np.load("/tmp/etf_curves.npz")["XLK"]; LX = np.full(N, np.nan); LX[A0:] = np.log(etf); S3 = np.array(meta['SIC']) // 10
for k, tm in SC.items():
    H[k] = pd.concat([pd.DataFrame(holdings(*q), columns=["a", "e", "j", "held", "r"]).assign(team=i, w=1 / (7 * len(tm) * q[1])) for i, q in enumerate(tm)], ignore_index=True); p = together([team0(*q) for q in tm]) if len(tm) > 1 else team0(*tm[0]); H[k].attrs["p"] = p; d = np.zeros(N)
    for a, e, j, w in H[k][["a", "e", "j", "w"]].itertuples(index=False): a, e, j = int(a), int(e), int(j); d[a + 1:e + 1] += w * (R[a + 1:e + 1, j] - SPY[a + 1:e + 1])
    H[k].attrs["day"] = d; q_ = np.log(p) - np.log(SP); print(f"{k:18} {line(g6(p))} worst {w12(p):.0f} | stock-months {len(H[k])} | rebuilt day by day alike {np.corrcoef(d[A0 + 1:], np.diff(q_))[0, 1]:.3f}", flush=True)
U_ = U; ind = {}
def indret(j):
    k = S3[j]
    if k not in ind: x = np.where(U_[:, S3 == k], R[:, S3 == k], np.nan); ind[k] = (np.nan_to_num(np.nansum(x, 1)), np.isfinite(x).sum(1))
    s, n = ind[k]; own = np.where(U_[:, j], np.nan_to_num(R[:, j]), 0); m = n - U_[:, j]; return np.where(m >= 2, (s - own) / np.maximum(m, 1), np.nan)
SYM = meta["SYM"]; FALLS = {}; XR = np.r_[np.zeros(A0 + 1), etf[1:] / etf[:-1] - 1]
print("\nROUND 1")
for k, h in H.items():
    l = np.log(h.attrs["p"]) - np.log(SP); dd = l - np.maximum.accumulate(l); f, i = [], 0
    while i < len(l):
        if dd[i] < 0:
            b = i
            while b < len(l) and dd[b] < 0: b += 1
            lo = i - 1 + int(np.argmin(l[i - 1:b])); f.append((l[lo] - l[i - 1], i - 1 + A0, lo + A0)); i = b
        else: i += 1
    f = sorted([q for q in f if q[0] < -.095], key=lambda q: q[1]); FALLS[k] = f; print(f"\n{k}: {len(f)} falls")
    for v, a0, b0 in f:
        g = {}; pt = np.zeros(3)
        for a, e, j, w in h[(h.e > a0) & (h.a < b0)][["a", "e", "j", "w"]].itertuples(index=False):
            s_ = slice(int(max(a, a0)) + 1, int(min(e, b0)) + 1); j = int(j); x = R[s_, j] - SPY[s_]; i_ = indret(j)[s_]; i_ = np.where(np.isfinite(i_), i_, XR[s_]); pt += w * np.array([(XR[s_] - SPY[s_]).sum(), (i_ - XR[s_]).sum(), (R[s_, j] - i_).sum()]); g[j] = g.get(j, 0) + w * x.sum()
        z = np.sort(np.array(list(g.values()))); tot = z.sum(); day_ = np.sort(h.attrs["day"][a0 + 1:b0 + 1]); w5 = sorted(g, key=g.get)[:7]; print(f"  {DATES[a0]} to {DATES[b0]} {v * 100:+.0f} | tech area {pt[0] * 100:+.0f}, own industry against tech {pt[1] * 100:+.0f}, stock itself {pt[2] * 100:+.0f} | {len(z)} stocks, {np.mean(z < 0):.0%} lost, half of the loss from {int(np.searchsorted(np.cumsum(z), tot / 2, side='left')) if False else int(np.argmax(np.cumsum(z) <= tot / 2)) + 1} | worst 5 days {day_[:5].sum() * 100:+.0f} of {len(day_)} days | {', '.join(f'{SYM[j]} {g[j] * 100:+.1f}' for j in w5)}")
import pickle; pickle.dump({k: SC[k] for k in ("third account", "recipe", "recipe by script")}, open("/tmp/autopsy_scores.pkl", "wb")); pickle.dump(dict(H={k: (h, h.attrs["p"], h.attrs["day"]) for k, h in H.items()}, FALLS=FALLS), open("/tmp/autopsy.pkl", "wb"))
