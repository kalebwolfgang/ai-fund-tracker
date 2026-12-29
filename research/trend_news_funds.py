"""Kaleb's combo (Dec 29, 2026, 2:19pm): above its moving averages + named in the news + the report score of the 100 companies + what funds own and buy more of. No visas, no contracts. PLAN SAVED TO GITHUB BEFORE ANY RUN.
   python trend_news_funds.py run | luck A B | best      results: trend_news_funds.csv, trend_news_funds_luck_*.csv, trend_news_funds_best.csv
BLOCKS, each one of these or left out:
  trend    how far above its 200-day average | above its 50-day average | both
  news     how often named (week, month, 3 months, year, as in the third account) | this month against its usual month
  funds    how much of their money managers have in it | more managers buying than selling | more new owners than owners gone | more raising than cutting
  reports  the report mix (last beat, growth speeding up, what the forecast asks for), only for the hand-read tech companies
SHAPES:  list = the best average rank | above = the same, but only stocks above their 200-day average may be held (the most stocks known: a share of the market, not a rank) | all yes = only stocks in the better half on EVERY block, best average rank first (a block that is unknown for everybody that day counts as yes)
WHERE:   big = the 1,000 biggest companies, 30 stocks (kept to place 90) | read = only the hand-read tech companies, 10 stocks (kept to 25)
  4 x 3 x 5 x 2 less the empty one = 119 sets (reports alone only for "read"), 3 shapes, 2 places: about 710 versions. News is known from April 2013, before that the block is left out of the average.
FAIR: in "big" the reports only decide WHICH read company gets a place in the list, not how many of them (they are the biggest of 16 years, chosen with hindsight). In "read" the bar is random tens of the same companies (about +6.6 a year), not SPY.
WHAT COUNTS. big: better than the third account's rules (+8.2, score 3.3) in both halves by points and score = a find; score above 3.3 over all years and ahead of SPY in both halves = worth a look. read: ahead of 95 of 100 random tens in both halves.
  (1) the best score of 2012-18 judged on 2019-26 and the other way round (2) what each block adds on average (3) the passes.   LUCK (big): trend, news and funds get made-up numbers that change over time, 20 times, everything again: the best score, how many are "worth a look".
BEST: the version in "big" with the highest lower score of the two halves: without its 5 and 10 best stocks, without tech, without the 20 biggest, at 0.4% a trade, swapped inside industry and size 100 times, reports of another read company 100 times, and half and half with the third account."""
import sys
MODE, ARG = sys.argv[1], sys.argv[2:]
__file__ = __import__("os").path.abspath("break_combos.py"); src = open("break_combos.py").read(); sys.argv = [sys.argv[0], "none"]; exec(src[:src.index("base_ = go2()")])
import itertools
px_ = np.cumsum(np.log1p(np.clip(np.nan_to_num(R), -.95, 5)), 0, dtype=np.float64); lv = np.exp(px_ - px_.max(0)); ab = lambda k: lv / pd.DataFrame(lv).rolling(k).mean().values - 1; A200, A50 = [np.where(ON, x[D[:, None], cj], np.nan) for x in (ab(200), ab(50))]; UP = A200 > 0
mk = CUM; fk = (D - 21 >= f0 + 250)[:, None]; cn = lambda w: np.where(HAS[cj], CUM[D[:, None], AT[cj]] - CUM[np.maximum(D - w, 0)[:, None], AT[cj]], np.nan); BUZZ = np.where(fk & ON, (cn(21) + 1) / (cn(250) / 12 + 1), np.nan); KNOW = (D - 250 >= f0)[:, None] & ON
mg = lambda n: full("managers", n)
CH = {"trend": {"above 200": pct(A200), "above 50": pct(A50), "above both": pct(pct(A200) + pct(A50))}, "news": {"often named": pct(np.where(KNOW, Hn, np.nan)), "more than usual": pct(BUZZ)},
      "funds": {"money in it": pct(np.where(ON, full("managers", "average weight"), np.nan)), "buying less selling": mg("all buying less selling"), "new less gone": mg("new less gone"), "raised less cut": mg("raised less cut")}}
SETS = [(a, b, f, r) for a in [None, *CH["trend"]] for b in [None, *CH["news"]] for f in [None, *CH["funds"]] for r in (None, "reports") if a or b or f or r]


