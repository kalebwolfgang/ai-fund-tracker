"""LOOKING BACK: could our data see memory chips coming? (Kaleb, Dec 29, 2026, 4:21pm.) Only looking, one case, no strategy.      python lookback_memory.py
For Micron, SanDisk, Western Digital, Seagate: price against SPY, and next to it what each bucket said at that time. All numbers as known that day."""
import sys, re
sys.argv = ["x"]; src = open("tech_numbers.py").read(); exec(src[:src.index("if MODE ==")] if "if MODE ==" in src else src); QT = quarters
NM = {"MU": "723125", "WDC": "106040", "STX": ("1137789", "1883586"), "SNDK": "2023554"}; meta = pd.read_pickle("/tmp/allin/meta.pkl"); DT = np.array(meta["DATES"]); R = np.load("/tmp/allin/R.npy", mmap_mode="r"); SY = np.array([str(q) for q in meta["SYM"]]); ck = np.array([str(q).lstrip("0") for q in meta["CIK"]]); S = np.log1p(meta["SPY"]); t0 = int(np.searchsorted(DT, "2024-01-01")); cols = {k: [j for j in np.flatnonzero(np.isin(ck, [v] if isinstance(v, str) else list(v))) if np.load('/tmp/allin/U.npy', mmap_mode='r')[-120:, j].any()] for k, v in NM.items()}; print({k: [SY[j] for j in v] for k, v in cols.items()})
me = pd.date_range("2024-06-30", "2026-11-30", freq="ME").strftime("%Y-%m-%d"); ix = [int(np.searchsorted(DT, d, side="right")) - 1 for d in me]; F = {}
def nf(b, n): return np.load(f"/tmp/lab_wide_features/{b}__{n}.npy", mmap_mode="r")
IX = np.load("/tmp/allin/ix.npy"); DAYS = np.load("/tmp/allin/days.npy"); U = np.load("/tmp/allin/U.npy", mmap_mode="r"); SIC = np.array(meta["SIC"])
def place(b, n, t, j):
    x = nf(b, n)[np.searchsorted(DAYS, t, side="right") - 1]; js = np.flatnonzero(U[t]); v = np.where(IX[js] >= 0, x[np.maximum(IX[js], 0)], np.nan); y = x[IX[j]] if IX[j] >= 0 else np.nan; return np.nan if not np.isfinite(y) else float(np.nanmean(v[np.isfinite(v)] < y))
W = {"sales speeding up": ("results", "sales speeding up"), "sales growth": ("results", "sales growth, quarter"), "profit up": ("results", "operating profit up, against assets"), "report well taken": ("results", "how the stock took its newest report"), "profit on assets": ("results", "operating profit on assets"), "gross margin": ("results", "gross margin"), "managers: owners up in a year": ("managers", "owners, up in a year"), "managers: raised less cut": ("managers", "raised less cut"), "FUNDS raised less cut": ("managers", "FUNDS raised less cut"), "news this month against usual": ("news", "named in the story, month against its usual"), "news year": ("news", "named in the story, year"), "insiders: buyers less sellers": ("insiders", "buyers less sellers, half year"), "bet against": ("against", "FINRA shorts, share of the company"), "above 200 days": ("prices", "above its 200 days")}
for k, js in cols.items():
    if not js: continue
    j = js[0]; P = np.cumsum(np.log1p(np.nan_to_num(R[:, j]))) - np.cumsum(S); out = {"times SPY since Jan 2025": [round(float(np.exp(P[t] - P[int(np.searchsorted(DT, "2025-01-02"))])), 2) for t in ix]}
    for n, (b, f) in W.items(): out[n] = [round(place(b, f, t, j) * 100) if place(b, f, t, j) == place(b, f, t, j) else None for t in ix]
    print("\n" + k + " (place among the 1,000 biggest, 100 = highest)\n" + pd.DataFrame(out, index=[d[2:7] for d in me]).T.to_string())
