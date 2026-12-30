"""K7 small on 2001 to 2012 and the SAME machine on 2012 to 2026 (Kaleb, Dec 29, 2026: "see if it's just recent tech gains juicing the gains").      python old_years.py old | new       plan: old_years_plan.md, saved to GitHub before any run
old: /tmp/boom/oldpx.pkl (trend_rider/oldpx.py) and data/labels/old_reports.csv.gz (old_reports.py from data/long/reports/old_tech_2003_2012.csv.xz).   new: the files of all_in.py and data/labels/report_numbers*."""
import sys, os, glob, pickle, ctypes, subprocess
import numpy as np, pandas as pd
ERA = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); DATA = HERE + "/../data/"
subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", "/tmp/winners.so", HERE + "/winners.c"], check=True); LH = ctypes.CDLL("/tmp/winners.so"); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); np.seterr(all="ignore")
o_ = open(HERE + "/own_etf.py").read(); exec(o_[o_.index("def sector(s):"):o_.index("def finer(")])
F9 = pd.read_csv(DATA + "long/funds_1999.csv")
def etf(e, days): z = F9[F9.etf == e].set_index("day").sort_index(); r = (z.close + z.dividend.fillna(0)) / z.close.shift(1) - 1; return r.reindex(days).fillna(0).values
if ERA == "old":
    G = pickle.load(open("/tmp/boom/oldpx.pkl", "rb")); DAYS, R, has, DV, SYM, TECH = G["DAYS"], G["R"].astype(np.float32), G["has"], np.nan_to_num(G["DV"]), G["S"], G["TE"]; N, M = R.shape; SPY = G["SPY"].astype(float); age = np.cumsum(has, 0); lastp = np.maximum.accumulate(np.where(has, np.arange(N)[:, None], -99), 0); GONE = (np.arange(N)[:, None] > G["last"][None, :]).astype(np.uint8); BIGV = np.where((age >= 252) & (np.arange(N)[:, None] - lastp <= 10) & (DV > 1e6), DV, 0); A0 = int(np.searchsorted(DAYS, "2001-02-05")); K = "/tmp/101story/studyml/TimeseriesTutorial/stock-data/ETFs/"
    def kg(e): x = pd.read_csv(K + e + ".us.txt").set_index("Date").Close; return x.pct_change().reindex(DAYS)
    b, i_ = kg("xlf"), kg("xli"); SAFE = np.where(b.notna() & i_.notna(), (b.fillna(0) + i_.fillna(0)) / 2, SPY); rep = pd.read_csv(DATA + "labels/old_reports.csv.gz", dtype={"filed": str}); at = {s: j for j, s in enumerate(SYM)}
    SP_ = {"2001-02 crash": ("2001-02-05", "2002-12-31"), "2003-07": ("2003-01-01", "2007-12-31"), "2008-Feb 2009 crash": ("2008-01-01", "2009-02-28"), "Mar 2009-12": ("2009-03-01", "2012-12-31"), "ALL": ("2001-02-05", "2012-12-31")}
