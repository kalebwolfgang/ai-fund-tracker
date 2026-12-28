"""How often is each bucket RIGHT when it is most sure of itself? (Kaleb's question, Dec 28, 2026.) QUESTIONS AND METHOD SAVED TO GITHUB BEFORE THE RUN.     python conviction.py groups | singles | learn      results: conviction_*.csv

SEVEN YES/NO QUESTIONS, for each stock on each sample day (bought at the next close, dividends in, fresh prices only):
  up 3m         higher 3 months later                 up 1y        higher a year later                +5% 1y       up 5% or more a year later            beat 1y      did better than the average stock of its size, a year later
  drop 1y       down 20% or more a year later         drop 3m      down 10% or more 3 months later
  peaked        asked only about stocks that climbed 30%+ in a year and stand within 10% of their high: from here, never more than 5% higher in the next 6 months AND at some point 20% or more lower
The usual rate matters: most stocks are up after most years. So each answer is given next to how often it was true for ALL stocks asked about on the same days.

LEARNER. As in all_buckets.py, one for each bucket and question, retrained each January on finished earlier years only, so every answer is about a year it had not seen. MOST SURE = its highest 5% (and 1%) each day.
SCORE (AUC) = of one stock where the answer was yes and one where it was no, how often it gave the yes a higher chance. 50 = coin flip, 100 = perfect.
SINGLES. The best single number for each bucket and question (its highest or lowest 5%), picked on the older half, tested on the newer half (a year's gap between).
GROUPS = the trend bucket without hindsight: groups found from past prices (new every 63 days) and SEC industries. Our own 315 labels were made in Dec 2026 and can't be tested on the past.
FUNDS = what active funds' monthly reports show: the nearest twin of our daily ETF holdings, which only began in mid-December 2026."""
import sys
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from all_buckets import *

BOXQ = CACHE.replace(".pkl", "_questions.npz")
QUESTIONS = ["up 3m", "up 1y", "+5% 1y", "beat 1y", "drop 1y", "drop 3m", "peaked"]
SPAN = {"up 3m": 63, "up 1y": 252, "+5% 1y": 252, "beat 1y": 252, "drop 1y": 252, "drop 3m": 63, "peaked": 126}


def questions():
    if os.path.exists(BOXQ):
        z = np.load(BOXQ)
        return {q: z[str(i)] for i, q in enumerate(QUESTIONS)}
    cum = np.cumsum(np.log1p(returns()), 0, dtype=np.float64)
    px = np.cumsum(LR, 0, dtype=np.float64)
    Y0, out = size_later(), {q: np.full((len(DAYS), M), np.nan, np.float32) for q in QUESTIONS}
    for a, t in enumerate(DAYS):
        ok = (CELL[t] >= 0) & (LR[min(t + 1, N - 1)] != 0)
        for q, h in SPAN.items():
            if t + 1 + h >= N:
                continue
            r = np.expm1(cum[t + 1 + h] - cum[t + 1])
            if q == "peaked":
                hot = ok & (px[t] - px[t - 252] > np.log(1.3)) & (px[t] - px[t - 251:t + 1].max(0) > np.log(.9))
                path = px[t + 2:t + 2 + h] - px[t + 1]
                y = (path.max(0) < np.log(1.05)) & (path.min(0) < np.log(.8))
                out[q][a, hot] = y[hot]
            else:
                y = {"up 3m": r > 0, "up 1y": r > 0, "+5% 1y": r >= .05, "beat 1y": Y0[4, a] > 0, "drop 1y": r <= -.2, "drop 3m": r <= -.1}[q]
                out[q][a, ok] = y[ok]
    np.savez(BOXQ, **{str(i): out[q] for i, q in enumerate(QUESTIONS)})
    return out


