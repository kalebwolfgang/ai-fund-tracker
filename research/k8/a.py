exec(open("k8/base.py").read())
tell("K7", K7P); tell("DD", DDP); P0 = plan(dd); print("same as double_down.py?", np.abs(np.log(DDP / money(extras("C+R+V", 2, .05, False, "standing"), .05)[0])).max().round(6))
# every extra: one check, one stock; what it earned more than K7 that month, in points of the whole account
o = []; K7L = np.r_[np.zeros(A0), np.log1p(K7R)].cumsum(); inlist = {n: [set(x) for x in BEST[n]] for n in ("Climb", "Research", "Votes", "Recipe")}; first = {}
for f, p in P0.items():
    run = {}
    for t, e, b in p:
        d = ROWD[t]; run = {j: run.get(j, 0) + 1 for j in b}
        for j in b:
            g = np.expm1(CL[e, j] - CL[t, j]); k = np.expm1(K7L[e] - K7L[t]); s_ = np.expm1(LS[e] - LS[t]); o.append((f, DATES[t], d, t, e, j, SM[j], "+".join(n[0] for n in ("Climb", "Research", "Votes") if j in inlist[n][d]), run[j], g * 100, (g - k) * 100, (g - s_) * 100, .05 / 7 * (g - k) * 100, IND[j] if IND is not None else ""))
o = pd.DataFrame(o, columns="f day d t e j stock pair age ret vs_k7 vs_spy points ind".split()); o["year"] = o.day.str[:4]; o["half"] = np.where(o.day < "2019", "12-18", "19-26"); o.to_pickle("/tmp/k8_extras.pkl")
print("extras", len(o), "stocks", o.j.nunique(), "| points a year from them", round(o.points.sum() / (3747 / 252), 2)); q = lambda g: pd.DataFrame({"share of extras %": 100 * g.size() / len(o), "month ret": g.ret.mean(), "vs K7": g.vs_k7.mean(), "middle vs K7": g.vs_k7.median(), "ahead of K7 %": g.vs_k7.apply(lambda x: (x > 0).mean() * 100), "points in all": g.points.sum(), "stocks": g.stock.nunique()}).round(2)
print(q(o.groupby("pair")).to_string()); print(q(o.groupby(["half", "pair"])).to_string()); print(q(o.groupby(pd.cut(o.age, [0, 1, 2, 3, 6, 12, 99]))).to_string()); print(q(o.groupby("year")).to_string()); print(q(o.groupby("ind")).to_string())
s_ = o.groupby("stock").agg(points=("points", "sum"), months=("points", lambda x: len(x) / 7), first=("day", "min"), last=("day", "max"), avg=("vs_k7", "mean")).sort_values("points"); print("BEST\n", s_.tail(15)[::-1].round(1).to_string()); print("WORST\n", s_.head(15).round(1).to_string()); tot = s_.points.sum(); print("points in all", round(tot, 1), "| best 2", round(s_.points.tail(2).sum(), 1), "best 5", round(s_.points.tail(5).sum(), 1), "worst 5", round(s_.points.head(5).sum(), 1), "| stocks that helped", int((s_.points > 0).sum()), "of", len(s_))
m = o.groupby(["day", "f"]).points.sum(); print("checks that helped", f"{(m > 0).mean():.0%}")
# stretches: 12 months of DD against K7
l = np.log(DDP) - np.log(K7P); w = l[252:] - l[:-252]; dt = DATES[A0:N]; bad, u = [], w.copy()
for sign, nm in ((1, "WORST 12 months against K7"), (-1, "BEST 12 months against K7")):
    u = sign * w.copy()
    for _ in range(4):
        i = int(np.argmin(u)); a, b = dt[i], dt[i + 252]; z = o[(o.day >= a) & (o.day < b)].groupby("stock").points.sum().sort_values(); mk_ = [round(np.expm1(np.log(x[i + 252] / x[i])) * 100) for x in (DDP, K7P, SP)]; print(nm, a, b, round(np.expm1(w[i]) * 100, 1), "| DD, K7, SPY", mk_, "| most lost", z.head(4).round(1).to_dict(), "most won", z.tail(3).round(1).to_dict()); u[max(i - 200, 0):i + 200] = 9
print("longest stretch behind its own best lead over K7, months:", round(max(np.diff(np.flatnonzero(np.r_[True, l >= np.maximum.accumulate(l), True]))) / 21)); print("months DD beat K7", f"{(np.diff(l[::21]) > 0).mean():.0%}", "years", {y: round((np.exp(l[np.flatnonzero(np.char.startswith(dt.astype(str), y))[-1]] - l[max(np.flatnonzero(np.char.startswith(dt.astype(str), y))[0] - 1, 0)]) - 1) * 100, 1) for y in sorted(set(x[:4] for x in dt))})