else:
    B_ = "/tmp/allin/"; meta = pd.read_pickle(B_ + "meta.pkl"); DAYS = np.array(meta["DATES"]); R = np.load(B_ + "R.npy").astype(np.float32); GONE = np.load(B_ + "gone.npy").astype(np.uint8); R = np.nan_to_num(R); N, M = R.shape; SPY = np.array(meta["SPY"], float); U0 = np.load(B_ + "U.npy"); V = np.load(B_ + "value.npy", mmap_mode="r"); BIGV = np.where(U0, V, 0); SYM = np.array([str(x) for x in meta["SYM"]]); TECH = np.array([sector(int(s)) == "XLK" for s in meta["SIC"]]); A0 = int(np.searchsorted(DAYS, "2012-01-03")); ie = pd.read_csv(DATA + "long/industry_etfs.csv.xz"); 
    def kg(e): z = ie[ie.etf == e].set_index("day").sort_index(); return ((z.close + z.dividend.fillna(0)) / z.close.shift(1) - 1).reindex(DAYS).fillna(0).values
    SAFE = (kg("XLF") + kg("XLI")) / 2; ck = np.array([str(c).lstrip("0") for c in meta["CIK"]]); T0 = pd.read_csv(DATA + "labels/tech.csv", dtype=str).set_index("ticker").ciks.to_dict(); T0["META"], T0["AVGO"] = "1326801", "1730168 1441634"; rep = []; at = {}
    for f in glob.glob(DATA + "labels/report_numbers/*.csv") + glob.glob(DATA + "labels/report_numbers_script/*.csv"):
        t = os.path.basename(f)[:-4]; js = np.flatnonzero(np.isin(ck, [q.lstrip("0") for q in str(T0.get(t, "")).split()]))
        if len(js): z = pd.read_csv(f, dtype={"filed": str}); z["ticker"] = t; rep.append(z); at[t] = js
    rep = pd.concat(rep); print("companies with reports", rep.ticker.nunique())
    SP_ = {"2012-18": ("2012-01-03", "2018-12-31"), "2019-22": ("2019-01-01", "2022-12-31"), "2023-26": ("2023-01-01", "2026-11-27"), "ALL": ("2012-01-03", "2026-11-27")}
R, GONE, SPY = np.ascontiguousarray(R, np.float32), np.ascontiguousarray(GONE, np.uint8), np.ascontiguousarray(SPY, np.float64)          # row by row, or the C part reads another stock's days
CL = np.cumsum(np.log1p(R), 0, dtype=np.float64); LS = np.cumsum(np.log1p(SPY)); px = np.exp(CL); cs = np.cumsum(px, 0); AV = np.full(CL.shape, np.nan, np.float32); AV[200:] = (np.log(px[200:]) - np.log((cs[200:] - cs[:-200]) / 200)) * 100; del px, cs
OFF = list(range(0, 21, 3)); when = {o: [t for t in range(A0, N - 1) if t == A0 or (t - A0 - 1) % 21 == o] for o in OFF}; D = np.array(sorted({t for v in when.values() for t in v})); atd = {t: i for i, t in enumerate(D)}; ROW = {}
for o in OFF: ROW[o] = np.full(N, -1, np.int32); ROW[o][when[o]] = [atd[t] for t in when[o]]
nD = len(D); ld = lambda k: np.stack([CL[q] - CL[max(q - k, 0)] - LS[q] + LS[max(q - k, 0)] for q in D]) * 100
VB = BIGV[D]; rkv = pd.DataFrame(-np.where(VB > 0, VB, np.nan)).rank(axis=1).values; ON = rkv <= 1000; TT = pd.DataFrame(-np.where((VB > 0) & TECH & ON, VB, np.nan)).rank(axis=1).values <= 100; pct = lambda x, ok: pd.DataFrame(np.where(ok, x, np.nan)).rank(axis=1, pct=True).values
L6, L12, UP3, TR = ld(126), np.stack([CL[max(q - 21, 0)] - CL[max(q - 252, 0)] - LS[max(q - 21, 0)] + LS[max(q - 252, 0)] for q in D]) * 100, ld(756), AV[D]; FAR = UP3 >= 150
print(ERA, "stocks", M, "to choose from on a usual day", int(np.median(ON.sum(1))), "first year", int(np.median(ON[:80].sum(1))), "| tech", int(np.median(TT.sum(1))), "first year", int(np.median(TT[:80].sum(1))), "| too far", f"{(FAR & TT).sum() / TT.sum():.0%} of tech")
# reports: known from the day after the first close with the report, 84 trading days or until the next one
beat, speed, asks = (np.full((N, M), np.nan, np.float32) for _ in range(3)); EV = []
for t, z in rep.groupby("ticker"):
    if t not in at: continue
    js = np.atleast_1d(at[t]); z = z.sort_values("filed").reset_index(drop=True); fc = z["first_close"].fillna("9999").astype(str).values if "first_close" in z else None; r_ = np.searchsorted(DAYS, fc if fc is not None else z.filed.values.astype(str), side="left") + (0 if fc is not None else 1); b = z.beat.where(z.beat.abs() <= 30); bb = b - b.shift(1).rolling(8, min_periods=4).median(); g = z.growth.where(z.growth.abs() < 300); ss = g - g.shift(1); pg = z.promised_growth.where(z.promised_growth.abs() < 300); aa = pg - g
    for i, a in enumerate(r_ + 1):
        e = min(a + 84, r_[i + 1] + 1 if i + 1 < len(r_) else N, N)
        if a >= N: continue
        beat[a:e, js], speed[a:e, js], asks[a:e, js] = bb[i], ss[i], aa[i]
        if pg[i] >= 15 and aa[i] >= 10: EV.append((int(a - 1), js))