def places(s, key):
    """The read companies keep their places in the list s; key decides who of them gets which."""
    out = s.copy()
    for i in range(len(D)):
        z = np.flatnonzero(READ[i] & np.isfinite(s[i])); out[i, z[np.argsort(-key[i, z], kind="stable")]] = np.sort(s[i, z])[::-1]
    return out


def score(st, shape, where, CH=CH, hr=None, ban=None):
    hr = HR if hr is None else hr; xs = [CH[k][v] for k, v in zip(("trend", "news", "funds"), st[:3]) if v]; ok = ON if where == "big" else READ; ok = ok if ban is None else ok & ~ban; known = [np.isfinite(x).any(1)[:, None] for x in xs]
    if where == "read": xs = [pct(np.where(READ, x, np.nan)) for x in xs] + ([RP["report mix"] if hr is HR else hr] if st[3] else []); known = [np.isfinite(x).any(1)[:, None] for x in xs]
    if not xs: return None
    n = np.maximum(sum(k.astype(int) for k in known), 1); s = sum(np.where(k, c(x), 0) for x, k in zip(xs, known)) / n; s = np.where(sum(k.astype(int) for k in known) > 0, s, np.nan)
    if shape == "above": ok = ok & UP
    if shape == "all yes":
        for x, k in zip(xs, known): ok = ok & ((c(x) > .5) | ~k)
    if where == "big" and st[3]:
        m = len(xs); key = (s * m + hr) / (m + 1); s = places(np.where(ok, s, np.nan), key)
    return np.where(ok, s, np.nan)


