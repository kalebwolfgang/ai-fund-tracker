"""Trying to break the visa team (Dec 28, 2026, 11pm). THIS LIST WAS SAVED TO GITHUB BEFORE ANY OF IT WAS RUN.       python break_visas.py       results: break_visas.csv
gov_fda.py visas: the 30 of the 1,000 biggest companies that ask for the most H-1B workers were ahead of SPY in both halves (+4.9, +6.8) and lifted the combo as a third team more than 98 of 100 random teams of companies with filings. "For the price" (workers / value) was close behind and also ahead without tech.
 0 THE HOLE. Fiscal 2019 was missing (file too wide). Filled first, both numbers run again.
 1 JUST BIG NAMES? Each company gets the number of another one of the same industry (13) and size (third inside it), 200 times. BROKEN if more than 5 of 100 do as well over all years. And against each stock's own industry ETF.
 2 SIZE in its place: the 30 biggest companies among those with filings.
 3 OLD. Filings 6, 12 and 24 months later than they are known.
 4 A FEW STOCKS. Without its 1, 5, 10 best stocks; without the 20 biggest; without tech; without the staffing companies (Infosys, Cognizant, Wipro, Accenture and others that rent the workers out); without 2020.
 5 TIMING. Seven start days one by one.
 6 NAMES. Only the strict matching (no "a first word like Amazon is enough"); one in five companies left out at random, 50 times.
 7 WITH THE REST. Next to climb and research, and with news and managers (the third account's rules): 2012-18, 2019-26, score, worst 12 months, against 200 random third teams of companies with filings. A STEP FORWARD = lifts the score of the third account's rules in both halves."""
import contextlib
import io
import os
import sys
sys.argv = [sys.argv[0], "visas"]
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gov_fda.py")).read())
    KEEP_ = dict(f); MATCH, NAMES_D = dict(m), d.copy()
    from own_etf import *
rows = []; WK, FP = KEEP_["workers"], KEEP_["workers for the price"]; T3 = (("2012-01-03", "2019-01-01"), ("2019-01-01", "2027-01-01"), ("2012-01-03", "2027-01-01")); w12 = lambda p: (lambda l: (l[252:] - l[:-252]).min() * 100)(np.log(p) - np.log(SP)); wn = lambda p: sum((p[j] / p[i]) > (SP[j] / SP[i]) for y in range(2012, 2027) for i, j in [(max(day(f"{y}-01-01") - 1 - A0, 0), min(day(f"{y + 1}-01-01") - 1 - A0, len(p) - 1))])


def tell(n, p):
    g = g6(p, SP); rows.append((n, *g, wn(p), w12(p))); print(f"{n:58} {line(g)} | won {wn(p)} | worst {w12(p):+.0f}", flush=True)


cov = NAMES_D[NAMES_D.who.isin(MATCH)].groupby(NAMES_D.month.str[:4]).workers.sum(); print("0 workers matched", cov.astype(int).to_dict())
for n, x in (("workers", WK), ("for the price", FP)):
    p = team(x); tell("0 " + n, p); print("     against own ETFs", line(g6(p, etf_team(x)))); IA = np.where(np.isin(SIC[cj], (35, 36, 73)), 12, G2[np.minimum(SIC, 99)][cj]); vr = np.full(COL.shape, np.nan); ok = np.isfinite(x)
    for g in range(13):
        vr = np.where(ok & (IA == g), pd.DataFrame(np.where(ok & (IA == g), V_, np.nan)).rank(axis=1, pct=True).values, vr)
    grp = np.where(ok, IA * 10 + np.minimum((np.nan_to_num(vr) * 3).astype(int), 2), -1); q = []
    for sd in range(200):
        key = np.random.default_rng(sd).random(M); y = np.full(x.shape, np.nan, np.float32)
        for i in range(len(D)):
            z = np.where(ok[i])[0]; a = z[np.lexsort((COL[i, z], grp[i, z]))]; b = z[np.lexsort((key[COL[i, z]], grp[i, z]))]; y[i, a] = x[i, b]
        q.append(g6(team(y), SP))
    q = np.array(q); r = g6(p, SP); print(f"1   swapped inside industry and size: 2012-18 {np.median(q[:, 0]):+.1f}, beats {np.mean(q[:, 0] < r[0]):.0%} | 2019-26 {np.median(q[:, 2]):+.1f}, beats {np.mean(q[:, 2] < r[2]):.0%} | all {np.median(q[:, 4]):+.1f} (best 5% {np.quantile(q[:, 4], .95):+.1f}), beats {np.mean(q[:, 4] < r[4]):.0%}, score beats {np.mean(q[:, 5] < r[5]):.0%}")