def groups():
    cum = np.cumsum(LR, 0, dtype=np.float64).astype(np.float32)
    old = np.full((len(DAYS), M), -1)
    rel, V = np.clip(LR - np.log1p(SPY)[:, None], -.15, .15), value()
    for i in range(0, len(DAYS), 3):
        d = DAYS[i]
        if d < 380:
            continue
        o = np.where((CELL[d] >= 0) & np.isfinite(PRICE[d - 378]))[0]
        o = o[np.argsort(-V[d, o])[:2000]]
        y = np.add.reduceat(rel[d - 377:d + 1, o], np.arange(0, 378, 6), axis=0)
        z = (y - y.mean(0)) / (y.std(0) + 1e-9)
        c = np.sqrt((1 - np.clip(z.T @ z / len(z), -1, 1)) / 2)
        np.fill_diagonal(c, 0)
        old[i:i + 3, o] = fcluster(linkage(squareform(c, checks=False), "ward"), 130, "maxclust")
    ind = np.repeat(np.where(CO.sic.fillna(0) > 0, CO.sic.fillna(0).astype(int) // 10, -1)[None], len(DAYS), 0)
    up50 = np.stack([cum[d] > cum[d - 49:d + 1].mean(0) for d in DAYS]).astype(np.float32)
    B = {n: cum[DAYS] - cum[np.maximum(DAYS - k, 0)] for n, k in (("month", 21), ("3 months", 63), ("half year", 126), ("year", 252))}
    for nm, L in (("found group", old), ("industry", ind)):
        L = np.where(CELL[DAYS] >= 0, L, -1)

        def mean(x):
            out = np.full((len(DAYS), M), np.nan, np.float32)
            for i in range(len(DAYS)):
                g = (L[i] >= 0) & np.isfinite(x[i])
                n = np.bincount(L[i][g], minlength=L.max() + 1)
                m = np.where(n >= 4, np.bincount(L[i][g], x[i][g], L.max() + 1) / np.maximum(n, 1), np.nan)
                out[i, g] = m[L[i][g]]
            return out
        for n, b in B.items():
            m = mean(b)
            keep("groups", f"{nm} climbed, {n}", m); keep("groups", f"ahead of its {nm}, {n}", b - m)
        keep("groups", f"{nm}, share above their 50 days", mean(up50)); keep("groups", f"{nm}, how unlike each other (half year)", mean(np.abs(B["half year"] - mean(B["half year"]))))


def sets():
    f = {b: files(b) for b in ("prices", "results", "managers", "insiders", "congress", "against", "news", "groups")}
    f["funds"] = {k: x for k, x in f["managers"].items() if k.startswith("FUNDS")}
    f["managers"] = {k: x for k, x in f["managers"].items() if not k.startswith("FUNDS")}
    return f


def auc(p, y):
    r = pd.Series(p).rank().values
    n1 = y.sum(); n0 = len(y) - n1
    return (r[y > 0].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 >= 10 and n0 >= 10 else np.nan


def measure(P, Y, h, mask=None):
    """By sample day: usual rate, rate in the surest 5% and 1%, AUC."""
    out = np.full((len(DAYS), 4), np.nan)
    for t in range(len(DAYS)):
        g = np.isfinite(P[t]) & np.isfinite(Y[t]) & (True if mask is None else mask[t])
        if g.sum() < 60:
            continue
        p, y = P[t, g], Y[t, g]
        k5, k1 = max(int(len(p) * .05), 5), max(int(len(p) * .01), 3)
        o = np.argsort(-p, kind="stable")
        out[t] = y.mean(), y[o[:k5]].mean(), y[o[:k1]].mean(), auc(p, y)
    return out


def summary(o, h, yr):
    g = np.isfinite(o[:, 0])
    lift = tval(np.where(g, o[:, 1] - o[:, 0], np.nan), h)
    ys = [(o[g & (yr == y), 1].mean(), o[g & (yr == y), 0].mean()) for y in np.unique(yr[g])]
    return dict(months=int(g.sum()), usual=o[g, 0].mean() * 100, sure5=o[g, 1].mean() * 100, sure1=o[g, 2].mean() * 100, lift=lift[0] * 100, lift_sure=lift[1], score=np.nanmean(o[g, 3]) * 100, worst_year=min(a for a, _ in ys) * 100 if ys else np.nan, years_right=sum(a > b for a, b in ys), years=len(ys))


def singles_():
    Q, F, yr, rows = questions(), sets(), YEAR[DAYS], []
    for b, xs in F.items():
        for q in QUESTIONS:
            h, Y = SPAN[q], Q[q]
            best_, all_ = None, []
            for k, x in xs.items():
                for side in (1, -1):
                    P = x if side > 0 else 1 - x
                    o = measure(P, Y, h)
                    all_.append((k, side, o))
            ok = [np.where(np.isfinite(o[:, 0]))[0] for _, _, o in all_]
            ok = [i for i in ok if len(i)]
            if not ok:
                continue
            lo, hi = min(i[0] for i in ok), max(i[-1] for i in ok)
            cut = (lo + hi) // 2
            pick = []
            for k, side, o in all_:
                m, s = tval(o[:cut, 1] - o[:cut, 0], h)
                if np.isfinite(s) and s >= 2.5:
                    pick.append((m, s, k, side, o))
            if not pick:
                m = max(((tval(o[:cut, 1] - o[:cut, 0], h)[1], k, side) for k, side, o in all_ if np.isfinite(tval(o[:cut, 1] - o[:cut, 0], h)[1])), default=None)
                if m is None:
                    continue
                s_, k, side = m
                o = next(z for a, c, z in all_ if a == k and c == side)
                pick = [(0, s_, k, side, o)]
            m, s, k, side, o = max(pick, key=lambda z: z[0])
            a, z = summary(np.where((np.arange(len(DAYS)) < cut)[:, None], o, np.nan), h, yr), summary(np.where((np.arange(len(DAYS)) >= cut + max(h // 21, 1))[:, None], o, np.nan), h, yr)
            rows.append(dict(bucket=b, question=q, way=("" if side > 0 else "LOW ") + k, older_usual=a["usual"], older_sure5=a["sure5"], older_t=s, **{"new_" + c: v for c, v in z.items()}))
        print(b, "done", flush=True)
    d = pd.DataFrame(rows).round(2)
    d.to_csv(os.path.join(HERE, "conviction_singles.csv"), index=False)
    print(d[["bucket", "question", "way", "older_usual", "older_sure5", "new_usual", "new_sure5", "new_sure1", "new_lift_sure", "new_score", "new_years_right", "new_years"]].to_string(index=False))


def learner():
    from sklearn.ensemble import HistGradientBoostingClassifier
    Q, F, yr, rows = questions(), sets(), YEAR[DAYS], []
    F["ALL TOGETHER"] = {f"{b}: {k}": x for b in ("prices", "results", "managers", "insiders", "congress", "against", "news", "groups", "funds") for k, x in F[b].items()}
    for b, xs in F.items():
        names = list(xs)
        known = np.sum([np.isfinite(x) for x in xs.values()], 0)
        use = (CELL[DAYS] >= 0) & (known >= max(1, len(names) // (8 if b == "ALL TOGETHER" else 4)))
        for q in QUESTIONS:
            h, Y = SPAN[q], Q[q]
            t, j = np.where(use & np.isfinite(Y))
            if len(t) < 5000:
                continue
            G, y = np.stack([xs[n][t, j] for n in names], 1), Y[t, j]
            P = np.full((len(DAYS), M), np.nan, np.float32)
            for Yr in range(max(yr[t].min() + 3, 2013), 2027):
                te, tr = yr[t] == Yr, DAYS[t] + 1 + h < DAYS[yr == Yr].min()
                if te.sum() < 200 or tr.sum() < 3000 or y[tr].sum() < 200:
                    continue
                ok = np.array([np.isfinite(G[tr, c]).any() for c in range(G.shape[1])])
                m = HistGradientBoostingClassifier(max_iter=100, learning_rate=.06, max_leaf_nodes=12, min_samples_leaf=300 if q == "peaked" else 1000, l2_regularization=50, max_features=.5, random_state=0, early_stopping=False)
                P[t[te], j[te]] = m.fit(G[tr][:, ok], y[tr]).predict_proba(G[te][:, ok])[:, 1]
            if not np.isfinite(P).any():
                continue
            for who, mask in (("all", None), ("800 biggest", BIG)):
                s = summary(measure(P, Y, h, mask), h, yr)
                rows.append(dict(bucket=b, question=q, who=who, **s))
                print(f"{b:13} {q:8} {who:12} score {s['score']:.1f} | usual {s['usual']:.0f}% | surest 5%: {s['sure5']:.0f}% right (lift {s['lift']:+.1f}, sure {s['lift_sure']:+.1f}, better in {s['years_right']} of {s['years']} years, worst year {s['worst_year']:.0f}%) | surest 1%: {s['sure1']:.0f}%", flush=True)
            np.save(CACHE.replace(".pkl", f"_P_{b.replace(' ', '_')}_{q.replace(' ', '_').replace('%', '')}.npy"), P)
        pd.DataFrame(rows).round(2).to_csv(os.path.join(HERE, "conviction_learner.csv"), index=False)


if __name__ == "__main__":
    {"groups": groups, "singles": singles_, "learn": learner}[sys.argv[1]]()
