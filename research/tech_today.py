"""Follow-up to trend_news_funds.py (Dec 29, 2026), decided AFTER seeing it: in the 1,000 biggest Kaleb's combo is weak, in the hand-read tech companies it looks great (+20 a year), but those were chosen with hindsight. So the same blocks once more in a FAIR tech list: the 100 biggest tech companies of THAT day
(own_etf.py's rule for tech), living and gone. PLAN SAVED BEFORE THIS RUN.      python tech_today.py      results: tech_today.csv
Same blocks and shapes, 10 stocks (kept to 25), with and without reports (reports only decide which read company gets a read company's place): 59 sets x 3 shapes x 2 = 354 versions.
The bar: 95 of 100 random tens of the same list in BOTH halves, and the tech ETF XLK. FOR KALEB'S QUESTION, fixed now: what does each block add; and "trend + often named + a funds number + reports" against trend alone.
ATTACKS on the version with the highest lower score of the two halves: 20 and 30 stocks, without its best 5 and 10, 0.4% a trade, start days one by one, half and half with the third account, spans 2014-17 / 2018-22 / 2023-26, swapped ranks inside the list 200 times (= random), and against XLK."""
import sys
sys.argv = [sys.argv[0], "none"]; src2 = open("trend_news_funds.py").read(); exec(src2[:src2.index('T_ = go2()["T"]')])
o_ = open("own_etf.py").read(); exec(o_[o_.index("def sector(s):"):o_.index("def finer(")]); SECT = np.array([sector(int(s)) for s in meta["SIC"]]) == "XLK"; vv = np.where(ON & SECT[cj], V_, np.nan); TT = pd.DataFrame(-vv).rank(axis=1).values <= 100; print("in the list on a usual day", int(np.median(TT.sum(1))), "| read by hand", f"{(TT & READ).sum() / TT.sum():.0%}")
e = pd.read_csv("../data/long/industry_etfs.csv.xz"); e = e[e.etf == "XLK"].set_index("day"); XL = ((e.close + e.dividend.fillna(0)) / e.close.shift(1)).fillna(1).cumprod().reindex(DATES).ffill().values[A0:]; XL = XL / XL[0]
ten = lambda s, n=10, **k: team(s, n=n, keep=int(2.5 * n), **k); rn = np.array([g6(ten(np.where(TT, np.random.default_rng(i).random(M)[cj], np.nan))) for i in range(200)]); print("XLK against SPY", line(g6(XL))); print("random tens: middle", line(np.median(rn, 0)), "| best 5%", line(np.quantile(rn, .95, 0))); q5 = np.quantile(rn, .95, 0)


def sc(st, shape, ban=None):
    ok = TT if ban is None else TT & ~ban; xs = [CH[k][v] for k, v in zip(("trend", "news", "funds"), st[:3]) if v]; xs = [pct(np.where(TT, x, np.nan)) for x in xs]; known = [np.isfinite(x).any(1)[:, None] for x in xs]; n = np.maximum(sum(k.astype(int) for k in known), 1); s = sum(np.where(k, c(x), 0) for x, k in zip(xs, known)) / n; s = np.where(sum(k.astype(int) for k in known) > 0, s, np.nan)
    if shape == "above": ok = ok & UP
    if shape == "all yes":
        for x, k in zip(xs, known): ok = ok & ((c(x) > .5) | ~k)
    s = np.where(ok, s, np.nan); return places(s, (s * len(xs) + HR) / (len(xs) + 1)) if st[3] else s


rows = []
for st in SETS:
    if not any(st[:3]): continue
    for h_ in ("list", "above", "all yes"): p = ten(sc(st, h_)); rows.append((h_, *[q or "-" for q in st], *g6(p), won(p), w12(p)))
