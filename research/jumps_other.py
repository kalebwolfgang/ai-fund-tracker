"""FORECAST JUMPS OUTSIDE TECH (Kaleb said yes Dec 29, 2026, 5:40pm). PLAN SAVED TO GITHUB BEFORE THE TEXTS WERE ALL IN AND BEFORE ANY RUN.      python jumps_other.py read | test       saves ../data/labels/other_forecasts.csv, results: jumps_other.csv
WHO   data/labels/other.csv: every company outside tech, finance, real estate and utilities that was among the 100 biggest of these on any day since 2012; read: health, industry, everyday goods, shopping (energy, materials, media hardly ever forecast sales). A case counts only when the company is among the 100 THAT day, bought 5 trading days after the first close with the release, held 126 days.
WHAT IT EXPECTS   other_forecast.py reads an amount or a growth. An amount between 0.75 and 2.5 times the last full year is for the year, between 0.12 and 0.6 for the next quarter; anything else is thrown away as a misreading.
JUMPS
  Y  the year it forecasts means growth of 10% or more, at least 10 points above the growth of the last full year
  R  it raises its forecast for the same year by 5% or more (an amount) or by 4 points or more (a growth)
  Q  the quarter it forecasts means growth of 15% or more, at least 10 points above the quarter just reported (the rule that worked in tech)
  ANY  one of the three.      Takeovers out: total assets more than 60% above a year ago.
CLUES (8)  none | good money | above its 200-day average | ahead of SPY over 6 months | neighbors climbing | a third of its industry shows a jump of sales or margin | well taken (first day 3 points above SPY) | few new shares
TEST 1  the cases, 6 months: lead over SPY and over the average of the 100 that day, 2012-18 and 2019-26. By area.
TEST 2  every kind x clue with 15 cases a half: 5% a case, 6 at most, on top of K6 (which keeps its own jumps). And sharing: tech and outside jumps in one pot of 30%. FAIR: best of one half in the other.
TEST 3  the best: 100 random companies of the 100 on the same days, without its 5 best cases, without each year, lead in the quarters in which tech trails SPY by 2 or more (that is what we need it for).
A FIND = lead over the average of the 100 above 0 in both halves AND better than 95 of 100 random picks; USEFUL = K6 with it has a better score in both halves, worst 12 months not more than 1 deeper."""
import glob, json, sys
import numpy as np, pandas as pd
MODE9 = sys.argv[1]
if MODE9 == "read":
    from other_forecast import read as rd, re
    C = ["ticker", "accession", "form", "filed", "period", "feed_day", "items", "type", "description", "filename", "text"]; rows = [r for p in glob.glob("/tmp/feed_other/*.json") for r in json.load(open(p))]; d = pd.DataFrame(rows, columns=C); d = d[d.type.str.upper().str.startswith("EX-99") & (d.text.str.len() > 5000)].sort_values(["ticker", "filed", "type"]).drop_duplicates("accession"); d = d[d.text.str[:3000].str.contains(r"(?i)quarter|full[- ]year|fiscal|results")]; z = [rd(t[:60000]) for t in d.text]; d["amount"], d["growth"] = [a for a, b in z], [b for a, b in z]; d[["ticker", "accession", "filed", "amount", "growth"]].round(4).to_csv("../data/labels/other_forecasts.csv", index=False); print(len(d), "releases,", d.ticker.nunique(), "companies, with a forecast", int((d.amount.notna() | d.growth.notna()).sum())); sys.exit()