tell("2 the biggest companies with filings", team(np.where(np.isfinite(WK), V_, np.nan)))
STAFF = {"INFY", "CTSH", "WIT", "ACN", "SYNT", "MHH", "IGTE", "VRTU", "EPAM", "KFRC", "SAPE", "CSC", "DXC", "IBM", "GLOB", "EXLS", "G", "WNS"}; sy = np.array([str(s).upper() for s in meta["SYM"]])
for n, num in (("workers", lambda k: back(G["workers"], 252, k)), ("for the price", lambda k: back(G["workers"], 252, k) / V_)):
    for k, w in ((126, "6"), (252, "12"), (504, "24")):
        tell(f"3 {n}, {w} months late", team(pct(np.where((back(G["cases"], 252, k) >= 10) & ON, num(k), np.nan))))
    x = WK if n == "workers" else FP; s = np.where(np.isfinite(x), x, -9); o = np.argsort(-s, 1)[:, :30]; gain = np.zeros(M)
    for i in range(0, len(D) - 7, 7):
        j = COL[i, o[i]]; e = D[min(i + 7, len(D) - 1)]; gain[j] += np.log(np.prod(1 + R0[D[i] + 1:e + 1, j], 0) / np.prod(1 + SPY0[D[i] + 1:e + 1]))
    top = np.argsort(-gain); print("     its best stocks:", [meta["SYM"][j] for j in top[:10]])
    for k in (1, 5, 10):
        tell(f"4 {n}, without its {k} best stocks", team(np.where(np.isin(COL, top[:k]), np.nan, x)))
    big = pd.DataFrame(-V_).rank(axis=1).values; tell(f"4 {n}, without the 20 biggest", team(np.where(big <= 20, np.nan, x))); tell(f"4 {n}, without tech", team(np.where(te, np.nan, x))); tell(f"4 {n}, without staffing companies", team(np.where(np.isin(sy[cj], list(STAFF)), np.nan, x)))
    p = team(x); y20 = np.array([z[:4] == "2020" for z in DATES[A0:]]); tell(f"4 {n}, SPY held in 2020", np.cumprod(np.r_[1, np.where(y20[1:len(p)], SP[1:] / SP[:-1], p[1:] / p[:-1])])); fl = []
    for z in OFF:
        all_in.OFF = [z]; fl.append(g6(all_in.team(x), SP))
    all_in.OFF = OFF; fl = np.array(fl); print(f"5   start days one by one: all years {fl[:, 4].min():+.1f} to {fl[:, 4].max():+.1f}, 2019-26 {fl[:, 2].min():+.1f} to {fl[:, 2].max():+.1f}")
    l5 = np.array([g6(team(np.where(np.random.default_rng(i).random(M)[cj] < .2, np.nan, x)), SP) for i in range(50)]); print(f"6   one in five left out: all years {np.quantile(l5[:, 4], .05):+.1f} to {np.quantile(l5[:, 4], .95):+.1f}, ahead in both halves {np.mean((l5[:, 0] > 0) & (l5[:, 2] > 0)):.0%}")
sm = match(NAMES_D.who.unique()); d2 = NAMES_D[NAMES_D.who.isin(sm)]; t2 = pd.Series((pd.PeriodIndex(d2.month, freq="M").asfreq("Q").end_time + pd.Timedelta(days=75)).strftime("%Y-%m-%d"), index=d2.index); a, b = spread(d2, sm, t2, d2.workers.values), spread(d2, sm, t2, d2.cases.values); k_ = (back(b, 252) >= 10) & ON
tell("6 workers, strict names only", team(pct(np.where(k_, back(a, 252), np.nan)))); tell("6 for the price, strict names only", team(pct(np.where(k_, back(a, 252) / V_, np.nan))))
hp_ = lambda x: np.where(ON & (aw > .2), pct(x) + .25 * Hn, np.nan); P0, H0 = [team(S), team(RS)], [team(hp_(S)), team(hp_(RS))]; tell("7 combo", together(P0)); tell("7 third account's rules", together(H0))
for n, x in (("workers", WK), ("for the price", FP)):
    tell(f"7 combo + {n}", together(P0 + [team(x)])); tell(f"7 third account's rules + {n} (plain)", together(H0 + [team(x)])); tell(f"7 third account's rules + {n} (with helpers)", together(H0 + [team(hp_(x))]))
q = np.array([g6(together(H0 + [team(np.where(np.isfinite(WK), np.random.default_rng(i).random(M)[cj], np.nan))]), SP) for i in range(200)]); print("7   third account's rules + random company with filings: score 2012-18 %.1f (best 5%% %.1f), 2019-26 %.1f (%.1f), all %.1f (%.1f)" % tuple(v for k in (1, 3, 5) for v in (np.median(q[:, k]), np.quantile(q[:, k], .95))))
print("alike, by quarter:", {a: round(link(x, y), 2) for a, x, y in (("workers-climb", team(WK), ST), ("workers-research", team(WK), RT), ("price-climb", team(FP), ST), ("price-research", team(FP), RT))}); i = len(D) - 1; print("today:", [meta["SYM"][j] for j in COL[i][np.argsort(-np.nan_to_num(WK[i], nan=-1))[:30]]], "| for the price:", [meta["SYM"][j] for j in COL[i][np.argsort(-np.nan_to_num(FP[i], nan=-1))[:30]]])
pd.DataFrame(rows, columns=["name", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv(os.path.join(HERE_, "break_visas.csv"), index=False)
