"""MARGIN JUMPS, SALES JUMPS, FORECASTS, AND WAITING FOR THE GROUP (Kaleb, Dec 29, 2026, 4:49pm). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python jumps.py, neighbors.py   first;   python margins.py       results: margins_cases.csv, margins_plate.csv
Kaleb: a business that made 18% and suddenly makes 50% is something to look for; add it to forecasts and real sales; and wait until a chunk of the group (memory, chips, software) shows it instead of buying the first signal.
STATES of a company, from its newest quarter in the SEC's numbers (all 1,000 biggest companies; known when public, good for 126 trading days, takeovers out: assets up more than 60% in a year):
  S   sales growth at least 10 points above the quarter before, and 15% or more
  M   operating margin at least 5 points above the same quarter a year ago, and 10% or more now       MM  at least 15 points above, and 20% or more now
  F   its own forecast means growth at least 10 points above what it just had (only tech companies whose reports we read)
  G   it forecasts a gross margin at least 4 points above its forecast of the quarter before (margin_forecast.py; rare, 49 companies give one; added Dec 29, 5:45pm, after the first run was thrown out)
KINDS (8)    S | M | MM | S+M | F | F+M | S+MM | G
  SECOND RUN: the first one had cut industry codes (everything counted as one area) and a reader that missed Micron's forecasts. Thrown out; same plan.
GROUP (5)    no waiting | at least 2 of its 8 neighbors show S, M or F too | at least 4 of 8 | at least a third of the companies with its 3 SIC digits (4 or more) | ALONE: none of the neighbors (to compare)
  Bought on the first look where the company's own state AND the group's hold; 5 trading days later; held 126 trading days; not again within them.
CLUES (5)    none | makes good money | above its 200-day average | ahead of SPY over 6 months | on 2 or more of our lists (tech) or neighbors climbing (outside tech)
WHERE (2)    the 100 biggest tech companies of that day | everything outside tech
TEST 1  the cases: lead over SPY and over the average company of the same place on the same days, both halves. Does waiting beat not waiting for the same kind? Does the margin add to sales and forecast?
TEST 2  every mix with 15 or more cases in each half, 5% a case, 6 at most, inside K5 and inside K6 (K5 + forecast jumps at good companies, +12.4, 5.3, 10 behind). FAIR: best score of one half looked at in the other. How many are better in both halves?
TEST 3  the best honest one: random companies of the same place on the same days (100), without its 5 best cases, without each year.
KEPT = better score than K6 in both halves, worst 12 months no more than 1 deeper, beats 95 of 100 random ones."""
import pickle, sys
SRC5 = open("jumps2.py").read(); exec(SRC5[:SRC5.index("rows = []; P = {}")]); SY = np.array([str(q) for q in meta["SYM"]]); import swarm_bench as sb; big_ = np.load("/tmp/lab_v1_numbers.npy", mmap_mode="r"); IT = lambda n: np.where(ON, np.stack([big_[sb.ITEMS.index(n)][q][cj[i]] for i, q in enumerate(D)]), np.nan)
o9 = open("own_etf.py").read(); SECJ = np.array([sector(int(q)) for q in np.array(meta['SIC'])])[cj]; REST = ON & (SECJ != "XLK"); rv, rva, rb0, rba, oi, oia, ta, taa = (IT(n) for n in ("q_revenue", "q_revenue_ago", "q_revenue_before", "q_revenue_before_ago", "q_operating_income", "q_operating_income_ago", "total_assets", "total_assets_ago")); pos = lambda x: np.where(x > 0, x, np.nan)
G1, G0 = (rv / pos(rva) - 1) * 100, (rb0 / pos(rba) - 1) * 100; M1, M0 = oi / pos(rv) * 100, oia / pos(rva) * 100; age = IT("q_revenue") * 0; SINCE = np.where(ON, np.stack([np.load(F_[("results", "days since its newest report")], mmap_mode="r")[MONTH_[i]][np.maximum(IX[cj[i]], 0)] for i in range(len(D))]), np.nan)
OKT = ~(ta / pos(taa) > 1.6); ok_ = OKT & ON; SS = ok_ & (G1 - G0 >= 10) & (G1 >= 15); MS = ok_ & (M1 - M0 >= 5) & (M1 >= 10) & (M1 < 100); MM = ok_ & (M1 - M0 >= 15) & (M1 >= 20) & (M1 < 100)
# a state lasts 126 trading days from the day its quarter became known
def fresh(st, key):
    out = np.zeros_like(st); born = {}
    for i, q in enumerate(D):
        for m in np.flatnonzero(st[i]): k = (COL[i, m], float(key[i, m])); b_ = born.setdefault(k, q); out[i, m] = q - b_ <= 126
    return out
