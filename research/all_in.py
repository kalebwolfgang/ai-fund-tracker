"""Can the two-team combo be made better with the other buckets? Every bucket, every number, three ways (Dec 28, 2026). SAVED TO GITHUB BEFORE ANY RUN.
   LAB=wide python all_buckets.py features   first;   LAB= python all_in.py prep | LAB=wide python all_in.py line_up | python all_in.py check | test | mix          results: all_in.csv, all_in_best.csv, all_in_mix.csv

BASE. The combo of recheck.py: 30 stocks climbing most + 30 that spend most on research for what they cost, half each, made equal every 63 trading days, 1,000 biggest stocks, 0.15% a trade, seven start days.
NUMBERS. The 147 of all_buckets.py (prices 32, results 34, insiders 20, managers 16 with funds' monthly holdings in it, bets against 13, Congress 17, news 15), each both ways round (high is good, low is good). THREE WAYS:
  third    a third team: the 30 best by the number, a third of the money each
  help     both teams pick by their own rank + half the number's rank (unknown = the middle)
  leave    both teams may not buy or keep the worst 30% by the number (unknown stays)
CHOOSE ON SOME YEARS, JUDGE ON OTHERS. For each bucket the number and way that lifts the combo's score most in the FIRST years is judged on the LATER years, which had no say. A number known by the end of 2014: chosen on 2012-18, judged on 2019-26. A later one (news,
  Congress, shorts, funds): chosen from its first day to the end of 2022, judged on 2023-26. All against the plain combo over the same days.
LUCK. 300 made-up numbers (some change every month, some hardly ever) go through the same thing: it shows how often a useless number lifts the later years as much.
MIX. (a) all the buckets' chosen numbers used as "help" together, at half and at full weight; (b) one by one: start with the combo, add the bucket that lifts the score of the first years most, stop when it adds under 0.1; (c) a learner (small decision trees) that gets
  all 147 numbers, retrained every January on finished years only, guessing which stocks beat the others in the next half year: as third team, as help, alone.
DIALS (can't rank stocks): Fed rate down or up over 3, 6, 12 months, SPY above its 200-day average, SPY swinging more than usual, which team did better in the last half year. When on: 75% strength, 75% research, or half in SPY. Set again every 63 days.
A FIND = later years better than the plain combo by more than 95 of 100 made-up numbers AND also better in the first years. ETF money and our own daily ETF holdings and trend labels can't be tested on the past."""
import ctypes
import glob
import os
import subprocess
import sys

import numpy as np
import pandas as pd

HERE_ = os.path.dirname(os.path.abspath(__file__)); BOX_ = os.environ.get("ALLIN", "/tmp/allin/")
step = sys.argv[1] if __name__ == "__main__" else ""

if step == "prep":
    from lab import *
    os.makedirs(BOX_, exist_ok=True)
    np.save(BOX_ + "R.npy", returns()); np.save(BOX_ + "gone.npy", np.isnan(PRICE)); np.save(BOX_ + "U.npy", universe())
    T, V = table(), value(); P = np.cumsum(LR, 0, dtype=np.float64); S_ = np.cumsum(np.log1p(SPY))[:, None]
    b = lambda k: (P - S_) - np.r_[np.full((k, M), np.nan), (P - S_)[:-k]]
    year = np.r_[np.full((21, M), np.nan), b(231)[:-21]]; above = P - pd.DataFrame(P).rolling(200).mean().values
    np.save(BOX_ + "strength.npy", mean_rank([year, b(126), above], 3).astype(np.float32))
    np.save(BOX_ + "research.npy", rk(np.where(T["research_and_development"] > 0, T["research_and_development"], np.nan) / V).astype(np.float32))
    pd.to_pickle(dict(KS=list(KS), DATES=list(DATES), SPY=np.array(SPY), YEAR=np.array(YEAR), COST=COST, CIK=list(CIK), SIC=CO.sic.fillna(0).astype(int).values, SYM=CO.symbol.tolist()), BOX_ + "meta.pkl"); np.save(BOX_ + "value.npy", np.nan_to_num(value(), nan=-1).astype(np.float32))
    if len(sys.argv) > 2:                      # prep next: the 1,001st to 2,000th biggest instead
        o = np.where(universe(), value(), np.nan); q = pd.DataFrame(-o).rank(axis=1).values; np.save(BOX_ + "U.npy", (q > 1000) & (q <= 2000))
    sys.exit()