sys.argv = ["x", "none"]; SRCF = open("five_fixes.py").read(); exec(SRCF[:SRCF.index("print(\"SPY in the drops\"")]); rows = []; K6 = build(()); O = pd.read_csv("../data/labels/other.csv", dtype=str); FC = pd.read_csv("../data/labels/other_forecasts.csv"); num = pd.concat([pd.read_csv(p, dtype={"cik": str}) for p in sorted(glob.glob("../data/long/numbers_*.csv.xz"))]); num["end"] = num.end.astype(int); ck9 = np.array([str(q).lstrip("0") for q in meta["CIK"]]); AR = np.isin(np.array([sector(int(q)) for q in np.array(meta["SIC"])])[cj], ["XLV", "XLI", "XLE", "XLP", "XLY", "XLB", "VOX"]) & ON; O100 = pd.DataFrame(-np.where(AR, V_, np.nan)).rank(axis=1).values <= 100; WHERE["other"] = O100; ep = lambda s: (pd.Timestamp(s) - pd.Timestamp("2000-01-01")).days; ev = []; bad = 0
for t, z in FC.groupby("ticker"):
    c0 = O[O.ticker == t].ciks.iloc[0].split(); n = num[num.cik.str.lstrip("0").isin([q.lstrip("0") for q in c0])].sort_values(["end", "public"]).drop_duplicates(["end", "form"]); ks = n[n.form.str.startswith("10-K")].drop_duplicates("end"); qs = n.drop_duplicates("end").set_index("end"); js = np.flatnonzero(np.isin(ck9, [q.lstrip("0") for q in c0])); last = {}
    for r in z.sort_values("filed").itertuples():
        e = ep(r.filed); y = ks[(ks.end < e - 5) & (ks.end > e - 460)]; J = dict(Y=False, R=False, Q=False); imp = g0 = np.nan
        if len(y):
            y = y.iloc[-1]; base = y.revenue / 1e9; g0 = (y.revenue / y.revenue_ago - 1) * 100 if y.revenue_ago and y.revenue_ago > 0 else np.nan; ra = r.amount / base if base > 0 else np.nan
            if .75 <= ra <= 2.5: imp = (ra - 1) * 100
            elif r.growth == r.growth and -30 < r.growth < 100: imp = r.growth
            elif r.amount == r.amount and not .12 <= ra <= .6: bad += 1
            if imp == imp:
                J["Y"] = imp >= 10 and g0 == g0 and imp - g0 >= 10; k = (int(y.end), .75 <= ra <= 2.5)
                if k in last and e - last[k][1] < 330: J["R"] = (r.amount / last[k][0] >= 1.05) if k[1] else (imp - last[k][0] >= 4)
                last[k] = (r.amount if k[1] else imp, e)
            if .12 <= ra <= .6:
                cu = [q for q in qs.index if e - 100 < q < e - 5]
                if cu:
                    cu = max(cu); ya = [q for q in qs.index if abs(q - (cu - 274)) < 20]; gn = (qs.q_revenue[cu] / qs.q_revenue_ago[cu] - 1) * 100 if qs.q_revenue_ago[cu] and qs.q_revenue_ago[cu] > 0 else np.nan
                    if ya and qs.q_revenue[ya[0]] > 0: iq = (r.amount * 1e9 / qs.q_revenue[ya[0]] - 1) * 100; J["Q"] = 15 <= iq < 150 and gn == gn and iq - gn >= 10
        if not any(J.values()): continue
        q = int(np.searchsorted(DATES, r.filed, side="right")); i = int(np.searchsorted(D, q))
        if i >= len(D): continue
        m = [(j, a) for j in js for a in np.flatnonzero(COL[i] == j) if O100[i, a]]
        if not m: continue
        j, a = m[0]; tk = bool(ta[i, a] / taa[i, a] > 1.6) if taa[i, a] == taa[i, a] and taa[i, a] > 0 else False; ev.append(dict(who=t, day=r.filed, i=i, a=a, j=j, **J, ANY=True, implied=imp, before=g0, takeover=tk, taken=(np.expm1(CL[D[i], j] - CL[q - 1, j]) - np.expm1(LS[D[i]] - LS[q - 1])) * 100))
E9 = pd.DataFrame(ev); print("jumps", len(E9), "takeovers out", int(E9.takeover.sum()), "| amounts thrown away", bad); E9 = E9[~E9.takeover].reset_index(drop=True); E9.drop(columns=["i", "a", "j"]).round(1).to_csv("jumps_other_cases.csv", index=False); near_ = near(S); th = SH >= 1 / 3; CL9 = {"none": lambda r: True, "good money": lambda r: GM_[r.i, r.a], "above 200 days": lambda r: CLU["above 200 days"][r.i, r.a], "ahead of SPY": lambda r: CLU["ahead of SPY"][r.i, r.a], "neighbors climbing": lambda r: near_[r.i, r.a] > .5, "a third of its industry": lambda r: th[r.i, r.a], "well taken": lambda r: r.taken > 3, "few new shares": lambda r: rel_[r.i, r.a] > .5}; rel_ = 1 - rel("more shares than a year ago")
def pick(kd, cl):
    out, last = [], {}
    for r in E9[E9[kd]].itertuples():
        q = int(D[r.i]) + 5
        if q >= N - 2 or q - last.get(r.j, -999) <= 126 or not CL9[cl](r): continue
        last[r.j] = q; out.append((q, min(q + 126, N - 1), int(r.j), int(r.i)))
    return sorted(out)