SS, MS, MM = fresh(SS, rv), fresh(MS, rv), fresh(MM, rv); FS_ = np.zeros_like(SS); T9 = E[E.forecast.values.astype(bool)]
for r in T9.itertuples():
    t_, slow = REP[r.who]; e = min(int(r.q) + 126, t_[r.i + 1] if r.i + 1 < len(t_) else N)
    for i in range(int(r.k), len(D)):
        if D[i] > e: break
        FS_[i][COL[i] == r.j] = True
MG = pd.read_csv("../data/labels/margin_forecasts.csv"); MG["step"] = MG.groupby("ticker").margin.diff(); GS_ = np.zeros_like(SS); MGC = []
for r in MG[MG.step >= 4].itertuples():
    if r.ticker not in REP or r.filed < "2012": continue
    t_, _ = REP[r.ticker]; a_ = int(np.searchsorted(DATES, r.filed)); later = [t for t in t_ if t > a_ + 5]; e = min(a_ + 126, later[0] if later else N); i0 = int(np.searchsorted(D, a_ + 1)); js_ = set(E[E.who == r.ticker].j) or set(np.flatnonzero(SY == r.ticker))
    for i in range(i0, len(D)):
        if D[i] > e: break
        GS_[i] |= np.isin(COL[i], list(js_))
