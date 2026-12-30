"""SALES JUMPS CROSSED WITH EVERYTHING WE HAVE (Kaleb, Dec 29, 2026, 4:36pm: "they had to hit other metrics as well ... find where the best of it overlaps with existing stuff"). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python jumps.py       results: jumps_cases.csv, jumps_pairs.csv, jumps_plate.csv
CASES. Every quarterly report of the 240 tech companies, all read by the script (so it could run by itself), while the company is among the 1,000 biggest. Bought at the first deciding day after the first close with the report in it.
  JUMPS (3 kinds)   sales: growth at least 10 points above the growth before | forecast: growth its own forecast means at least 10 points above the growth just reported | both.   Growth meant or shown must be 15% or more. TAKEOVERS OUT: total assets more than 60% above a year ago.
CLUES (22, each also turned round): above its 200-day average; ahead of SPY over 6 months; not hot (under 25 ahead); neighbors getting better and climbing (tailwind); beat its forecast by more than usual; report well taken (first day 3 points above SPY); profit up; margin up; makes good money; fund money; often in the news; more in the news than usual; cheap for its sales; big; much research; few new shares; SPY above its 200-day average; among the recipe's best 25; on 2 or more of our ten lists; wild; much bet against; second jump in a row.
STEP 1  each kind alone, with every clue, with every pair of clues (at least 15 cases in each half). Measured against SPY and against the average tech company of that day, 126 and 252 days. FAIR: the 10 best of 2012-18 (average lead over the tech average in 126 days / its spread x root of the number) are looked at in 2019-26 and the other way round. LUCK: results dealt again among the cases of the same year, 200 times: how good is the best by chance, how good are ten chosen ones in the other half?
STEP 2  which single clues help in BOTH halves, for all three kinds?
STEP 3  EXITS, for each kind alone and with the clues of step 2 (all that help in both halves for that kind, at most 3 by the weaker half): 126 days | 252 days | HOLD WHILE IT SPEEDS UP: out at the first report whose forecast means less growth than it just had (or, without a forecast, whose growth is below the one before), at most 504 days | the same and out when it falls below its 200-day average.
STEP 4  IN THE PLATE: K5 (+10.4, 4.8, 12 behind) stays; every case gets 5% of all money, at most 6 at a time (30%), taken from K5 evenly, 0.15% each way.  Also only the cases that are on our lists already (they then weigh more).
KEPT = K5 with it has the better score in both halves and no worse worst 12 months, and beats 95 of 100 plates that buy random companies of the 100 tech list on the same days for the same time."""
import glob, sys
SRCX = open("two_scores.py").read(); exec(SRCX[:SRCX.index('if __name__ == "__main__":')].replace("sys.argv = [sys.argv[0], \"none\"]", "sys.argv = ['x', 'none']")); SY = np.array([str(q) for q in meta["SYM"]]); ROOT9 = os.path.abspath("..")
BX = "../data/labels/report_numbers_script/"
if not os.path.exists(BX):
    os.makedirs(BX); G = {"__name__": "x", "__file__": os.path.abspath("tech_numbers.py")}; sv = sys.argv; sys.argv = ["x", "none"]; S0 = open("tech_numbers.py").read(); exec(S0[:S0.index('if MODE == "test":')], G); sys.argv = sv
    for t in pd.read_csv(ROOT9 + "/data/labels/tech_buckets.csv").ticker:
        try: z = G["read"](t); z.to_csv(BX + t + ".csv", index=False)
        except Exception as e: print(t, "failed", str(e)[:80])