qi = np.arange(0, NQ, 63); lg = lambda p: np.diff(np.log(np.asarray(p)[qi])) * 100; lag = (lg(xl) - lg(SP)) < -2; k6 = row(K6); say("K6", k6); ld6 = day("2019-01-01"); res, KP = [], {}; rb6 = np.r_[np.zeros(A0), r_(K6)]; SC4 = np.array([sector(int(q)) for q in np.array(meta["SIC"])])
for kd in ("Y", "R", "Q", "ANY"):
    for cl in CL9:
        L = pick(kd, cl); v = lead(L, "other"); l = np.array([x[0] >= ld6 for x in L]); f = np.isfinite(v[:, 0]) if len(L) else np.array([]); o_, n_ = (f & ~l, f & l) if len(L) else (np.array([0]), np.array([0]))
        if o_.sum() < 15 or n_.sum() < 15: res.append((kd, cl, int(o_.sum()), int(n_.sum())) + (np.nan,) * 13); continue
        p = plate([x[:3] for x in L], rb6)[0]; r = row(p); KP[kd, cl] = (L, p); res.append((kd, cl, int(o_.sum()), int(n_.sum()), v[o_, 0].mean(), v[o_, 1].mean(), v[n_, 0].mean(), v[n_, 1].mean(), np.mean(v[f, 1] > 0) * 100, np.median(v[f, 0]), r[0], r[1], r[4], r[5], r[8], r[9], r[10]))
o = pd.DataFrame(res, columns=["kind", "clue", "n_old", "n_new", "spy_old", "own_old", "spy_new", "own_new", "ahead", "middle_spy", "k6_old_points", "k6_old", "k6_new_points", "k6_new", "k6_points", "k6_score", "k6_worst"]); o.round(2).to_csv("jumps_other.csv", index=False); pd.set_option("display.width", 250); print("TEST 1, 2\n", o.round(1).to_string(index=False)); L = pick("ANY", "none"); v = lead(L, "other"); print("by area:", {str(s_): (int((SC4[[x[2] for x in L]] == s_).sum()), round(float(np.nanmean(v[SC4[[x[2] for x in L]] == s_, 1])), 1)) for s_ in set(SC4[[x[2] for x in L]])})
q = o.dropna(); ks_ = (q.k6_old > k6[1]) & (q.k6_new > k6[5]); print("better score than K6 in both halves:", int(ks_.sum()), "of", len(q), "| more points in both:", int(((q.k6_old_points > k6[0]) & (q.k6_new_points > k6[4])).sum())); [print(f"FAIR best {x}: {t.kind}, {t.clue} | other half {t[y]:.2f} (K6 {k6[5] if y == 'k6_new' else k6[1]:.2f})") for x, y in (("k6_old", "k6_new"), ("k6_new", "k6_old")) for t in [q.sort_values(x, ascending=False).iloc[0]]]
q = q.assign(low=np.minimum(q.k6_old - k6[1], q.k6_new - k6[5])).sort_values("low", ascending=False); print("K6 when tech trails:", round(float((lg(K6) - lg(SP))[lag].mean()), 1), "a quarter")
for t in q.head(3).itertuples():
    L, p = KP[t.kind, t.clue]; r = row(p); say(f"K6 + {t.kind}, {t.clue}", r); v = np.array([np.expm1(CL[e, j] - CL[z, j] - LS[e] + LS[z]) * 100 for z, e, j, i in L]); o_ = np.argsort(-v); w = lead(L, "other")[:, 1]; rl, rp = [], []
    for z in range(100): g = np.random.default_rng(z); X = [(x[0], x[1], int(g.choice(COL[x[3]][O100[x[3]]])), x[3]) for x in L]; rl.append(np.nanmean(lead(X, "other")[:, 1])); rp.append(row(plate([x[:3] for x in X], rb6)[0]))
    rp = np.array(rp); print("   tech trails:", round(float((lg(p) - lg(SP))[lag].mean()), 1), "| lead beats random", f"{np.mean(np.array(rl) < np.nanmean(w)):.0%}", "| plate beats random", [f"{np.mean(rp[:, i] < r[i]):.0%}" for i in (1, 5, 8, 9, 10)], "| best", [(str(SY[L[i][2]]), str(DATES[L[i][0]][:7]), round(float(v[i]))) for i in o_[:8]], "worst", [(str(SY[L[i][2]]), str(DATES[L[i][0]][:7]), round(float(v[i]))) for i in o_[-5:]]); say("   without its 5 best", row(plate([L[i][:3] for i in o_[5:]], rb6)[0])); print("   score without a year", {y: round(float(row(plate([x[:3] for x in L if DATES[x[0]][:4] != y], rb6)[0])[9]), 1) for y in sorted({DATES[x[0]][:4] for x in L})})
    b_ = together([T_, together([RB, VO[0]])]); say("   one pot of 30% with the tech jumps", row(plate([x[:3] for x in sorted(J0 + L)], np.r_[np.zeros(A0), r_(b_)])[0]))