def everything(CH=CH, wheres=("big", "read")):
    rows = []
    for w in wheres:
        for st in SETS:
            for sh_ in ("list", "above", "all yes"):
                s = score(st, sh_, w, CH)
                if s is None: continue
                p = team(s) if w == "big" else team(s, n=10, keep=25); held = np.median(np.minimum(np.isfinite(s).sum(1), 30 if w == "big" else 10)); rows.append((w, sh_, *[q or "-" for q in st], held, *g6(p), won(p), w12(p)))
    return pd.DataFrame(rows, columns=["where", "shape", "trend", "news", "funds", "reports", "held", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"])


T_ = go2()["T"]; tg = g6(T_); worth = lambda o: (o.all_score > 3.3) & (o.old > 0) & (o.new > 0); find = lambda o: (o.old > tg[0]) & (o.new > tg[2]) & (o.old_score > tg[1]) & (o.new_score > tg[3])
say = lambda r: f"{r['where']:4} {r['shape']:7} | {r.trend} | {r.news} | {r.funds} | {r.reports} | held {r.held:.0f} | {line([r.old, r.old_score, r.new, r.new_score, r['all'], r.all_score])} | won {r.won} | worst {r.worst12:+.0f}"
if MODE == "run":
    o = everything(); o.round(3).to_csv("trend_news_funds.csv", index=False); print(len(o), "versions | third account", line(tg))
    rn = np.array([g6(team(np.where(READ, np.random.default_rng(i).random(M)[cj], np.nan), n=10, keep=25)) for i in range(200)]); print("random tens of the read companies: middle", line(np.median(rn, 0)), "| best 5%", line(np.quantile(rn, .95, 0)))
    for w, z in o.groupby("where"):
        a, b = z.loc[z.old_score.idxmax()], z.loc[z.new_score.idxmax()]; print(f"\n== {w}, {len(z)} versions, usual", line(z[["old", "old_score", "new", "new_score", "all", "all_score"]].median().tolist())); print("(1) best of 2012-18:", say(a), "| place later", int((z.new_score > a.new_score).sum()) + 1); print("    best of 2019-26:", say(b), "| place before", int((z.old_score > b.old_score).sum()) + 1, "| halves agree", round(z.old_score.corr(z.new_score, method="spearman"), 2))
        for k in ("trend", "news", "funds", "reports", "shape"):
            base = z[z[k] == ("-" if k != "shape" else "list")]; on = [q for q in ("shape", "trend", "news", "funds", "reports") if q != k]
            for v in [q for q in z[k].unique() if q not in ("-", "list")]:
                u = z[z[k] == v].merge(base, on=on, suffixes=("", "_0")); print(f"(2) {k:7} {v:20} points {(u.old - u.old_0).mean():+.1f} / {(u.new - u.new_0).mean():+.1f} | score {(u.old_score - u.old_score_0).mean():+.2f} / {(u.new_score - u.new_score_0).mean():+.2f} | better score in both halves {((u.old_score > u.old_score_0) & (u.new_score > u.new_score_0)).mean():.0%}")
        if w == "big": print("(3) finds:", int(find(z).sum()), "| worth a look:", int(worth(z).sum()))
        else: q5 = np.quantile(rn, .95, 0); print("(3) ahead of 95 of 100 random tens in both halves:", int(((z.old > q5[0]) & (z.new > q5[2])).sum()), "of", len(z))
        print("top by the lower score of the two halves:"); [print("   ", say(r)) for _, r in z.assign(lo=z[["old_score", "new_score"]].min(axis=1)).sort_values("lo", ascending=False).head(10).iterrows()]
if MODE == "luck":
    k = []
    for s in range(int(ARG[0]), int(ARG[1])):
        i = 0; F = {}
        for b, z in CH.items():
            F[b] = {}
            for v, x in z.items(): F[b][v] = np.where(np.isfinite(x), feature(all_in.made_up(9000 + 40 * s + i)), np.nan); i += 1
        u = everything(F, ("big",)); lo = u[["old_score", "new_score"]].min(axis=1); k.append((s, u.all_score.max(), u["all"].max(), lo.max(), worth(u).sum(), find(u).sum())); print(np.round(k[-1], 2), flush=True)
    pd.DataFrame(k, columns=["draw", "best score", "best points", "best lower score", "worth a look", "finds"]).round(3).to_csv(f"trend_news_funds_luck_{ARG[0]}.csv", index=False)
if MODE == "best":
    o = pd.read_csv("trend_news_funds.csv"); z = o[o["where"] == "big"]; r = z.loc[z[["old_score", "new_score"]].min(axis=1).idxmax()]; print(say(r)); st = tuple(None if q == "-" else q for q in (r.trend, r.news, r.funds, r.reports)); sc = lambda **k: score(st, r["shape"], "big", **k); s0 = sc(); p0 = team(s0); g0 = g6(p0); out = {"the best one": p0, "third account": T_, "half and half": together([T_, p0]), "0.4% a trade": team(s0, cost=.004), "without tech": team(sc(ban=te)), "without the 20 biggest": team(sc(ban=big <= 20))}
    g = np.zeros(M); q = np.argsort(-np.where(np.isfinite(s0), s0, -9), 1)[:, :30]
    for i in range(0, len(D) - 7, 7): j = COL[i, q[i][np.isfinite(s0[i, q[i]])]]; e = D[min(i + 7, len(D) - 1)]; g[j] += np.log(np.prod(1 + R[D[i] + 1:e + 1, j], 0) / np.prod(1 + SPY[D[i] + 1:e + 1]))
    b = np.argsort(-g); print("best stocks:", [meta["SYM"][j] for j in b[:10]], "| today:", [meta["SYM"][j] for j in COL[len(D) - 1][q[-1]]]); out.update({f"without its {k} best stocks": team(sc(ban=np.isin(COL, b[:k]))) for k in (5, 10)}); tell("best", out)
    IA = SIC[cj] // 10; vr = np.where(ON, np.minimum((np.nan_to_num(pct(V_)) * 3).astype(int), 2), 0); GR = np.where(ON, IA * 10 + vr, -1); a = []
    for sd in range(100):
        key = np.random.default_rng(sd).random(M); y = np.full(s0.shape, np.nan, np.float32); ok = np.isfinite(s0)
        for i in range(len(D)): w = np.flatnonzero(ok[i]); y[i, w[np.lexsort((COL[i, w], GR[i, w]))]] = s0[i, w[np.lexsort((key[COL[i, w]], GR[i, w]))]]
        a.append(g6(team(y)))
    a = np.array(a); print("swapped inside industry and size: middle", line(np.median(a, 0)), "| the real one beats", [f"{np.mean(a[:, k] < g0[k]):.0%}" for k in range(6)])
    if st[3]:
        a = []
        for s in range(100):
            js = np.flatnonzero(np.isin(np.arange(M), cj[READ])); to = np.arange(M); to[js] = np.random.default_rng(s).permutation(js); w = np.full((len(D), M), np.nan, np.float32); ii, kk = np.nonzero(READ); w[ii, cj[ii, kk]] = HR[ii, kk]; a.append(g6(team(sc(hr=c(np.take_along_axis(w[:, to], cj, 1))))))
        a = np.array(a); print("reports of another read company: middle", line(np.median(a, 0)), "| the real one beats", [f"{np.mean(a[:, k] < g0[k]):.0%}" for k in range(6)])
    pd.DataFrame(ROWS, columns=["test", "account", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv("trend_news_funds_best.csv", index=False)
