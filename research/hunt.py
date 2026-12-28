"""The hunt for 7+ points a year over SPY with a score above 3 (Kaleb's target, Dec 28, 2026). THIS LIST WAS SAVED TO GITHUB BEFORE ANY RUN.     cd research && python hunt.py learn | trade       results: hunt.csv

WHAT IS TRADED. A learner (many small decision trees, scikit-learn, no AI service) gets a bucket's numbers and learns ONLY from the years before; it is retrained every January and then ranks stocks through that year. So every
year traded is one it never saw. Pretend account as in lab.py: the N best, equal money, looked at every 21 days, a stock stays while in the best 3N, bought one day later, 0.15% on every trade, gone companies included, against SPY.
SCORE = yearly edge over SPY / its yearly swing x square root of the years. Traded from January 2014 (three years to learn first).

SECOND RUN. In the first run "more shares than a year ago" was multiplied by future splits by mistake (lab.py), and the learner used it: +6.3 for the main version, +12.3 with 20 stocks, all worthless. Fixed, same list run again.
KNOWN BEFORE THIS RUN: all_buckets.py showed that company results rank the 800 biggest stocks best, and I saw that before writing this list. The learner itself never sees the future, but choosing this bucket and "the 800 biggest" did.
So the main version is fixed here, one, before running: RESULTS, target 3 months and 1 year averaged, 800 biggest, 50 stocks. Everything else is to see whether it is an island.
CONTROLS: the same learner on scrambled numbers (10 times), random stocks from the same 800, and the simple average of five plain numbers with no learning.
"""
import sys
from all_buckets import *

STORE = CACHE.replace(".pkl", "_hunt.pkl")
yr = YEAR[DAYS]
PLAIN = ["buybacks against price", "research against price", "operating profit on assets", "free cash against price", "gross profit against price"]


