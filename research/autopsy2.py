"""AUTOPSY, rounds 2 and 3 (see autopsy.py, run that first).      python autopsy2.py       results: autopsy_traits.csv
Fourteen things known on the day a stock is held for the next month; the top third of our own stocks of that day against the bottom third. Money lost or won against SPY in the next month, per cent. Falls = months that begin inside a fall of 10 or more (autopsy.py); other = the rest."""
import pickle, sys
sys.argv = [sys.argv[0], "none"]; K9 = open("kitchen.py").read(); exec(K9[:K9.index('if STEP_ == "valves":')]); Q9 = pickle.load(open("/tmp/autopsy.pkl", "rb")); CL = np.cumsum(np.log1p(np.nan_to_num(R)), 0, dtype=np.float64); LS = np.cumsum(np.log1p(SPY)); etf = np.load("/tmp/etf_curves.npz")["XLK"]; LX = np.zeros(N); LX[A0:] = np.log(etf); S3 = np.array(meta['SIC']) // 10; S2 = np.array(meta['SIC']) // 100
fr = lambda n: feature(np.load(F_[n], mmap_mode="r")); EX = {"loved by news": fr(("news", "named in the story, year")), "just reported (days since)": fr(("results", "days since its newest report")), "bet against": fr(("against", "FINRA shorts, share of the company")), "expensive (price for sales)": 1 - fr(("results", "sales against price")), "makes money": fr(("results", "operating profit on assets")), "debt": fr(("results", "debt on assets")), "sales growing": fr(("results", "sales growth, year")), "big": pct(V_)}
def traits(h):
    a, j, r = h.a.values.astype(int), h.j.values.astype(int), h.r.values.astype(int); k_ = {}; pos = {}
    ex = lambda n: (CL[a, j] - CL[a - n, j] - LS[a] + LS[a - n]) * 100
    pr = CL[:, np.unique(j)]; jj = np.searchsorted(np.unique(j), j); av = pd.DataFrame(pr).rolling(200).mean().values; mx = pd.DataFrame(pr).rolling(126).max().values; sd = pd.DataFrame(np.diff(pr, axis=0, prepend=pr[:1])).rolling(63).std().values
    k_["far above its 200-day line"] = (pr[a, jj] - av[a, jj]) * 100; k_["up most in 6 months"] = ex(126); k_["up most in 1 month"] = ex(21); k_["wild (daily swings)"] = sd[a, jj] * 1587; k_["below its 6-month high"] = (mx[a, jj] - pr[a, jj]) * 100; k_["held long"] = h.held.values.astype(float)
    col = {}
    for n, x in EX.items():
        z = np.full(len(h), np.nan)
        for i in np.unique(r): m = r == i; p = np.searchsorted(COL[i][ON[i]], j[m]); z[m] = x[i, p]
        k_[n] = z
    return pd.DataFrame(k_)
rows, port = [], []
for k, (h, p, d) in Q9["H"].items():
    a, e, j = (h[q].values.astype(int) for q in "aej"); h = h.assign(ex=(CL[e, j] - CL[a, j] - LS[e] + LS[a]) * 100, s3=S3[j]); X = traits(h); fall = np.zeros(N, bool)
    for _, x, y in Q9["FALLS"][k]: fall[x:y] = True
    h["fall"] = fall[a]; h["late"] = DATES[a] >= "2019-01-01"; g = h.groupby(["a", "team"]); X["many of its kind held"] = h.groupby(["a", "team", "s3"]).j.transform("size").values
    for n in X:
        q = X[n].groupby([h.a, h.team]).rank(pct=True, method="average"); top, bot = q > .667, q <= .333; o = [k, n]
        for f in (True, False, None):
            for l in (False, True, None): m = (h.fall == f if f is not None else True) & (h.late == l if l is not None else True); o += [h.ex[m & top].mean() - h.ex[m & bot].mean()]
        lo = h.ex < -15; o += [lo[top].mean() * 100, lo[bot].mean() * 100, (h.ex > 15)[top].mean() * 100, (h.ex > 15)[bot].mean() * 100, h.ex[top].mean(), h.ex[bot].mean()]; rows.append(o)
    # round 3: the account as a whole, on every start day
    if k in ("third account", "recipe", "recipe by script"):
        l = np.log(p) - np.log(SP); RX = R - SPY[:, None]
        for a_, z in h[h.team == 0].groupby("a"):
            js = z.j.values.astype(int); y = RX[a_ - 62:a_ + 1][:, js]; cc = np.corrcoef(y.T); al = (cc.sum() - len(js)) / (len(js) * (len(js) - 1)); t_ = a_ - A0
            if t_ < 126: continue
            nx = (l[min(t_ + 63, len(l) - 1)] - l[t_]) * 100 if t_ + 63 < len(l) else np.nan; port.append((k, a_, al, pd.Series(S3[js]).value_counts().iloc[0] / len(js), (l[t_] - l[t_ - 126]) * 100, float(np.nanmean((CL[a_, js] - CL[a_ - 126, js] - LS[a_] + LS[a_ - 126]) * 100)), float(y.mean(1).std() * 1587), nx, DATES[a_] >= "2019-01-01"))
c = ["strategy", "trait"] + [f"{f} {l}" for f in ("fall", "other", "all") for l in ("old", "new", "both")] + ["lost 15+ top", "lost 15+ bottom", "won 15+ top", "won 15+ bottom", "top", "bottom"]; o = pd.DataFrame(rows, columns=c); o.round(2).to_csv("autopsy_traits.csv", index=False); pd.set_option("display.width", 260)
for k in o.strategy.unique(): print("\n" + k + "  (top third less bottom third, per cent in the next month)\n" + o[o.strategy == k].drop(columns="strategy").set_index("trait")[c[2:]].round(1).to_string())
P = pd.DataFrame(port, columns=["strategy", "a", "alike", "one industry", "account up 6m", "stocks up 6m", "swing", "next", "late"]); print("\nROUND 3: next 3 months of the account by fifths (lowest to highest) of")
for k in P.strategy.unique():
    for n in ("alike", "one industry", "account up 6m", "stocks up 6m", "swing"):
        for l in (False, True): z = P[(P.strategy == k) & (P.late == l)].dropna(); q = pd.cut(z[n].rank(pct=True), 5, labels=False); print(f"  {k:17} {n:14} {'2019-26' if l else '2012-18'}", " ".join(f"{z.next[q == i].mean():+5.1f}" for i in range(5)), "| worst tenth", " ".join(f"{z.next[q == i].quantile(.1):+4.0f}" for i in range(5)), "| from", " ".join(f"{z[n][q == i].min():.2f}" for i in range(5)))