o = pd.DataFrame(rows, columns=["shape", "trend", "news", "funds", "reports", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]); o.round(3).to_csv("tech_today.csv", index=False); say = lambda r: f"{r['shape']:7} | {r.trend} | {r.news} | {r.funds} | {r.reports} | {line([r.old, r.old_score, r.new, r.new_score, r['all'], r.all_score])} | won {r.won} | worst {r.worst12:+.0f}"
print(len(o), "versions, usual", line(o[["old", "old_score", "new", "new_score", "all", "all_score"]].median().tolist()), "| ahead of 95 of 100 random tens in both halves:", int(((o.old > q5[0]) & (o.new > q5[2])).sum()))
for k in ("trend", "news", "funds", "reports", "shape"):
    base = o[o[k] == ("-" if k != "shape" else "list")]; on = [q for q in ("shape", "trend", "news", "funds", "reports") if q != k]
    for v in [q for q in o[k].unique() if q not in ("-", "list")]: u = o[o[k] == v].merge(base, on=on, suffixes=("", "_0")); print(f"adds {k:7} {v:20} points {(u.old - u.old_0).mean():+.1f} / {(u.new - u.new_0).mean():+.1f} | score {(u.old_score - u.old_score_0).mean():+.2f} / {(u.new_score - u.new_score_0).mean():+.2f} | worst {(u.worst12 - u.worst12_0).mean():+.0f} | better score in both halves {((u.old_score > u.old_score_0) & (u.new_score > u.new_score_0)).mean():.0%}")
a, b = o.loc[o.old_score.idxmax()], o.loc[o.new_score.idxmax()]; print("best of 2012-18:", say(a), "| place later", int((o.new_score > a.new_score).sum()) + 1); print("best of 2019-26:", say(b), "| place before", int((o.old_score > b.old_score).sum()) + 1, "| halves agree", round(o.old_score.corr(o.new_score, method="spearman"), 2)); o["lo"] = o[["old_score", "new_score"]].min(axis=1); print("top by the lower half score:"); [print("  ", say(r)) for _, r in o.sort_values("lo", ascending=False).head(8).iterrows()]
print("KALEB'S QUESTION, one list:"); [print("  ", say(r)) for _, r in o[(o["shape"] == "list") & (((o.trend == "above 200") & o.news.isin(["-", "often named"]) & o.funds.isin(["-", "buying less selling", "new less gone", "money in it"])))].iterrows()]
r = o.loc[o.lo.idxmax()]; st = tuple(None if q == "-" else q for q in (r.trend, r.news, r.funds, r.reports)); s0 = sc(st, r["shape"]); p0 = ten(s0); T_ = go2()["T"]; out = {"the best one": p0, "20 stocks": ten(s0, 20), "30 stocks": ten(s0, 30), "0.4% a trade": ten(s0, cost=.004), "third account": T_, "half and half": together([T_, p0]), "a quarter": together([T_, p0], share=lambda t: np.array([.75, .25]))}
g = np.zeros(M); q = np.argsort(-np.where(np.isfinite(s0), s0, -9), 1)[:, :10]
for i in range(0, len(D) - 7, 7): j = COL[i, q[i][np.isfinite(s0[i, q[i]])]]; e_ = D[min(i + 7, len(D) - 1)]; g[j] += np.log(np.prod(1 + R[D[i] + 1:e_ + 1, j], 0) / np.prod(1 + SPY[D[i] + 1:e_ + 1]))
b = np.argsort(-g); print("best stocks:", [meta["SYM"][j] for j in b[:10]], "| today:", [meta["SYM"][j] for j in COL[len(D) - 1][q[-1]]]); out.update({f"without its {k} best stocks": ten(sc(st, r["shape"], ban=np.isin(COL, b[:k]))) for k in (5, 10)}); tell("tech today", out)
print("against XLK:", {f"{a_[:4]}-{int(b_[:4]) - 1}": round(grade(p0, a_, b_)[0] - grade(XL, a_, b_)[0], 1) for a_, b_ in H3}, "| spans:", {n: round(grade(p0, a_, b_)[0], 1) for n, (a_, b_) in zip(("2014-17", "2018-22", "2023-26"), SPANS)}); fl = []
for z in OFF: all_in.OFF = [z]; fl.append(g6(ten(s0)))
all_in.OFF = OFF; fl = np.array(fl); print(f"start days: {fl[:, 4].min():+.1f} to {fl[:, 4].max():+.1f}, score {fl[:, 5].min():.1f} to {fl[:, 5].max():.1f}"); pd.DataFrame(ROWS, columns=["test", "account", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv("tech_today_best.csv", index=False)