def learn(X, Y, h, use, seed=0, scramble=False, first=2014, **k):
    """Ranks for every sample day from a learner that only saw returns finished before that January."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    t, j = np.where(use)
    F = np.stack([x[t, j] for x in X], 1)
    if scramble:
        g = np.random.default_rng(seed)
        for a in np.unique(t):
            q = np.where(t == a)[0]
            F[q] = F[g.permutation(q)]
    y0 = Y[t, j]
    y = (pd.Series(y0).groupby(t).rank(pct=True) - .5).values
    P = np.full((len(DAYS), M), np.nan, np.float32)
    for Yr in range(first, 2027):
        te, tr = yr[t] == Yr, (DAYS[t] + 1 + h < DAYS[yr == Yr].min()) & np.isfinite(y0)
        ok = np.array([np.isfinite(F[tr, q]).any() for q in range(F.shape[1])])
        m = HistGradientBoostingRegressor(**{**dict(max_iter=120, learning_rate=.05, max_leaf_nodes=12, min_samples_leaf=1500, l2_regularization=50, max_features=.5, random_state=seed), **k})
        P[t[te], j[te]] = m.fit(F[tr][:, ok], y[tr]).predict(F[te][:, ok])
    return P


def everything():
    V = value()[DAYS]
    Y1 = [LATER[i][DAYS] for i in range(5)]; Y0 = size_later()
    ok = CELL[DAYS] >= 0
    order = (-np.where(ok, np.nan_to_num(V), -1)).argsort(1).argsort(1)
    f = {b: files(b) for b in ("results", "prices", "managers", "insiders", "against")}
    L = lambda b: list(b.values())
    known = lambda b: ok & (np.sum([np.isfinite(x) for x in b.values()], 0) >= len(b) // 4)
    P = {"order": order}
    R = f["results"]
    P["results 3m"] = np.mean([learn(L(R), Y1[2], 63, known(R), s) for s in range(3)], 0); print("1", flush=True)
    P["results 1y"] = np.mean([learn(L(R), Y1[4], 252, known(R), s) for s in range(3)], 0); print("2", flush=True)
    big = known(R) & (order < 1500)
    P["results, learned on the 1,500 biggest only"] = np.mean([learn(L(R), Y1[i], h, big, s, min_samples_leaf=600) for i, h in ((2, 63), (4, 252)) for s in range(2)], 0); print("3", flush=True)
    noR = {k: x for k, x in R.items() if "research" not in k}
    P["results without research spending"] = np.mean([learn(L(noR), Y1[i], h, known(R), 0) for i, h in ((2, 63), (4, 252))], 0); print("4", flush=True)
    RP = {**R, **{"p " + k: x for k, x in f["prices"].items()}}
    P["results + prices"] = np.mean([learn(L(RP), Y0[i], h, known(R), 0) for i, h in ((2, 63), (4, 252))], 0); print("5", flush=True)
    RI = {**R, **{"i " + k: x for k, x in f["insiders"].items()}, **{"m " + k: x for k, x in f["managers"].items()}}
    P["results + insiders + managers"] = np.mean([learn(L(RI), Y1[i], h, known(R), 0) for i, h in ((2, 63), (4, 252))], 0); print("6", flush=True)
    for s in range(10):
        P[f"scrambled {s}"] = learn(L(R), Y1[2], 63, known(R), s, scramble=True, max_iter=60)
    P["plain five"] = np.nanmean(np.stack([R[k] for k in PLAIN]), 0)
    P["strength"] = np.nanmean(np.stack([f["prices"][k] for k in ("year without the last month", "last 6 months", "above its 200 days")]), 0)
    dc = f["against"].get("FINRA days to buy them back")
    P["few days to buy back"] = 1 - dc if dc is not None else None
    with open(STORE, "wb") as h:
        pickle.dump(P, h)


def spread_out(x):
    """Sample days to every day (a ranking holds until the next one)."""
    out = np.full((N, M), np.nan, np.float32)
    for i, d in enumerate(DAYS):
        out[d:DAYS[i + 1] if i + 1 < len(DAYS) else N] = x[i]
    return out


def trade():
    P = pickle.load(open(STORE, "rb"))
    order, rows = P["order"], []
    pct = lambda x, n: pd.DataFrame(np.where(order < n, x, np.nan)).rank(axis=1, pct=True).values
    start = "2014-01-15"

    def go(name, x, n=800, stocks=50, **k):
        s = spread_out(pct(x, n))
        a = day(start)
        p = np.mean([account(s, a, n=stocks, keep=3 * stocks, off=o, **k) for o in (0, 7, 14)], 0)
        g = show(name, p, a)
        rows.append(dict(name=name, **{c: round(float(g[c]), 2) for c in ("old", "new", "all", "won", "years", "score", "worst12", "drop")}, turnover=round(account.turn, 1)))
        return p
    main = (pct(P["results 3m"], 4000) + pct(P["results 1y"], 4000)) / 2
    print("THE MAIN VERSION, fixed before running"); acc = {"main": go("RESULTS, 800 biggest, 50 stocks", main)}
    print("\nIS IT AN ISLAND?")
    for n in (300, 500, 1000, 1500):
        go(f"the {n} biggest", main, n)
    for q in (20, 30, 80, 120):
        go(f"{q} stocks", main, stocks=q)
    go("target 3 months only", P["results 3m"]); go("target 1 year only", P["results 1y"]); go("twice the cost", main, cost=.003); go("looked at every quarter", main, step=63); go("never more than 8 from one industry", main, sector_cap=8)
    for k in ("results, learned on the 1,500 biggest only", "results without research spending", "results + prices", "results + insiders + managers", "plain five", "strength"):
        acc[k] = go(k, P[k])
    ra = lambda x: pct(x, 800)
    go("MIX results + strength", ra(main) + ra(P["strength"])); go("MIX results, never the weakest third by climb", np.where(ra(P["strength"]) > .33, main, np.nan))
    if P["few days to buy back"] is not None:
        d = ra(P["few days to buy back"])
        go("MIX results + few days to buy back (from 2018)", ra(main) + np.where(np.isfinite(d), d, .5)); go("few days to buy back alone (SPY before 2018)", P["few days to buy back"])
    print("\nCONTROLS")
    c = [go(f"scrambled {s}", P[f"scrambled {s}"]) for s in range(10)]
    r = []
    for s in range(30):
        q = spread_out(pct(np.random.default_rng(s).random((1, M)).repeat(len(DAYS), 0), 800))
        g = grade(np.mean([account(q, day(start), n=50, keep=150, off=o) for o in (0, 10)], 0), day(start)); r.append((g["all"], g["score"]))
    r = np.array(r); print(f"30 random accounts: middle {np.median(r[:, 0]):+.1f}, best {r[:, 0].max():+.1f}, best score {r[:, 1].max():+.1f}")
    a = day(start)
    for e in ("QQQ", "RSP", "QUAL"):
        show(e, np.r_[1, np.cumprod(1 + ETFS[e].fillna(0).values[a + 1:])], a)
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "hunt.csv"), index=False)
    s = spread_out(pct(main, 800))
    for d in ("2016-06-30", "2020-06-30", "2024-06-28", DATES[-1]):
        t = min(day(d), N - 1); o = np.argsort(-np.nan_to_num(s[t], nan=-1))[:30]
        print(d, " ".join(str(CO.symbol.iloc[j]) for j in o))


if __name__ == "__main__":
    {"learn": everything, "trade": trade}[sys.argv[1]]()