if step == "line_up":
    from all_buckets import BOX, DAYS, KS
    m = pd.read_pickle(BOX_ + "meta.pkl"); at_ = {k: j for j, k in enumerate(KS)}
    np.save(BOX_ + "ix.npy", np.array([at_.get(k, -1) for k in m["KS"]])); np.save(BOX_ + "days.npy", DAYS); sys.exit()

meta = pd.read_pickle(BOX_ + "meta.pkl"); DATES, SPY, YEAR = np.array(meta["DATES"]), meta["SPY"].astype(np.float64), meta["YEAR"]
R, GONE, U, IX, DAYS = np.load(BOX_ + "R.npy"), np.load(BOX_ + "gone.npy").astype(np.uint8), np.load(BOX_ + "U.npy"), np.load(BOX_ + "ix.npy"), np.load(BOX_ + "days.npy")
R, GONE = np.ascontiguousarray(R, np.float32), np.ascontiguousarray(GONE); N, M = R.shape
day = lambda d: int(np.searchsorted(DATES, d)); A0 = day("2012-01-03")
SO = "/tmp/allin/account.so"; subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", SO, os.path.join(HERE_, "all_in.c")], check=True); LIB = ctypes.CDLL(SO)
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)

# the days on which anything is decided, and the stocks that can be bought then
OFF = list(range(0, 21, 3)); when = {o: [t for t in range(A0, N - 1) if t == A0 or (t - A0 - 1) % 21 == o] for o in OFF}
D = np.array(sorted({t for v in when.values() for t in v})); W = int(U[D].sum(1).max()); COL = np.full((len(D), W), -1, np.int32)
for i, t in enumerate(D):
    c = np.where(U[t])[0]; COL[i, :len(c)] = c
ON = COL >= 0; at_day = {t: i for i, t in enumerate(D)}; ROW = {}
for o in OFF:
    ROW[o] = np.full(N, -1, np.int32)
    for t in when[o]:
        ROW[o][t] = at_day[t]
MONTH_ = np.searchsorted(DAYS, D, side="right") - 1
pct = lambda x: pd.DataFrame(np.where(ON, x, np.nan)).rank(axis=1, pct=True).values.astype(np.float32)
small = lambda x: pct(x[D[:, None], np.maximum(COL, 0)])
S, RS = small(np.load(BOX_ + "strength.npy", mmap_mode="r")), small(np.load(BOX_ + "research.npy", mmap_mode="r"))


def feature(x):
    """A number worked out every 21 days -> its rank among the stocks that can be bought, on every deciding day."""
    j = IX[np.maximum(COL, 0)]
    return pct(np.where(j >= 0, x[MONTH_[:, None], np.maximum(j, 0)], np.nan))


def team(score, n=30, keep=90, cost=None):
    """One team's money, day by day, the average of seven start days (like run() in lab.py)."""
    s = np.where(np.isfinite(score), score, -np.inf); o = np.argsort(-s, 1, kind="stable"); pick = np.where(np.take_along_axis(s, o, 1) > -np.inf, np.take_along_axis(COL, o, 1), -1).astype(np.int32)
    pick = np.ascontiguousarray(pick); tot = np.zeros(N - A0)
    for f in OFF:
        out = np.zeros(N - A0)
        LIB.account(ptr(R), ptr(GONE), ptr(SPY), M, A0, N - 1, ptr(ROW[f]), ptr(pick), W, n, keep, ctypes.c_double(cost or meta["COST"]), ptr(out)); tot += out
    return tot / len(OFF)


def together(ps, share=None):
    """Teams side by side, evened out every 63 days; share(t) can set other parts."""
    r = np.array([np.r_[0, p[1:] / p[:-1] - 1] for p in ps]); v = [1.]
    for a in range(1, r.shape[1], 63):
        w = np.full(len(ps), 1 / len(ps)) if share is None else share(a - 1)
        v += list(v[-1] * (w @ np.cumprod(1 + r[:, a:a + 63], 1)))
    return np.array(v)