# when did our lists hold them, and what did each report say against what came after
import pickle
print("\nMICRON: every report, the company's own forecast, and what the stock did against SPY from the day after"); z = pd.read_csv("../data/labels/report_cards/MU.csv"); j = cols["MU"][0]; P = np.cumsum(np.log1p(np.nan_to_num(R[:, j]))) - np.cumsum(S)
for r in z[z.filed >= "2024-06"].itertuples(): t = int(np.searchsorted(DT, r.first_close)) + 1; print(f"  {r.filed} sales {r.growth:+.0f}%, forecast {r.promised_growth:+.0f}%, beat {r.beat:+.1f}% | next 3 months x{np.exp(P[min(t + 63, len(P) - 1)] - P[t]):.2f}, to the top of the next 12 months x{np.exp(P[t:t + 252].max() - P[t]):.2f}, to {DT[-1]} x{np.exp(P[-1] - P[t]):.2f}")
sys.argv = ["x", "none"]; SRC8 = open("repair.py").read(); exec(SRC8[:SRC8.index('tt = lambda size=ONE')]); RD = ready("tech"); L = {"recipe by script": (Q9["recipe by script"][0][0], 10), "climb": (Q9["third account"][0][0], 30), "research": (Q9["third account"][1][0], 30), **{"small " + k: (dish("tech", (k,), RD), 10) for k in "trend climb speeding profit research news talk".split()}}
for k in [q for q in NM if cols[q]]:
    j = cols[k][0]; print("\n" + k + ": first month on each list since July 2024, and how much of it was held")
    for n, (s_, m) in L.items(): x = np.where(np.isfinite(s_), s_, -9); rk_ = pd.DataFrame(-x).rank(axis=1, method="first").values; on = np.array([(rk_[i][COL[i] == j] <= m).any() and x[i][COL[i] == j].max(initial=-9) > -9 for i in range(len(D))]); d = DATES[D]; q = on & (d >= "2024-07-01"); print(f"   {n:18}", "2025-06 to 2026-11:", "".join("#" if on[(d >= a) & (d < b)].mean() > .5 else "." for a, b in zip(pd.date_range("2025-01-01", "2026-11-01", freq="MS").strftime("%Y-%m-%d"), pd.date_range("2025-02-01", "2026-12-01", freq="MS").strftime("%Y-%m-%d"))))
print("(each sign = a month, January 2025 to November 2026)")
# how special was Micron's December 2025? every tech company, every report since 2010
import glob; ck = np.array(CIK_); T9 = pd.read_csv(ROOT + "/data/labels/tech.csv", dtype=str).set_index("ticker").ciks; T9["META"], T9["AVGO"] = "1326801", "1730168 1441634"; CLX = np.cumsum(np.log1p(np.nan_to_num(R)), 0, dtype=np.float64); LSX = np.cumsum(np.log1p(SPY)); a = []
for f in sorted(glob.glob("../data/labels/report_cards/*.csv") + glob.glob("../data/labels/report_numbers/*.csv")):
    n = os.path.basename(f)[:-4]; z = pd.read_csv(f)
    if "promised_growth" not in z or n not in T9: continue
    js = [j for j in np.flatnonzero(np.isin(ck, [q.lstrip("0") for q in str(T9[n]).split()]))]; z = z.sort_values("filed"); ag = z.growth.shift(1)
    for r, g0 in zip(z.itertuples(), ag):
        if not (r.promised_growth >= 30 and r.promised_growth - r.growth >= 20 and r.first_close == r.first_close): continue
        t = int(np.searchsorted(DATES, r.first_close)) + 1; j = [j for j in js if t < N and U[min(t, N - 1), j]]
        if j: j = j[0]; v = lambda k: np.exp(CLX[min(t + k, N - 1), j] - CLX[t, j] - LSX[min(t + k, N - 1)] + LSX[t]) - 1; a.append((n, r.filed, r.growth, r.promised_growth, v(63) * 100, v(252) * 100, t + 252 < N))
a = pd.DataFrame(a, columns=["who", "filed", "growth", "forecast", "3 months", "12 months", "full"]); a = a.sort_values("filed"); f_ = a[a.full]; print("\nTAKE-OFF SIGNAL: forecast of +30% or more, at least 20 points above the growth just reported:", len(a), "times,", a.who.nunique(), "companies | next 3 months against SPY: middle", round(a["3 months"].median(), 1), "average", round(a["3 months"].mean(), 1), "ahead", f"{(a['3 months'] > 0).mean():.0%}", "| 12 months (", len(f_), "): middle", round(f_["12 months"].median(), 1), "average", round(f_["12 months"].mean(), 1), "ahead", f"{(f_['12 months'] > 0).mean():.0%}", "doubled", (f_["12 months"] > 100).sum()); print(a.round(0).tail(45).to_string(index=False)); a.round(1).to_csv("lookback_takeoffs.csv", index=False)
