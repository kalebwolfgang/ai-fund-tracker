exec(open("mood/base.py").read()); print("K7 rebuilt"); say("K7", row(K7C)); k0 = pd.read_csv("k7_curves.csv.xz").K7.values; print("same as saved, off by", np.abs(np.log(K7C) - np.log(k0)).max().round(4), "| cash a year now", round(CASHR[-1] * 25200, 2), "2015", round(CASHR[np.searchsorted(DT, "2015-06-01")] * 25200, 2))
lead, own = np.log(K7C) - np.log(SP), np.log(K7C)
F = {"VIX": VIX, "VIX place in 3 years": VP, "VIX / 3-month VIX": VIX / V3M, "VIX less real swings": VIX - RV, "VIX change 10 days": np.log(VIX) - np.r_[np.full(10, np.nan), np.log(VIX)[:-10]], "fear/greed": FG, "fear/greed change 10 days": FG - np.r_[np.full(10, np.nan), FG[:-10]]}
for k, x in F.items():
    x = x[A0:]
    for w in (21, 63):
        t = np.arange(NQ_ - w - 1); f = lambda p: p[t + 1 + w] - p[t + 1]; q = pd.qcut(pd.Series(x[t]), 5, labels=False, duplicates="drop").values; o = [f"{(f(lead)[q == g].mean() * 100 * 252 / w):+5.0f}/{(f(own)[q == g].mean() * 100 * 252 / w):+4.0f}" for g in range(5)]
        h = [[f(lead)[(q == g) & m].mean() * 100 * 252 / w for g in range(5)] for m in (t < X7, t >= X7)]
        print(f"{k:26} next {w:2} days, lead / own a year, low to high:", " ".join(o), "| lead 2012-18", " ".join(f"{z:+4.0f}" for z in h[0]), "| 2019-26", " ".join(f"{z:+4.0f}" for z in h[1]))
sg = signals(); print("\\nhow often on:", {k: f"{np.nan_to_num(v[A0:]).mean():.0%}" for k, v in sg.items()})