GS_ &= ON; FS_ &= ON; ANY = SS | MS | FS_; nb = lambda x: np.where(NB >= 0, np.take_along_axis(x, np.maximum(NB, 0).reshape(len(D), -1), 1).reshape(NB.shape), False).sum(2); NN = nb(ANY); S3 = (np.array(meta['SIC']) // 10)[cj]; SH = np.zeros(ON.shape)
for i in range(len(D)):
    k = S3[i][ON[i]]; a = ANY[i][ON[i]]; u, inv = np.unique(k, return_inverse=True); n = np.bincount(inv); z = np.bincount(inv, a) ; SH[i][ON[i]] = np.where(n[inv] >= 4, z[inv] / n[inv], 0)
KIND = {"S": SS, "M": MS, "MM": MM, "S+M": SS & MS, "F": FS_, "F+M": FS_ & MS, "S+MM": SS & MM, "G": GS_}; GROUP = {"no waiting": ON, "2 of 8 neighbors": NN >= 2, "4 of 8 neighbors": NN >= 4, "third of its industry": SH >= 1 / 3, "ALONE": NN == 0}; L2 = np.stack([CL[q] - CL[q - 199:q + 1].mean(0) for q in D]); CLU = {"none": ON, "good money": rel("operating profit on assets") > .5, "above 200 days": np.take_along_axis(L2, cj, 1) > 0, "ahead of SPY": np.take_along_axis(UP, cj, 1) > 0, "lists or neighbors climbing": np.where(TT, vv_ >= 2, near(S) > .5)}; WHERE = {"tech": TT, "rest": REST}


def cases(st, late=5, hold=126):
    out, last = [], {}
    for i, q in enumerate(D):
        for m in np.flatnonzero(st[i]):
            j = int(COL[i, m])
            if q - last.get(j, -999) > hold and q + late < N - 2: last[j] = q; out.append((int(q) + late, min(int(q) + late + hold, N - 1), j, i))
    return out


AVG = {}
def lead(L, w, h=126):
    a = []
    for q, e, j, i in L:
        if q + h >= N: a.append((np.nan, np.nan)); continue
        if (w, q) not in AVG: js = COL[i][WHERE[w][i]]; AVG[w, q] = np.mean(np.expm1(CL[q + h, js] - CL[q, js] - LS[q + h] + LS[q])) * 100
        v = np.expm1(CL[q + h, j] - CL[q, j] - LS[q + h] + LS[q]) * 100; a.append((v, v - AVG[w, q]))
    return np.array(a).reshape(-1, 2)


if __name__ == "__main__":
    OA_ = rel("operating profit on assets"); vA = np.array([OA_[k, m] for k, m in zip(E.k, E.m)]); itt = np.array([bool(TT[k, m]) for k, m in zip(E.k, E.m)]); LA = [(int(r.q) + 5, min(int(r.q) + 131, N - 1), int(r.j)) for r in E[E.forecast.values.astype(bool) & itt & (vA > .5)].itertuples() if r.q + 5 < N - 2]; K6 = plate(LA)[0]; rows = []; b5, b6 = note("K5", K5), note("K6", K6); print("states on a usual day, tech / rest:", {k: (round(float((x & TT).sum(1).mean()), 1), round(float((x & REST).sum(1).mean()), 1)) for k, x in KIND.items()}, "| 2+ neighbors", f"{(NN >= 2)[ON].mean():.0%}", "4+", f"{(NN >= 4)[ON].mean():.0%}", "third of industry", f"{(SH >= 1 / 3)[ON].mean():.0%}"); ld6 = day("2019-01-01"); res, keep = [], {}
    for w, W_ in WHERE.items():
        for k, K in KIND.items():
            for g, G_ in GROUP.items():
                for cn, C_ in CLU.items():
                    L = cases(W_ & K & G_ & C_)
                    if not L: continue
                    v = lead(L, w); l = np.array([x[0] >= ld6 for x in L]); f = np.isfinite(v[:, 0]); o_, n_ = f & ~l, f & l
                    if o_.sum() < 15 or n_.sum() < 15: res.append((w, k, g, cn, o_.sum(), n_.sum()) + (np.nan,) * 14); continue
                    p5, p6 = plate([x[:3] for x in L])[0], plate([x[:3] for x in L], np.r_[np.zeros(A0), r_(K6)])[0]; r5, r6 = row(p5), row(p6); keep[w, k, g, cn] = (L, p6); res.append((w, k, g, cn, o_.sum(), n_.sum(), v[o_, 0].mean(), v[o_, 1].mean(), v[n_, 0].mean(), v[n_, 1].mean(), np.mean(v[f, 1] > 0) * 100, np.median(v[f, 1]), r5[1], r5[5], r6[0], r6[1], r6[4], r6[5], r6[9], r6[10]))
    o = pd.DataFrame(res, columns=["where", "kind", "group", "clue", "n_old", "n_new", "spy_old", "own_old", "spy_new", "own_new", "ahead", "middle", "k5_old", "k5_new", "k6_old_points", "k6_old", "k6_new_points", "k6_new", "k6_all", "k6_worst"]); o.round(2).to_csv("margins_plate.csv", index=False); pd.set_option("display.width", 260); pd.set_option("display.max_rows", 400)
    print("TEST 1, no clue (lead over SPY and over the average of its place, next 6 months)\n", o[o.clue == "none"][["where", "kind", "group", "n_old", "n_new", "spy_old", "own_old", "spy_new", "own_new", "ahead", "middle", "k6_old", "k6_new", "k6_all", "k6_worst"]].round(1).to_string(index=False))
    q = o.dropna(); print("\nwaiting against not waiting, same place, kind and clue (lead over its place):"); z = q.merge(q[q.group == "no waiting"][["where", "kind", "clue", "own_old", "own_new"]], on=["where", "kind", "clue"], suffixes=("", "_0"))
    for (w, g), a in z[z.group != "no waiting"].groupby(["where", "group"]): print(f"   {w:5} {g:22} {len(a):3} mixes: 2012-18 {(a.own_old - a.own_old_0).mean():+.1f}, 2019-26 {(a.own_new - a.own_new_0).mean():+.1f}; better in both {np.mean((a.own_old > a.own_old_0) & (a.own_new > a.own_new_0)):.0%}")
    print("best by the weaker half (lead over its place):\n", q.assign(low=q[["own_old", "own_new"]].min(axis=1)).nlargest(14, "low").drop(columns=["low", "k5_old", "k5_new"]).round(1).to_string(index=False))
    print("\nTEST 2: mixes", len(q), "| inside K6 better score in both halves", int(((q.k6_old > b6[1]) & (q.k6_new > b6[5])).sum()), "| inside K5", int(((q.k5_old > b5[1]) & (q.k5_new > b5[5])).sum()))
    for w in WHERE:
        a = q[q["where"] == w]
        for x, y in (("k6_old", "k6_new"), ("k6_new", "k6_old")): t = a.sort_values(x, ascending=False).iloc[0]; print(f"   FAIR {w}, chosen on {x}: {t.kind}, {t.group}, {t.clue} | other half {t[y]:.2f} (K6 {b6[5] if y == 'k6_new' else b6[1]:.2f})")
    k = q[(q.k6_old > b6[1]) & (q.k6_new > b6[5]) & (q.k6_worst >= b6[10] - 1)]; k = k.assign(low=np.minimum(k.k6_old - b6[1], k.k6_new - b6[5])).sort_values("low", ascending=False); print(k.drop(columns=["low"]).head(12).round(2).to_string(index=False)); rb6 = np.r_[np.zeros(A0), r_(K6)]
    print("\nTEST 3")
    for t in k.head(3).itertuples():
        L, p = keep[t.where, t.kind, t.group, t.clue]; r = note(f"K6 + {t.where}: {t.kind}, {t.group}, {t.clue}", p); a = np.array([row(plate([(x[0], x[1], int(np.random.default_rng(1000 * z + n_).choice(COL[x[3]][WHERE[t.where][x[3]]]))) for n_, x in enumerate(L)], rb6)[0]) for z in range(100)]); v = np.array([np.expm1(CL[e, j] - CL[q_, j] - LS[e] + LS[q_]) * 100 for q_, e, j, i in L]); o_ = np.argsort(-v); print("   beats random", [f"{np.mean(a[:, i] < r[i]):.0%}" for i in (1, 5, 8, 9, 10)], "| best", [(SY[L[i][2]], DATES[L[i][0]][:7], round(v[i])) for i in o_[:8]], "worst", [(SY[L[i][2]], DATES[L[i][0]][:7], round(v[i])) for i in o_[-5:]]); note("   without its 5 best", plate([L[i][:3] for i in o_[5:]], rb6)[0]); print("   score without the cases of a year:", {y: round(row(plate([x[:3] for x in L if DATES[x[0]][:4] != y], rb6)[0])[9], 2) for y in sorted({DATES[x[0]][:4] for x in L})})
    print("\nMEMORY: first day of each state and of the group, since 2024-06")
    for w in ("MU", "WDC", "STX", "SNDK"):
        out = []
        for nm, x in (("S", SS), ("M", MS), ("MM", MM), ("F", FS_), ("2 neighbors", NN >= 2), ("4 neighbors", NN >= 4), ("industry third", SH >= 1 / 3)):
            h = [DATES[D[i]] for i in range(len(D)) if DATES[D[i]] >= "2025-01" and any(x[i, m] for m in np.flatnonzero(SY[cj[i]] == w) if ON[i, m])]; out.append(f"{nm} {h[0] if h else '-'} ({len(h)} looks)")
        print("  ", w, " | ".join(out))