SP = np.r_[1, np.cumprod(1 + SPY[A0 + 1:N])]


def grade(p, a, b):
    """Yearly points ahead of SPY, and the score, from day a to b."""
    i, j = max(day(a) - 1 - A0, 0), day(b) - 1 - A0; j = min(j, len(p) - 1); q = 252 / (j - i)
    d = np.diff(np.log(p[i:j + 1])) - np.diff(np.log(SP[i:j + 1])); k = len(d) // 63; z = d[:k * 63].reshape(k, 63).sum(1)
    return ((p[j] / p[i]) ** q - (SP[j] / SP[i]) ** q) * 100, z.mean() * 4 / (z.std() * 2) * (len(d) / 252) ** .5


def ways(x):
    h = np.where(np.isfinite(x), x, .5)
    if (np.isfinite(x) & ON).sum(1)[len(D) // 2:].mean() < 40:
        return {}
    return {"third": together([ST, RT, team(x)]), "help": together([team(pct(S) + .5 * h), team(pct(RS) + .5 * h)]), "leave": together([team(np.where(h > .3, S, np.nan)), team(np.where(h > .3, RS, np.nan))])}


ST, RT = team(S), team(RS); BASE = together([ST, RT])


def names():
    return [(os.path.basename(f).split("__")[0], os.path.basename(f).split("__")[1][:-4], f) for f in sorted(glob.glob("/tmp/lab_wide_features/*.npy"))]


def span(x):
    """First years and later years of a number: ((from, to), (from, to))."""
    known = (np.isfinite(x) & ON).sum(1) >= 100; first = DATES[D[np.argmax(known)]] if known.any() else "2099"
    if first <= "2014-12-31":
        return (max(first, "2012-01-03"), "2019-01-01"), ("2019-01-01", "2027-01-01")
    return (first, "2023-01-01"), ("2023-01-01", "2027-01-01")


def lift(p, sp):
    out = []
    for a, b in sp:
        (e, s), (e0, s0) = grade(p, a, b), grade(BASE, a, b); out += [e - e0, s - s0]
    return out


def made_up(i, k=24):
    q = np.random.default_rng(1000 + i); rho = [0, .7, .95, .995][i % 4]; z = q.standard_normal((len(DAYS), int(IX.max()) + 1)).astype(np.float32)
    for t in range(1, len(z)):
        z[t] = rho * z[t - 1] + (1 - rho ** 2) ** .5 * z[t]
    return z


if step == "check":
    old = pd.read_csv(os.path.join(HERE_, "recheck.csv")); print(old[["name", "old", "new", "all", "score"]].to_string(index=False))
    for n, p in (("strength", ST), ("research", RT), ("TWO TEAMS", BASE)):
        print(n, [round(v, 2) for a, b in (("2012-01-03", "2020-01-01"), ("2020-01-01", "2027-01-01"), ("2012-01-03", "2027-01-01")) for v in grade(p, a, b)])

if step == "test":
    rows = []
    for b, n, f in names():
        x = feature(np.load(f, mmap_mode="r")); sp = span(x)
        if sp[0][0] >= "2021":
            print("too new:", b, n, sp[0][0], flush=True); continue
        for d, y in (("high", x), ("low", 1 - x)):
            for w, p in ways(y).items():
                e1, s1, e2, s2 = lift(p, sp); ga = grade(p, "2012-01-03", "2027-01-01"); rows.append((b, n, d, w, sp[0][0], sp[0][1][:4], e1, s1, e2, s2, *ga))
        print(b, n, len(rows), flush=True)
    c = ["bucket", "number", "good_is", "way", "known_from", "judged_from", "first_points", "first_score", "later_points", "later_score", "all_points", "all_score"]
    pd.DataFrame(rows, columns=c).round(2).to_csv(os.path.join(HERE_, "all_in.csv"), index=False); luck = []
    for i in range(300):
        for w, p in ways(feature(made_up(i))).items():
            for k, sp in (("2019", (("2012-01-03", "2019-01-01"), ("2019-01-01", "2027-01-01"))), ("2023", (("2018-01-02", "2023-01-01"), ("2023-01-01", "2027-01-01")))):
                luck.append((i, w, k, *lift(p, sp)))
    pd.DataFrame(luck, columns=["i", "way", "judged_from", *c[6:10]]).round(3).to_csv(os.path.join(HERE_, "all_in_luck.csv"), index=False); step = "best"

if step == "best":
    r, l = pd.read_csv(os.path.join(HERE_, "all_in.csv"), dtype={"judged_from": str}), pd.read_csv(os.path.join(HERE_, "all_in_luck.csv"), dtype={"judged_from": str}); out = []
    for (b, y), g in r.groupby(["bucket", "judged_from"]):
        k = g.loc[g.first_score.idxmax()]; z = l[(l.way == k.way) & (l.judged_from == y)]
        out.append(dict(k, tried=len(g), beats_made_up=round((z.later_score < k.later_score).mean() * 100), share_up_later=round((g.later_score > 0).mean() * 100)))
    o = pd.DataFrame(out); o.to_csv(os.path.join(HERE_, "all_in_best.csv"), index=False); print(o.drop(columns=["known_from"]).to_string(index=False))
    print("made-up numbers, later years, change in points and score:"); print(l.groupby(["judged_from", "way"])[["later_points", "later_score"]].describe(percentiles=[.05, .5, .95]).round(2).to_string())

if step == "mix":
    best = pd.read_csv(os.path.join(HERE_, "all_in.csv"), dtype={"judged_from": str}); F_ = {(b, n): f for b, n, f in names()}; rows = []
    full = lambda x: feature(np.load(x, mmap_mode="r")); P2 = (("2012-01-03", "2019-01-01"), ("2019-01-01", "2027-01-01"), ("2023-01-01", "2027-01-01"), ("2012-01-03", "2027-01-01"))

    def tell(name, p):
        g = [v for a, b in P2 for v in grade(p, a, b)]; y = [((p[j] / p[i]) - (SP[j] / SP[i])) * 100 for g_ in range(2012, 2027) for i, j in [(max(day(f"{g_}-01-01") - 1 - A0, 0), min(day(f"{g_ + 1}-01-01") - 1 - A0, len(p) - 1))]]
        lr = np.log(p) - np.log(SP); w12 = (lr[252:] - lr[:-252]).min() * 100; won = sum(v > 0 for v in y)
        rows.append((name, *g, won, w12)); print(f"{name:58} 2012-18 {g[0]:+5.1f} (score {g[1]:+.1f}) | 2019-26 {g[2]:+5.1f} ({g[3]:+.1f}) | 2023-26 {g[4]:+5.1f} | all {g[6]:+5.1f} ({g[7]:+.1f}) | won {won} of 15 | worst 12 months {w12:+.0f} | " + " ".join(f"{k + 12}:{v:+.0f}" for k, v in enumerate(y)), flush=True)
    tell("the combo as it is", BASE)
    pick_ = {}
    for b, g in best[best.way == "help"].groupby("bucket"):
        k = g.loc[g.first_score.idxmax()]; x = full(F_[(b, k.number)]); x = np.where(np.isfinite(x), x, .5); pick_[b] = x if k.good_is == "high" else 1 - x; print("  help from", b, "=", k.good_is, k.number)
    allh = np.mean(list(pick_.values()), 0)
    for w in (.5, 1.):
        tell(f"(a) all buckets help, weight {w}", together([team(pct(S) + w * pct(allh)), team(pct(RS) + w * pct(allh))]))
    first = lambda p: grade(p, "2012-01-03", "2019-01-01")[1]
    cand = {b: (g.loc[g.first_score.idxmax()]) for b, g in best[best.judged_from == "2019"].groupby("bucket")}; h, leave, third, used, now = 0, np.ones((len(D), W), bool), [], [], first(BASE)

    def build(h, leave, third):
        return together([team(np.where(leave, pct(S) + .5 * h, np.nan)), team(np.where(leave, pct(RS) + .5 * h, np.nan))] + third)
    while cand:
        t = {}
        for b, k in cand.items():
            x = full(F_[(b, k.number)]); x = x if k.good_is == "high" else 1 - x; u = np.where(np.isfinite(x), x, .5)
            t[b] = (h + u, leave, third) if k.way == "help" else (h, leave & (u > .3), third) if k.way == "leave" else (h, leave, third + [team(x)])
        s = {b: first(build(*v)) for b, v in t.items()}; b = max(s, key=s.get)
        if s[b] < now + .1:
            break
        (h, leave, third), now = t[b], s[b]; used.append(b); k = cand.pop(b); tell(f"(b) + {b}: {k.way}, {k.good_is} {k.number}"[:58], build(h, leave, third))
    # (c) the learner with everything
    from sklearn.ensemble import HistGradientBoostingRegressor
    cum = np.cumsum(np.log1p(np.clip(R, -.95, 5)), 0, dtype=np.float64); g_ = U[DAYS] & (IX >= 0)[None, :]; ii, jj = np.where(g_); X = np.empty((len(ii), len(F_)), np.float32)
    for q, f in enumerate(F_.values()):
        X[:, q] = np.load(f, mmap_mode="r")[ii, IX[jj]]
    t0 = DAYS[ii]; done = t0 + 127 < N; y = np.full(len(ii), np.nan); y[done] = cum[t0[done] + 127, jj[done]] - cum[t0[done] + 1, jj[done]]; y = pd.Series(y).groupby(ii).rank(pct=True).values
    out = np.full((len(DAYS), int(IX.max()) + 1), np.nan, np.float32)
    for yr in range(2013, 2027):
        a = day(f"{yr}-01-01"); tr = done & (t0 + 127 < a); te = (YEAR[t0] == yr)
        m = HistGradientBoostingRegressor(max_iter=150, learning_rate=.05, max_leaf_nodes=16, min_samples_leaf=400, l2_regularization=10, max_features=.3, random_state=0); c_ = np.isfinite(X[tr]).sum(0) > 2000; m.fit(X[tr][:, c_], y[tr]); out[ii[te], IX[jj[te]]] = m.predict(X[te][:, c_])
    x = feature(out); u = np.where(np.isfinite(x), x, .5)
    tell("(c) learner with all 147 numbers, alone", team(x)); w = ways(x); tell("(c) learner as third team", w["third"]); tell("(c) learner as help", w["help"]); tell("(c) learner: leave out its worst 30%", w["leave"])
    # dials
    f = pd.read_csv(os.path.join(HERE_, "..", "data", "long", "fed_rate.csv")).set_index("day"); r = f.high.fillna(f.rate); r = r.reindex(sorted(set(r.index) | set(DATES))).ffill().reindex(DATES).values
    lv = np.cumsum(np.log1p(SPY)); sd = pd.Series(SPY).rolling(63).std(); up = lambda p, k: np.r_[np.full(k, np.nan), np.log(p[k:] / p[:-k])]; a_, b_ = up(ST, 126), up(RT, 126); on = {}
    for n, k in (("3 months", 63), ("6 months", 126), ("year", 252)):
        c = r - np.r_[np.full(k, np.nan), r[:-k]]; on[f"Fed rate down in a {n}"], on[f"Fed rate up in a {n}"] = c < 0, c > 0
    on["SPY under its 200 days"] = lv < pd.Series(lv).rolling(200).mean().values; on["SPY swings more than usual"] = (sd > sd.rolling(756, min_periods=200).median()).values; on["strength did better in the last half year"] = np.r_[np.zeros(A0, bool), a_ > b_]
    for n, z in on.items():
        for act, w in (("75% strength", (.75, .25, 0)), ("75% research", (.25, .75, 0)), ("half in SPY", (.25, .25, .5))):
            tell(f"dial: {n}: {act}"[:58], together([ST, RT, SP], lambda t: np.array(w if z[A0 + t] else (.5, .5, 0))))
    pd.DataFrame(rows, columns=["name", "points_2012_18", "score_2012_18", "points_2019_26", "score_2019_26", "points_2023_26", "score_2023_26", "points_all", "score_all", "won", "worst12"]).round(2).to_csv(os.path.join(HERE_, "all_in_mix.csv"), index=False)

if step == "closer":
    """After seeing the results (so weaker proof): news as help and managers' average weight as "leave" came out best over all years. Are they better than made-up numbers over ALL years, at other strengths, and with other start years?"""
    F_ = {(b, n): f for b, n, f in names()}; full = lambda b, n: feature(np.load(F_[(b, n)], mmap_mode="r")); rows = []
    P3 = (("2012-01-03", "2018-01-02"), ("2018-01-02", "2023-01-01"), ("2023-01-01", "2027-01-01"), ("2012-01-03", "2027-01-01"))

    def tell(name, p, quiet=False):
        g = [v for a, b in P3 for v in grade(p, a, b)]; y = [((p[j] / p[i]) - (SP[j] / SP[i])) * 100 for g_ in range(2012, 2027) for i, j in [(max(day(f"{g_}-01-01") - 1 - A0, 0), min(day(f"{g_ + 1}-01-01") - 1 - A0, len(p) - 1))]]
        lr = np.log(p) - np.log(SP); w12 = (lr[252:] - lr[:-252]).min() * 100; won = sum(v > 0 for v in y)
        if not quiet:
            rows.append((name, *g, won, w12)); print(f"{name:62} 2012-17 {g[0]:+5.1f} | 2018-22 {g[2]:+5.1f} | 2023-26 {g[4]:+5.1f} | all {g[6]:+5.1f} (score {g[7]:+.1f}) | won {won} | worst 12 months {w12:+.0f} | " + " ".join(f"{k + 12}:{v:+.0f}" for k, v in enumerate(y)), flush=True)
        return g
    c = lambda x: np.where(np.isfinite(x), x, .5)
    mix = lambda h, w, l=None, q=.3: together([team(np.where((l > q) if l is not None else ON, pct(z) + w * h, np.nan)) for z in (S, RS)])
    tell("the combo as it is", BASE); aw = c(full("managers", "average weight")); nw = {n: c(full("news", "named in the story, " + n)) for n in ("week", "month", "3 months", "year")}; m4 = np.mean(list(nw.values()), 0)
    for w in (.1, .25, .5, 1.):
        tell(f"news (4 windows together) as help, weight {w}", mix(m4, w))
    for q in (.1, .2, .3, .4, .5):
        tell(f"leave out the {q:.0%} with the lowest average weight at managers", mix(0 * aw, 0, aw, q))
    for w, q in ((.25, .3), (.5, .3), (.25, .2)):
        tell(f"both: news {w}, leave {q:.0%}", mix(m4, w, aw, q))
    fin = {k: np.isfinite(full(*k)) for k in (("news", "named in the story, year"), ("managers", "average weight"))}; g1, g2, g3 = [], [], []
    for i in range(200):
        z = feature(made_up(i)); a, b = np.where(fin[("news", "named in the story, year")], c(z), .5), np.where(fin[("managers", "average weight")], c(z), .5)
        g1.append(tell("", mix(a, .25), True)); g2.append(tell("", mix(0 * b, 0, b, .3), True))
    for n, g in (("made-up number as help .25, known on the same days as the news", g1), ("made-up number as leave 30%, known on the same days as managers", g2)):
        g = np.array(g); print(f"{n}: all years points middle {np.median(g[:, 6]):+.1f}, best 5% {np.quantile(g[:, 6], .95):+.1f}, best {g[:, 6].max():+.1f}; score middle {np.median(g[:, 7]):+.1f}, best 5% {np.quantile(g[:, 7], .95):+.1f}, best {g[:, 7].max():+.1f}")
    pd.DataFrame(rows, columns=["name", "points_2012_17", "score_2012_17", "points_2018_22", "score_2018_22", "points_2023_26", "score_2023_26", "points_all", "score_all", "won", "worst12"]).round(2).to_csv(os.path.join(HERE_, "all_in_closer.csv"), index=False)

if step == "attack":
    """Trying to break the two helpers: old news and old manager reports, only a stand-in for size, only because of which names are known, other numbers of stocks, dearer trades. LAB= first saves value.npy."""
    F_ = {(b, n): f for b, n, f in names()}; raw = lambda b, n: np.load(F_[(b, n)]); rows = []; c = lambda x, u=.5: np.where(np.isfinite(x), x, u)
    late = lambda x, k: np.r_[np.full((k, x.shape[1]), np.nan, np.float32), x[:-k]] if k else x
    NW = [raw("news", "named in the story, " + n) for n in ("week", "month", "3 months", "year")]; AW = raw("managers", "average weight"); P3 = (("2012-01-03", "2018-01-02"), ("2018-01-02", "2023-01-01"), ("2023-01-01", "2027-01-01"), ("2012-01-03", "2027-01-01"))
    news_ = lambda k=0, u=.5: np.mean([c(feature(late(x, k)), u) for x in NW], 0); aw_ = lambda k=0, u=.5: c(feature(late(AW, k)), u)
    def go(h, w, l=None, q=.2, **k): return together([team(np.where((l > q) if l is not None else ON, pct(z) + w * h, np.nan), **k) for z in (S, RS)])
    def tell(name, p):
        g = [v for a, b in P3 for v in grade(p, a, b)]; lr = np.log(p) - np.log(SP); rows.append((name, *g, (lr[252:] - lr[:-252]).min() * 100)); print(f"{name:62} 2012-17 {g[0]:+5.1f} | 2018-22 {g[2]:+5.1f} | 2023-26 {g[4]:+5.1f} | all {g[6]:+5.1f} (score {g[7]:+.1f}) | worst 12 months {rows[-1][-1]:+.0f}", flush=True)
    n0, a0_ = news_(), aw_()
    tell("the combo as it is", BASE); tell("news .25 + leave out 20%", go(n0, .25, a0_))
    for k in (1, 3, 6):
        tell(f"news {k} months older", go(news_(k), .25))
    for k in (1, 3, 6):
        tell(f"manager reports {k} months older", go(0 * a0_, 0, aw_(k)))
    V_ = pct(np.load(BOX_ + "value.npy", mmap_mode="r")[D[:, None], np.maximum(COL, 0)]); nk, ak = np.isfinite(feature(NW[3])), np.isfinite(feature(AW))
    tell("SIZE in place of the news (same days)", go(np.where(nk, V_, .5), .25)); tell("SIZE in place of managers (same days)", go(0 * V_, 0, np.where(ak, V_, .5)))
    nr = lambda x: pct(np.where(np.isfinite(x), x, np.nan))
    def beyond(x, known):                                                                                       # the number against stocks of the same size (tenths)
        out = np.full(x.shape, .5, np.float32); g = np.minimum((np.nan_to_num(V_) * 10).astype(int), 9)
        for i in range(10):
            r = pd.DataFrame(np.where(known & ON & (g == i), x, np.nan)).rank(axis=1, pct=True).values; out = np.where(np.isfinite(r), r, out)
        return out
    tell("news against stocks of the same size", go(beyond(n0, nk), .25)); tell("managers' weight against stocks of the same size", go(0 * a0_, 0, beyond(a0_, ak)))
    tell("news: only known or not", go(np.where(nk, .75, .25), .25)); tell("news: unknown counts as least", go(news_(0, 0.), .25)); tell("news: unknown counts as most", go(news_(0, 1.), .25))
    tell("news the other way round", go(1 - n0, .25)); tell("leave out the 20% with the HIGHEST weight", go(0 * a0_, 0, 1 - a0_))
    for z, nm in ((0, "climbing team only"), (1, "research team only")):
        pair = [ST, RT]; pair[z] = team(np.where(a0_ > .2, pct((S, RS)[z]) + .25 * n0, np.nan)); tell("both helpers in the " + nm, together(pair))
    for n, kp in ((15, 45), (20, 60), (50, 150)):
        tell(f"{n} stocks a team: as it is", together([team(S, n, kp), team(RS, n, kp)])); tell(f"{n} stocks a team: with both", go(n0, .25, a0_, n=n, keep=kp))
    tell("0.4% a trade: as it is", together([team(S, cost=.004), team(RS, cost=.004)])); tell("0.4% a trade: with both", go(n0, .25, a0_, cost=.004))
    pd.DataFrame(rows, columns=["name", "points_2012_17", "score_2012_17", "points_2018_22", "score_2018_22", "points_2023_26", "score_2023_26", "points_all", "score_all", "worst12"]).round(2).to_csv(os.path.join(HERE_, "all_in_attack.csv"), index=False)
