"""Kaleb's recipe word for word, ONE version (Dec 29, 2026; after tech_today.py, where funds were either "own" or "buy", never both). SAVED BEFORE THE RUN.      python kaleb_recipe.py | luck A B      results: kaleb_recipe.csv
The 100 biggest tech companies of the day. Average rank of: how far above the 200-day average + how often named in the news + what funds own (money in it) and buy (more managers buying than selling), together one block + the report mix. 10 stocks, kept to 25.
Leave one out: which part matters? Then the attacks: 20 and 30 stocks, without the best 5 and 10, 0.4% a trade, start days, random tens, reports of another company 100 times, half and half with the third account.
LUCK: all of tech_today.py's 354 versions with made-up trend, news and funds numbers, 20 times: the best score, best points, how many have a score above 3 in total and above 2 in both halves (real: counted here too)."""
import sys
AR = sys.argv[1:]; src3 = open("tech_today.py").read(); exec(src3[:src3.index("rows = []\nfor st in SETS")])
def table(CH_):
    global CH
    keep, CH = CH, CH_; rows = []
    for st in SETS:
        if any(st[:3]):
            for h_ in ("list", "above", "all yes"): rows.append(g6(ten(sc(st, h_))))
    CH = keep; return np.array(rows)
if AR and AR[0] == "luck":
    for s in range(int(AR[1]), int(AR[2])):
        i = 0; F = {}
        for b, z in CH.items():
            F[b] = {}
            for v, x in z.items(): F[b][v] = np.where(np.isfinite(x), feature(all_in.made_up(9000 + 40 * s + i)), np.nan); i += 1
        t = table(F); print(s, "best score %.1f | best points %.1f | best lower half score %.1f | score 3+ and both halves 2+: %d | ahead of 95 of 100 random tens in both: %d" % (t[:, 5].max(), t[:, 4].max(), np.minimum(t[:, 1], t[:, 3]).max(), ((t[:, 5] > 3) & (t[:, 1] > 2) & (t[:, 3] > 2)).sum(), ((t[:, 0] > q5[0]) & (t[:, 2] > q5[2])).sum()), flush=True)
    sys.exit()
P_ = {"trend": CH["trend"]["above 200"], "news": CH["news"]["often named"], "funds": pct(pct(CH["funds"]["money in it"]) + pct(CH["funds"]["buying less selling"]))}
def rec(parts=("trend", "news", "funds"), rep=True, ban=None, hr=None):
    ok = TT if ban is None else TT & ~ban; xs = [pct(np.where(TT, P_[k], np.nan)) for k in parts]; known = [np.isfinite(x).any(1)[:, None] for x in xs]; n = np.maximum(sum(k.astype(int) for k in known), 1); s = np.where(ok, sum(np.where(k, c(x), 0) for x, k in zip(xs, known)) / n, np.nan); return places(s, (s * len(xs) + (HR if hr is None else hr)) / (len(xs) + 1)) if rep else s
s0 = rec(); p0 = ten(s0); T_ = go2()["T"]; g0 = g6(p0); tell("recipe", {"ALL FOUR": p0, "without trend": ten(rec(("news", "funds"))), "without news": ten(rec(("trend", "funds"))), "without funds": ten(rec(("trend", "news"))), "without reports": ten(rec(rep=False)), "20 stocks": ten(s0, 20), "30 stocks": ten(s0, 30), "0.4% a trade": ten(s0, cost=.004), "third account": T_, "half and half": together([T_, p0]), "20 stocks, half and half": together([T_, ten(s0, 20)])})
print("beats random tens:", [f"{np.mean(rn[:, k] < g0[k]):.0%}" for k in range(6)]); g = np.zeros(M); q = np.argsort(-np.where(np.isfinite(s0), s0, -9), 1)[:, :10]
for i in range(0, len(D) - 7, 7): j = COL[i, q[i][np.isfinite(s0[i, q[i]])]]; e_ = D[min(i + 7, len(D) - 1)]; g[j] += np.log(np.prod(1 + R[D[i] + 1:e_ + 1, j], 0) / np.prod(1 + SPY[D[i] + 1:e_ + 1]))
b = np.argsort(-g); print("best stocks:", [meta["SYM"][j] for j in b[:10]], "| today:", [meta["SYM"][j] for j in COL[len(D) - 1][q[-1]]]); tell("recipe", {f"without its {k} best stocks": ten(rec(ban=np.isin(COL, b[:k]))) for k in (5, 10)}); a = []
for s in range(100):
    js = np.flatnonzero(np.isin(np.arange(M), cj[READ])); to = np.arange(M); to[js] = np.random.default_rng(s).permutation(js); w = np.full((len(D), M), np.nan, np.float32); ii, kk = np.nonzero(READ); w[ii, cj[ii, kk]] = HR[ii, kk]; a.append(g6(ten(rec(hr=c(np.take_along_axis(w[:, to], cj, 1))))))
a = np.array(a); print("reports of another company: middle", line(np.median(a, 0)), "| the real ones beat", [f"{np.mean(a[:, k] < g0[k]):.0%}" for k in range(6)]); fl = []
for z in OFF: all_in.OFF = [z]; fl.append(g6(ten(s0)))
all_in.OFF = OFF; fl = np.array(fl); print(f"start days: {fl[:, 4].min():+.1f} to {fl[:, 4].max():+.1f}, score {fl[:, 5].min():.1f} to {fl[:, 5].max():.1f}"); yr = lambda p: {y: round(float((p[min(day(f"{y + 1}-01-01") - 1 - A0, len(p) - 1)] / p[max(day(f"{y}-01-01") - 1 - A0, 0)]) - (SP[min(day(f"{y + 1}-01-01") - 1 - A0, len(p) - 1)] / SP[max(day(f"{y}-01-01") - 1 - A0, 0)])) * 100) for y in range(2012, 2027)}; print(yr(p0)); print("against XLK", [round(grade(p0, a_, b_)[0] - grade(XL, a_, b_)[0], 1) for a_, b_ in H3])
t = table(CH); print("real search: best score %.1f | best points %.1f | best lower half score %.1f | score 3+ and both halves 2+: %d | ahead of 95 of 100 in both: %d" % (t[:, 5].max(), t[:, 4].max(), np.minimum(t[:, 1], t[:, 3]).max(), ((t[:, 5] > 3) & (t[:, 1] > 2) & (t[:, 3] > 2)).sum(), ((t[:, 0] > q5[0]) & (t[:, 2] > q5[2])).sum())); pd.DataFrame(ROWS, columns=["test", "account", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv("kaleb_recipe.csv", index=False)