T9 = pd.read_csv(ROOT9 + "/data/labels/tech.csv", dtype=str).set_index("ticker").ciks; T9["META"], T9["AVGO"] = "1326801", "1730168 1441634"; ck9 = np.array(CIK_); s = Q9["recipe by script"][0][0]; L10 = [top(q[0], q[1]) for q in Q9["third account"]] + [top(v, 10) for v in SMALL.values()] + [top(s, 10)]; VOT = sum(x.astype(int) for x in L10); R25 = top(s, 25); L200 = np.stack([CL[q] - CL[q - 199:q + 1].mean(0) for q in D]); M200 = np.array([LS[q] - LS[q - 199:q + 1].mean() for q in D]); AG = np.stack([np.nan_to_num(x) for x in [np.zeros(1)]]); f = lambda b, n: full(b, n)
big_ = np.load("/tmp/lab_v1_numbers.npy", mmap_mode="r"); import swarm_bench as sb; TA, TA0 = big_[sb.ITEMS.index("total_assets")], big_[sb.ITEMS.index("total_assets_ago")]; NEWT, NEWN = f("news", "named in the story, year"), NEWS; FU = pct(np.nan_to_num(f("managers", "average weight"), nan=.5)); CH_ = rel("sales against price"); SZ = pct(V_); SHO = f("against", "FINRA shorts, share of the company") if ("against", "FINRA shorts, share of the company") in F_ else np.full(ON.shape, np.nan); WILD = pct(np.where(ON, np.take_along_axis(SD, cj, 1), np.nan)); PU, MU_, OA, FS = rel("operating profit up, against assets"), rel("margin up in a year"), rel("operating profit on assets"), 1 - rel("more shares than a year ago")
UPM = np.where(ON, np.take_along_axis(UP, cj, 1), np.nan); ev = []; REP = {}
for p in sorted(glob.glob(BX + "*.csv") + glob.glob(ROOT9 + "/data/labels/report_numbers/*.csv")):
    n = os.path.basename(p)[:-4]; z = pd.read_csv(p).sort_values("filed").reset_index(drop=True)
    if n not in T9 or not len(z): continue
    js = np.flatnonzero(np.isin(ck9, [q.lstrip("0") for q in str(T9[n]).split()])); b = z.beat.where(z.beat.abs() <= 30); bb = (b - b.shift(1).rolling(8, min_periods=4).median()).values; g = z.growth.values; g0 = z.growth.shift(1).values; pg = z.promised_growth.values; js_ = g - g0; jf = pg - g; J1 = (js_ >= 10) & (g >= 15); J2 = (jf >= 10) & (pg >= 15); t_ = np.searchsorted(DATES, z.first_close.fillna("9999").astype(str).values); slow = np.where(np.isfinite(pg), pg < g, np.where(np.isfinite(js_), js_ < 0, False)); REP[n] = (t_, slow)
    for i in range(len(z)):
        if not (J1[i] or J2[i]) or t_[i] >= N - 2 or DATES[t_[i]] < "2012-01-03": continue
        k = int(np.searchsorted(D, t_[i])); 
        if k >= len(D): continue
        q = D[k]; c9 = [(j, m) for j in js for m in np.flatnonzero(COL[k] == j)]
        if not c9 or q >= N - 2: continue
        j, m = c9[0]; a0, a1 = TA[q, j], TA0[q, j]; tk_ = bool(a0 / a1 > 1.6) if a0 == a0 and a1 == a1 and a1 > 0 else False; v = lambda x: x[k, m]; re = (np.expm1(CL[t_[i], j] - CL[t_[i] - 1, j]) - SPY[t_[i]]) * 100
        prev = bool(i and (J1[i - 1] or J2[i - 1])); h_ = lambda x: np.nan if v(x) != v(x) else v(x) > .5
        ev.append(dict(who=n, day=DATES[q], q=q, k=k, m=m, j=j, i=i, sales=J1[i], forecast=J2[i], both=J1[i] and J2[i], growth=g[i], before=g0[i], meant=pg[i], takeover=tk_, **{"above 200 days": L200[k, j] > 0, "ahead of SPY 6 months": v(UPM) > 0, "not hot": v(UPM) < 25, "tailwind": h_(TW), "beat more than usual": np.nan if bb[i] != bb[i] else bb[i] > 0, "well taken": re > 3, "profit up": h_(PU), "margin up": h_(MU_), "good money": h_(OA), "fund money": h_(FU), "often in news": h_(NEWT), "more news than usual": h_(NEWN), "cheap for sales": h_(CH_), "big": h_(SZ), "much research": h_(RS), "few new shares": h_(FS), "SPY above 200 days": M200[k] > 0, "recipe's best 25": bool(R25[k, m]), "on 2+ of our lists": VOT[k, m] >= 2, "wild": h_(WILD), "bet against": h_(SHO), "second jump": prev}))
ev = pd.DataFrame(ev); CLUE = list(ev.columns[ev.columns.get_loc("takeover") + 1:]); fwd = {}
for h in (63, 126, 252):
    ok = ev.q.values + h < N; e = np.minimum(ev.q.values + h, N - 1); ev[f"spy{h}"] = np.where(ok, np.exp(CL[e, ev.j] - CL[ev.q, ev.j] - LS[e] + LS[ev.q]) - 1, np.nan) * 100; mt = {}
    for k in set(ev.k): q = D[k]; mt[k] = np.mean(np.exp(CL[min(q + h, N - 1), COL[k][TT[k]]] - CL[q, COL[k][TT[k]]] - LS[min(q + h, N - 1)] + LS[q]) - 1) * 100
    ev[f"tech{h}"] = ev[f"spy{h}"] - ev.k.map(mt)
