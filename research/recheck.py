"""The research team and the two-team combo again, after the company values were put right (Dec 28, 2026).     python recheck.py        results: recheck.csv"""
from lab import *
T, V = table(), value()
P = np.cumsum(LR, 0, dtype=np.float64); S_ = np.cumsum(np.log1p(SPY))[:, None]
b = lambda k: (P - S_) - np.r_[np.full((k, M), np.nan), (P - S_)[:-k]]
year = np.r_[np.full((21, M), np.nan), b(231)[:-21]]; above = P - pd.DataFrame(P).rolling(200).mean().values
SC = {"strength": mean_rank([year, b(126), above], 3), "research": rk(np.where(T["research_and_development"] > 0, T["research_and_development"], np.nan) / V)}
rows = []


def together(a, c):
    r = np.array([np.r_[0, x[1:] / x[:-1] - 1] for x in (a, c)]); w = np.ones(2) / 2; v = [1.]
    for t in range(1, r.shape[1]):
        w = w * (1 + r[:, t]); v.append(w.sum())
        if t % 63 == 0:
            w = np.full(2, w.sum() / 2)
    return np.array(v)


a0 = day("2012-01-03"); acc = {k: run(x)[0] for k, x in SC.items()}; acc["TWO TEAMS"] = together(acc["strength"], acc["research"])
for k, p in acc.items():
    g = show(k, p, a0); rows.append(dict(name=k, **{c: round(float(g[c]), 2) for c in ("old", "new", "all", "won", "score", "worst12", "drop")}))
R, g_ = np.random.default_rng, []
for s in range(20):
    q = run(np.where(np.isfinite(SC["research"]), R(s).random((1, M)), np.nan))[0]; g_.append([grade(q, a0)["all"], grade(together(acc["strength"], q), a0)["all"], grade(together(acc["strength"], q), a0)["score"]])
g_ = np.array(g_); print("20 random teams of research companies: alone middle %+.1f, best %+.1f; next to strength middle %+.1f, best %+.1f, best score %.1f" % (np.median(g_[:, 0]), g_[:, 0].max(), np.median(g_[:, 1]), g_[:, 1].max(), g_[:, 2].max()))
pd.DataFrame(rows).to_csv(os.path.join(HERE, "recheck.csv"), index=False)
