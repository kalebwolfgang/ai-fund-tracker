exec(open("k8/base.py").read()); climb = [set(x) for x in BEST["Climb"]]; rg = np.random.default_rng(8)
def ser(path, col): z = pd.read_csv(path); z = z.drop_duplicates(z.columns[0], keep="last").set_index(z.columns[0])[col].astype(float); return z.reindex(sorted(set(z.index) | set(DATES))).ffill().reindex(DATES).values
VIX, V3M = ser("/tmp/mood/datasets_vix-daily.csv", "CLOSE"), ser("../data/outside/vix3m.csv", "close"); vl = pd.read_csv("/tmp/mood/datasets_vix-daily.csv").set_index("DATE").CLOSE.rolling(756, min_periods=250).rank(pct=True); VP = vl.reindex(sorted(set(vl.index) | set(DATES))).ffill().reindex(DATES).values
px = np.exp(LS); ma = pd.Series(px).rolling(200).mean().values; back = lambda x, k: x - np.r_[np.zeros(k), x[:-k]]; XK = np.cumsum(np.log1p(np.r_[np.zeros(A0), r_of(xl)])); fr = pd.read_csv("../data/outside/fed_rate.csv"); fr = fr.set_index(fr.columns[0])[fr.columns[1]].astype(float); FED = fr.reindex(sorted(set(fr.index) | set(DATES))).ffill().reindex(DATES).fillna(0).values
dayD = D; onD = lambda x: np.asarray(x)[D]; br = np.array([np.mean(ab[q][[j for j in COL[i] if j >= 0]]) for i, q in enumerate(D)]); sp6 = np.array([np.nanstd((CL[q] - CL[max(q - 126, 0)])[[j for j in COL[i] if j >= 0]]) for i, q in enumerate(D)]); spt = pd.Series(sp6).rolling(252, min_periods=80).rank(pct=True).values
nn = np.array([len(ok_list(d)) for d in range(nD_)]); EX = np.r_[np.zeros(A0), np.log(DDP) - np.log(K7P)]          # DD's own lead, day by day
ST = {"SPY above its 200-day line": onD(px > ma), "SPY up over 6 months": onD(back(LS, 126) > 0), "SPY within 5% of its high": onD(px > .95 * pd.Series(px).rolling(252).max().values), "VIX high": onD(VP > .8), "VIX low": onD(VP < .2), "VIX above 3-month VIX": onD(VIX > V3M), "tech ahead of SPY, 6 months": onD(back(XK, 126) > back(LS, 126)), "tech tens hot (25)": np.maximum(h_, hv_) > 25, "tech tens hot (15)": np.maximum(h_, hv_) > 15, "most stocks above their 200-day line": br > .5, "stocks far apart": spt > .67, "many agree (6+)": nn >= 6, "few agree (3 or less)": nn <= 3, "extras worked, last 3 months": onD(back(EX, 63) > 0), "extras worked, last 6 months": onD(back(EX, 126) > 0), "rates rose over 6 months": onD(back(FED, 126) > .1)}
def pre(rule, z=.05):
    """Everything about the extras of a rule, so that switching them on and off is quick."""
    q = []
    for f in OFF:
        ck = CHECK[f]; b = [rule(ROWD[t], t, f, {}) for t in ck]; w, x, at = np.zeros(N), np.zeros(N), np.full(N, 0); new, old, both = (np.zeros(len(ck)) for _ in range(3))
        for i, t in enumerate(ck):
            e = ck[i + 1] if i + 1 < len(ck) else N - 1; js = list(b[i]); at[t + 1:e + 1] = i
            if js: w[t + 1:e + 1] = z * len(js); x[t + 1:e + 1] = z * R[t + 1:e + 1][:, js].sum(1)
            p = set(b[i - 1]) if i else set(); new[i], old[i], both[i] = z * len(set(js) - p), z * len(p - set(js)), z * len(p & set(js))
        q.append((np.array([ROWD[t] for t in ck]), np.array(ck) + 1, w, x, at, new, old, both))
    return q
def switch(q, sc):
    """sc: how much of the extra (0, 1, 2) on each looked-at day"""
    w = x = 0; c = np.zeros(N)
    for dd_, ck, w_, x_, at, new, old, both in q:
        s_ = sc[dd_]; p_ = np.r_[0, s_[:-1]]; w = w + w_ * s_[at]; x = x + x_ * s_[at]; np.add.at(c, np.minimum(ck, N - 1), .003 * (new * s_ + old * p_ + both * np.abs(s_ - p_)))
    k = len(q); return np.cumprod(1 + (1 - w[A0:] / k) * K7R + x[A0:] / k - c[A0:] / k)
rules = {"DD": dd, "DD+Climb": lambda d, t, f, b: dict([(j, .05) for j in ok_list(d) if j in climb[d]][:8])}; rows = []
for nm, r in rules.items():
    q = pre(r); b0 = switch(q, np.ones(nD_)); tell(nm, b0); g0, r0 = gap(b0), row(b0)
    print("  state (share of days) | extras' worth in points a year while ON and OFF, 2012-18 and 2019-26"); l = np.diff(np.log(b0)) - np.diff(np.log(K7P)); half = np.arange(len(l)) < B1
    for n, s_ in ST.items():
        s_ = np.nan_to_num(np.asarray(s_, float)); day_ = s_[ROWD[np.arange(A0, N - 1)]] > 0; v = [252 * 100 * l[(day_ == on) & (half == h)].mean() for h in (True, False) for on in (True, False)]; print(f"  {n:38} {s_.mean():4.0%} | 12-18 on {v[0]:+5.1f} off {v[1]:+5.1f} | 19-26 on {v[2]:+5.1f} off {v[3]:+5.1f}", "<- same way twice" if (v[0] > v[1]) == (v[2] > v[3]) else "")
        for m, sc in (("only in it", s_), ("only outside", 1 - s_), ("double in it, none outside", 2 * s_), ("double outside, none in it", 2 * (1 - s_))):
            p = switch(q, sc); g = gap(p); w_ = row(p); rows.append(dict(base=nm, state=n, how=m, g1=g[0], g2=g[1], g=g[2], s1=w_[1], s2=w_[5], s=w_[9], w12=w_[10], ok=g[0] > g0[0] and g[1] > g0[1] and w_[1] >= r0[1] and w_[5] >= r0[5]))
o = pd.DataFrame(rows).round(2); print("\nversions", len(o), "better than their base in both halves, score too:", int(o.ok.sum())); print(o[o.ok].to_string()); print("best by score:"); print(o.sort_values("s").tail(12)[::-1].to_string())
for v in list(o[o.ok].itertuples()) or list(o.sort_values("s").tail(4).itertuples()):
    s_ = np.nan_to_num(np.asarray(ST[v.state], float)); q = pre(rules[v.base]); f_ = {"only in it": lambda z: z, "only outside": lambda z: 1 - z, "double in it, none outside": lambda z: 2 * z, "double outside, none in it": lambda z: 2 * (1 - z)}[v.how]; a = np.array([(lambda p: (gap(p)[2], row(p)[9]))(switch(q, f_(np.roll(s_, int(rg.integers(60, nD_ - 60)))))) for _ in range(200)]); print(f"luck: {v.base}, {v.state}, {v.how}: beats {np.mean(a[:, 0] < v.g):.0%} by points, {np.mean(a[:, 1] < v.s):.0%} by score", flush=True)
o.to_csv("k8/c.csv", index=False)