ev["late"] = ev.day >= "2019"; ev.drop(columns=["q", "k", "m", "j"]).round(1).to_csv("jumps_cases.csv", index=False); print("cases", len(ev), "takeovers out", ev.takeover.sum(), "e.g.", ev[ev.takeover].tail(6)[["who", "day"]].values.tolist()); E = ev[~ev.takeover].reset_index(drop=True); tm = lambda x: (lambda y: y.mean() / y.std() * len(y) ** .5 if len(y) > 2 else np.nan)(x[np.isfinite(x)])
show = lambda z: f"{len(z):4} | 6 months: SPY {z.spy126.mean():+5.1f} middle {z.spy126.median():+5.1f}, tech {z.tech126.mean():+5.1f}, ahead {np.mean(z.tech126.dropna() > 0):.0%} | 12 months: SPY {z.spy252.mean():+5.1f} middle {z.spy252.median():+5.1f}, tech {z.tech252.mean():+5.1f}, ahead {np.mean(z.tech252.dropna() > 0):.0%}, doubled {np.mean(z.spy252.dropna() > 100):.0%}"
print("STEP 1, each kind alone")
for kd in ("sales", "forecast", "both"):
    for l in (False, True): print(f"  {kd:9}{'2019-26' if l else '2012-18'}", show(E[E[kd] & (E.late == l)]))
C = {}
for k in CLUE: x = E[k].astype(float).values; C[k] = x == 1; C["NOT " + k] = x == 0
nm = list(C); lt = E.late.values; y0 = E.tech126.values; import itertools
def search(y, full_=False):
    out = []
    for kd in ("sales", "forecast", "both"):
        K = E[kd].values & np.isfinite(y)
        for cs in [()] + [(a,) for a in nm] + [(a, b) for a, b in itertools.combinations(nm, 2) if a.replace("NOT ", "") != b.replace("NOT ", "")]:
            m = K.copy()
            for a in cs: m &= C[a]
            o, w = m & ~lt, m & lt
            if o.sum() < 15 or w.sum() < 15: continue
            out.append((kd, " + ".join(cs) or "alone", o.sum(), y[o].mean(), tm(y[o]), w.sum(), y[w].mean(), tm(y[w])))
    return pd.DataFrame(out, columns=["kind", "clues", "n_old", "old", "t_old", "n_new", "new", "t_new"])
A = search(y0); A["low"] = A[["t_old", "t_new"]].min(axis=1); A.round(2).to_csv("jumps_pairs.csv", index=False); print("mixes", len(A)); fair = lambda A: (A.nlargest(10, "t_old").new.mean(), A.nlargest(10, "t_new").old.mean(), A.low.max() if "low" in A else A[["t_old", "t_new"]].min(axis=1).max()); print("FAIR: ten best of 2012-18, later: %+.1f | ten best of 2019-26, before: %+.1f | best weaker half (t) %.1f" % fair(A)); lk = []
for q in range(200): g = np.random.default_rng(q); y = y0.copy(); yr = E.day.str[:4].values; [y.__setitem__(np.flatnonzero(yr == a), g.permutation(y0[yr == a])) for a in set(yr)]; lk.append(fair(search(y))) if q < 40 else None
lk = np.array(lk); print("LUCK (40 deals): the same three, middle", np.median(lk, 0).round(1), "best 5%", np.quantile(lk, .95, 0).round(1)); print("ten best of 2012-18:\n", A.nlargest(10, "t_old").round(1).to_string(index=False)); print("best in the weaker half:\n", A.nlargest(15, "low").round(1).to_string(index=False))
print("STEP 2, single clues that help in both halves (average against tech, 6 months: with less without)"); HELP = {}
for kd in ("sales", "forecast", "both"):
    K = E[kd].values & np.isfinite(y0); h = []
    for a in nm: d = [y0[K & (lt == l) & C[a]].mean() - y0[K & (lt == l) & ~C[a]].mean() for l in (False, True)]; n_ = [int((K & (lt == l) & C[a]).sum()) for l in (False, True)]; h.append((min(d), a, *d, *n_))
    h = sorted([v for v in h if v[0] > 0 and min(v[4:]) >= 15], reverse=True); HELP[kd] = [v[1] for v in h[:3]]; print(" ", kd, [(v[1], round(v[2], 1), round(v[3], 1), v[4], v[5]) for v in h[:8]])
import pickle; pickle.dump(dict(E=E, HELP=HELP, REP=REP, C=C), open("/tmp/jumps.pkl", "wb"))