RB_ = [pct(x[D], TT) for x in (beat, speed, asks)]; READ = np.isfinite(np.stack(RB_)).any(0) & TT; MIX = np.nan_to_num(pct(np.nanmean(np.stack(RB_), 0), READ), nan=.5); print("tech companies with a fresh report on a usual day", int(np.median(READ.sum(1))), "by year", {y: int(np.median(READ[[i for i, q in enumerate(D) if DAYS[q][:4] == y]].sum(1))) for y in sorted({DAYS[q][:4] for q in D})}, "| forecast jumps", len(EV))
def order(s): x = np.where(np.isfinite(s), s, -np.inf); o = np.argsort(-x, 1, kind="stable")[:, :400]; return np.ascontiguousarray(np.where(np.take_along_axis(x, o, 1) > -np.inf, o, -1).astype(np.int32))
def acc(s, n, keep, run=0, cap=1., far=True, cost=.0015):
    p, b, z, tot, inf = order(s), np.ascontiguousarray((FAR if far else np.zeros_like(FAR)).astype(np.uint8)), np.zeros((nD, M), np.uint8), 0, np.zeros(5)
    for f in OFF: out = np.zeros(N - A0); LH.account_h(ptr(R), ptr(GONE), ptr(SPY), M, A0, N - 1, ptr(ROW[f]), ptr(p), ptr(b), ptr(z), p.shape[1], n, keep, 40, 0, ctypes.c_double(1.5), run, ctypes.c_double(cap), 0, ctypes.c_double(cost), ptr(out), ptr(inf)); tot = tot + out
    return tot / 7
r_of = lambda p: np.r_[0, p[1:] / p[:-1] - 1]; cum = lambda r: np.r_[1, np.cumprod(1 + r[A0 + 1:N])]; SP, SF = cum(SPY), cum(SAFE)
def together(ps):
    r = np.array([r_of(p) for p in ps]); v = [1.]
    for a in range(1, r.shape[1], 63): v += list(v[-1] * (np.full(len(ps), 1 / len(ps)) @ np.cumprod(1 + r[:, a:a + 63], 1)))
    return np.array(v)
