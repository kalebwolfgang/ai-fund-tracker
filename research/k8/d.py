exec(open("k8/base.py").read()); o = pd.read_pickle("/tmp/k8_extras.pkl"); rg = np.random.default_rng(2)
slot = np.array([np.flatnonzero(COL[d] == j)[0] if (COL[d] == j).any() else -1 for d, j in zip(o.d, o.j)]); dv, jv, tv = o.d.values, o.j.values, o.t.values; pick = lambda x: np.where(slot >= 0, np.asarray(x, float)[dv, np.maximum(slot, 0)], np.nan); F = {}
for (b, n), f in F_.items(): F[f"{b}: {n}"] = pick(feature(np.load(f, mmap_mode="r")))
pl = {k: [{int(j): i for i, j in enumerate(p[d][:200]) if j >= 0} for d in range(nD_)] for k, (p, _) in LISTS.items()}
for k in pl: F[f"own: place in {k}"] = np.array([-pl[k][d].get(j, 200) for d, j in zip(dv, jv)], float)
F["own: Climb is one of them"] = np.array([float("C" in p) for p in o.pair]); F["own: how many lists"] = np.array([COUNT["all four"][d][j] for d, j in zip(dv, jv)], float); F["own: checks it already agreed"] = o.age.values.astype(float)
ret_ = lambda k: np.array([CL[t, j] - CL[max(t - k, 0), j] - LS[t] + LS[max(t - k, 0)] for t, j in zip(tv, jv)])
for k, n in ((5, "week"), (21, "month"), (63, "3 months"), (126, "6 months"), (252, "year"), (756, "3 years")): F[f"own: ran, {n}"] = ret_(k)
F["own: below its year high"] = np.array([CL[t, j] - CL[max(t - 252, 0):t + 1, j].max() for t, j in zip(tv, jv)]); F["own: calm (3 months)"] = np.array([-R[t - 62:t + 1, j].std() for t, j in zip(tv, jv)]); F["own: days above its 200-day line"] = run_[tv, jv].astype(float); F["own: best day of the month"] = np.array([-R[t - 20:t + 1, j].max() for t, j in zip(tv, jv)])
for k, x in RP.items(): F[f"reports: {k}"] = pick(x) if np.shape(x) == COL.shape else np.nan * tv
for k, x in (("news", NEWS), ("news more than usual", BUZZ), ("size", V_), ("good money", GOOD), ("company", COMP), ("tailwind of its industry", TW), ("hr", HR)): F[f"own: {k}"] = pick(x)
names_ = [k for k, v in F.items() if np.isfinite(v).mean() > .5]; print("numbers", len(F), "known for more than half of the extras", len(names_)); X = np.column_stack([F[k] for k in names_]); y = np.clip(o.vs_k7.values, -40, 40); y0 = o.vs_k7.values; h1 = o.half.values == "12-18"
grp = o.groupby("d").indices; G = np.zeros((len(o), len(names_)), np.float32); nd = {True: 0, False: 0}; cnt = np.zeros((2, len(names_)))
for d, ix in grp.items():
    if len(ix) < 3: continue
    x = X[ix]; r = pd.DataFrame(x).rank(axis=0, pct=True).values; med = np.nanmedian(x, 0); hi, lo = x > med, x < med; a, b = hi.sum(0), lo.sum(0); ok = (a > 0) & (b > 0); G[np.ix_(ix, np.flatnonzero(ok))] = np.where(hi, 1 / np.maximum(a, 1), np.where(lo, -1 / np.maximum(b, 1), 0))[:, ok]; cnt[0 if h1[ix[0]] else 1] += ok
def stat(y): return np.stack([(G[h1].T @ y[h1]) / cnt[0], (G[~h1].T @ y[~h1]) / cnt[1]])
def low(y): s_ = stat(y); return np.where(np.sign(s_[0]) == np.sign(s_[1]), np.sign(s_[0]) * np.minimum(abs(s_[0]), abs(s_[1])), 0)
real = low(y); s_, s0 = stat(y), stat(y0)
sh = []                                                                       # shuffled among the stocks of each day. Neighboring days share stocks, so whole stocks change places within blocks of 21 looked-at days
bl = dv // 21
for _ in range(300):
    z = y.copy()
    for d, ix in grp.items(): z[ix] = y[ix[rg.permutation(len(ix))]]
    sh.append(low(z))
sh = np.array(sh); print("same way in both halves:", int((real != 0).sum()), "of", len(names_), "| shuffled:", round((sh != 0).sum(1).mean(), 1)); mx = np.abs(sh).max(1)
# honest noise: the days overlap (a month's return looked at every 3 days), so noise is about 7 ** .5 larger
print("biggest of all numbers, both halves: real", round(np.abs(real).max(), 2), "| shuffled, middle", round(np.median(mx), 2), "best 5%", round(np.quantile(mx, .95), 2), "| overlap-corrected best 5%", round(np.quantile(mx, .95) * 7 ** .5, 2))
t = pd.DataFrame({"number": names_, "12-18": s_[0], "19-26": s_[1], "real 12-18": s0[0], "real 19-26": s0[1], "both": real, "beats shuffled": [(np.abs(sh[:, i]) * 7 ** .5 < abs(real[i])).mean() for i in range(len(names_))], "days": cnt.sum(0)}); t["order"] = t.both.abs(); t = t.sort_values("order", ascending=False); print(t.head(34).drop(columns="order").round(2).to_string()); t.drop(columns="order").round(3).to_csv("k8/d.csv", index=False)
pickle.dump((names_, X), open("/tmp/k8_x.pkl", "wb"))