def heat(s, n=10): o = order(s)[:, :n]; return np.nan_to_num(np.nanmean(np.where(o >= 0, np.take_along_axis(L6, np.maximum(o, 0), 1), np.nan), 1))
def wait(p, h, share=.5, lim=25):
    w = np.zeros(N - A0); w[D - A0] = (h > lim) * share; w = pd.Series(np.where(np.isin(np.arange(N - A0), D - A0), w, np.nan)).ffill().fillna(0).values; a, b, tot = r_of(p), r_of(SF), 0
    for s in (0, 7, 14): t = np.arange(N - A0); last = ((t - 1 - s) // 21) * 21 + s; g = np.where(last >= 0, w[np.maximum(last, 0)], 0); mv = np.abs(np.diff(np.r_[g[0], g])); tot = tot + np.cumprod(1 + (1 - g) * a + g * b - .003 * mv)
    return tot / 3
def plate(L, base, z=.05, mx=6):
    w, x, act, cost = np.zeros(N), np.zeros(N), {}, np.zeros(N)
    for q, e, j in sorted(L):
        act = {a: b for a, b in act.items() if b > q}
        if j in act or len(act) >= mx: continue
        act[j] = e; w[q + 1:e + 1] += z; x[q + 1:e + 1] += z * R[q + 1:e + 1, j]; cost[q + 1] += .003 * z; cost[min(e, N - 1)] += .003 * z
    return np.cumprod(1 + ((1 - w) * np.r_[np.zeros(A0), r_of(base)] + x - cost)[A0:])
OS = pd.read_csv(DATA + "long/osap_vw.csv.xz", usecols=["month", "RD|10", "Mom12m|10"]).set_index("month"); mo = pd.Series([d[:7] for d in DAYS]); k_ = mo.map(mo.value_counts()).values
def monthly(c): m = mo.map(OS[c] / 100).values.astype(float); r = np.where(np.isfinite(m), np.expm1(np.log1p(np.nan_to_num(m)) / k_), SPY); return cum(r)
RESEARCH, CLIMB_ALL = monthly("RD|10"), monthly("Mom12m|10"); top = lambda s, n: (pd.DataFrame(-np.where(np.isfinite(s), s, np.nan)).rank(axis=1, method="first").values <= n)
def places(s, key):
    out = s.copy()
    for i in range(nD): z = np.flatnonzero(READ[i] & np.isfinite(s[i])); out[i, z[np.argsort(-key[i, z], kind="stable")]] = np.sort(s[i, z])[::-1]
    return out
rg = np.random.default_rng(11)
def noise():
    bl = (D - A0) // 21; z = rg.normal(size=(bl.max() + 1, M)); [z.__setitem__(i, .85 * z[i - 1] + .527 * z[i]) for i in range(1, len(z))]; return z[bl]
def machine(luck=False, parts=False):
    if luck: c0, s, sv = np.where(ON, noise(), np.nan), np.where(TT, noise(), np.nan), np.where(TT, noise(), np.nan)
    else:
        c0 = np.nanmean(np.stack([pct(x, ON) for x in (L12, L6, TR)]), 0); t0 = np.where(TT, np.nan_to_num(pct(TR, TT), nan=.5), np.nan); s = places(t0, (t0 + MIX) / 2); clt = np.where(TT, np.nanmean(np.stack([pct(x, TT) for x in (L12, L6, TR)]), 0), np.nan); v = top(c0, 30).astype(float) + top(s, 10) + top(t0, 10) + top(clt, 10) + top(np.where(TT, RB_[1], np.nan), 10); sv = np.where(TT & (v > 0), v + .5 * np.nan_to_num(pct(s, TT)), np.nan)
    c = acc(c0, 30, 90); r0, v0 = acc(s, 10, 25, 1, .25), acc(sv, 10, 25, 1, .25); h = heat(s); r, v_ = wait(r0, h), wait(v0, heat(sv)); J = []
    for q, js in EV:
        i = min(int(np.searchsorted(D, q)), nD - 1); ok = [j for j in js if TT[i, j]]
        if q < A0 or h[i] > 25 or not ok or q + 7 >= N: continue
        j = int(rg.choice(np.flatnonzero(TT[i]))) if luck else ok[0]; J.append((q + 5, min(q + 131, N - 1), j))
    b = together([together([c, RESEARCH]), together([r, v_])]); p = plate(J, b); return (p, dict(climb=c, recipe=r0, votes=v0, recipe_brake=r, votes_brake=v_, base=b, jumps=len(J), JL=J, hot=float((h > 25).mean()))) if parts else p
def res(p, a, b, vs=None):
    vs = SP if vs is None else vs; i = max(int(np.searchsorted(DAYS, a)) - 1 - A0, 0); j = min(int(np.searchsorted(DAYS, b, side="right")) - 1 - A0, len(p) - 1); y = 252 / (j - i); d = np.diff(np.log(p[i:j + 1])) - np.diff(np.log(vs[i:j + 1])); k = len(d) // 63; z = d[:k * 63].reshape(k, 63).sum(1); w = np.r_[0, np.cumsum(d)]; w12 = (w[252:] - w[:-252]).min() * 100 if len(w) > 260 else np.nan
    return ((p[j] / p[i]) ** y - (vs[j] / vs[i]) ** y) * 100, z.mean() * 4 / (z.std() * 2) * (len(d) / 252) ** .5, w12, ((p[j] / p[i]) ** y - 1) * 100, (np.exp((np.log(p[i:j + 1]) - np.maximum.accumulate(np.log(p[i:j + 1]))).min()) - 1) * 100
if __name__ == "__main__":
    P, X = machine(parts=True); mean_ = lambda ok: np.r_[1, np.cumprod(1 + np.array([R[t + 1][o].mean() if (o := ok[np.searchsorted(D, t, side="right") - 1] & (GONE[t + 1] == 0)).any() else 0 for t in range(A0, N - 1)]))]
    C = {"K7 small": P, "without jumps": X["base"], "climb": X["climb"], "research (all US, dead too)": RESEARCH, "recipe": X["recipe"], "recipe with brake": X["recipe_brake"], "votes": X["votes"], "votes with brake": X["votes_brake"], "climb best tenth (all US, dead too)": CLIMB_ALL, "average stock of our list": mean_(ON), "average tech stock of our list": mean_(TT), "QQQ": cum(etf("QQQ", DAYS)), "XLK": cum(etf("XLK", DAYS))}
    print("\nagainst SPY: points a year / score / worst 12 months     jumps bought", X["jumps"], "| recipe hot", f"{X['hot']:.0%}"); print(f"{'':36}" + "".join(f"{k:>24}" for k in SP_)); print(f"{'SPY itself, a year':36}" + "".join(f"{res(SP, *v)[3]:+24.1f}" for v in SP_.values()))
    for n, p in C.items(): print(f"{n:36}" + "".join("{:+9.1f} {:5.1f} {:6.0f}  ".format(*res(p, *v)[:3]) + " " for v in SP_.values()) + f" money lost at worst {res(p, *SP_['ALL'])[4]:.0f}%")
    print("K7 small against", {n: [round(res(P, *v, vs=C[n])[0], 1) for v in SP_.values()] for n in ("QQQ", "XLK", "average tech stock of our list")}); y = np.array([d[:4] for d in DAYS[A0:]]); f = lambda p, g: p[y == g][-1] / p[max(np.flatnonzero(y == g)[0] - 1, 0)]; print("by year against SPY", {g: round((f(P, g) - f(SP, g)) * 100) for g in sorted(set(y))}); print("by year against QQQ", {g: round((f(P, g) - f(C["QQQ"], g)) * 100) for g in sorted(set(y))})
    q = np.array([[*res(p, *v)[:3]] for p in [machine(True) for _ in range(40)] for v in SP_.values()]).reshape(40, len(SP_), 3); print("\nLUCK, the same machine with random ranks, 40 times:"); [print(f"   {k:22} middle {np.median(q[:, i, 0]):+5.1f} {np.median(q[:, i, 1]):4.1f} {np.median(q[:, i, 2]):4.0f} | best {q[:, i, 0].max():+5.1f} {q[:, i, 1].max():4.1f} | K7 small beats {(q[:, i, 0] < res(P, *v)[0]).mean():.0%} by points, {(q[:, i, 1] < res(P, *v)[1]).mean():.0%} by score | lead over the middle one {res(P, *v)[0] - np.median(q[:, i, 0]):+.1f}") for i, (k, v) in enumerate(SP_.items())]
    pickle.dump((DAYS[A0:], C, SP), open(f"/tmp/boom/old_years_{ERA}.pkl", "wb"))
