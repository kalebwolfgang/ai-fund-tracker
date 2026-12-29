"""THE HUNT OUTSIDE TECH: five helpers, one bench (Kaleb, Dec 29, 2026, 3:21pm). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python swarm_bench.py prep   makes the packs;   python swarm_bench.py judge   the last test

WHY. Everything that works so far works among tech companies. Wanted: a rule that picks winners in another area, so that the account doesn't live and die with tech.
AREAS (of the 1,000 biggest companies of each day, gone ones included): finance (XLF, VNQ) | health (XLV) | energy (XLE, XLB) | consumer (XLP, XLY, VOX) | industry (XLI, XLU).
HELPERS. One an area. They see ONLY 2012 to 2019 and may look at results 20 times each (the bench counts and keeps every look). They think first about what makes companies of that area win, then build rules from the data we have: 147 numbers, the company reports' raw numbers, prices, sizes, contracts, FDA, the Fed rate.
  Not allowed: names of companies or dates in a rule, data from 2020 on, results of ours from 2020 on, choosing by hand.
ACCOUNT. The 10 best by the rule, kept while in the best 25, seven start days, looked at every 21 trading days, 0.15% a trade. Money without a pick sits in the area's own ETFs.
YARDSTICK. The area's own ETFs, each with the share of the money its companies in the list have that day. Then SPY.
EACH HELPER HANDS IN ONE RULE (a function that works on any pack), or none.
LAST TEST, by me, 2020 to 2026, once a rule:
  0  honest: the rule gives the same picks for 2012-19 whether or not the later years are in the pack (else it looks ahead)
  1  PASS = ahead of its own ETFs in 2020-26 AND better than 95 of 100 random teams of the same area there (200)
  2  USEFUL = passed AND, with a quarter of the money next to our tech accounts (half third account's rules, half Kaleb's recipe), the score is higher in 2012-19 AND 2020-26
  Five rules, so about 1 in 4 that a useless one passes test 1's luck part by chance. All results get told, good or bad.
  Weak spot: earlier tests of ours looked at 2020-26 too, and a language model knows how those years went. That's why a rule may only rank companies inside its area, never choose the area."""
import ctypes, json, os, subprocess, sys
import numpy as np, pandas as pd
HERE_S = os.path.dirname(os.path.abspath(__file__)); PK = "/tmp/swarm/"; AREAS = {"finance": ["XLF", "VNQ"], "health": ["XLV"], "energy": ["XLE", "XLB"], "consumer": ["XLP", "XLY", "VOX"], "industry": ["XLI", "XLU"]}; LIMIT = 20
ITEMS = ["revenue", "gross_profit", "cost_of_revenue", "operating_income", "net_income", "operating_cash_flow", "capital_expenditure", "dividends_paid", "share_repurchase", "stock_issued", "research_and_development", "revenue_ago", "net_income_ago", "operating_income_ago", "q_revenue", "q_revenue_ago", "q_revenue_before", "q_revenue_before_ago", "q_net_income", "q_net_income_ago", "q_operating_income", "q_operating_income_ago", "total_assets", "total_assets_ago", "common_equity", "total_equity", "cash_and_equivalents", "long_term_debt", "shares", "shares_ago", "shares_out"]
ptr_ = lambda a: a.ctypes.data_as(ctypes.c_void_p)


class Pack:
    """One area. Days in rows, companies in columns.
    dates (N) | D: the deciding days, as row numbers | ok (N x m): in the list that day | R (N x m) daily returns with dividends | value (N x m) dollars | sic, cik, sym, etf (m) | etf_r {name: N} daily returns of 36 industry ETFs | spy (N) | bench (N)
    P.num("results__sales speeding up")   one of the 147 numbers on the deciding days (len(D) x m), raw; P.names lists them all
    P.raw("revenue")   a number of the newest report (N x m), known that day; ITEMS lists them. Year totals unless q_ (quarter); _ago = a year earlier, _before = the quarter before
    P.at(x)   N x m -> the deciding days | P.rank(x, own=False)   deciding days x m -> 0 to 1 among the list (own=True: among companies of the same ETF); unknown stays nan
    P.group(x, digits=2, need=3)   average of the companies with the same first digits of the SIC code, itself left out | P.back(x, k)   the N x m table k trading days earlier"""
    def __init__(s, area, full=False):
        s.area, d = area, PK + ("LOCKED_" if full else "") + area + "/"; z = pd.read_pickle(d + "meta.pkl"); s.__dict__.update(z); s.ok, s.R, s.value, s.gone = (np.load(d + k + ".npy") for k in ("ok", "R", "value", "gone")); s.F, s.RAW = np.load(d + "numbers.npy", mmap_mode="r"), np.load(d + "raw.npy", mmap_mode="r"); s.N, s.m = s.R.shape; s.OKD = s.ok[s.D]; s.A0 = int(np.searchsorted(s.dates, "2012-01-03"))
    num = lambda s, n: np.where(s.OKD, s.F[s.names.index(n)], np.nan)
    raw = lambda s, n: np.array(s.RAW[ITEMS.index(n)])
    at = lambda s, x: np.where(s.OKD, x[s.D], np.nan)
    back = lambda s, x, k: np.r_[np.full((k, x.shape[1]), np.nan, x.dtype), x[:-k]]

    def rank(s, x, own=False):
        x = np.where(s.OKD & np.isfinite(x), x, np.nan); out = np.full(x.shape, np.nan, np.float32)
        for e in (sorted(set(s.etf)) if own else [None]):
            j = np.flatnonzero(s.etf == e) if own else np.arange(s.m); out[:, j] = pd.DataFrame(x[:, j]).rank(axis=1, pct=True).values
        return out

    def group(s, x, digits=2, need=3):
        g = s.sic // 10 ** (4 - digits); x = np.where(s.OKD, x, np.nan); out = np.full(x.shape, np.nan)
        for k in set(g):
            j = np.flatnonzero(g == k); n = np.isfinite(x[:, j]); t = np.nansum(x[:, j], 1)[:, None] - np.nan_to_num(x[:, j]); c = n.sum(1)[:, None] - n; out[:, j] = np.where(c >= need, t / np.maximum(c, 1), np.nan)
        return out

    def team(s, score, n=10, keep=25, cost=.0015):
        """The money of the team, day by day from the first trading day of 2012."""
        x = np.where(s.OKD & np.isfinite(score), score, -np.inf); o = np.argsort(-x, 1, kind="stable"); pick = np.ascontiguousarray(np.where(np.take_along_axis(x, o, 1) > -np.inf, o, -1).astype(np.int32)); tot = np.zeros(s.N - s.A0); at = {t: i for i, t in enumerate(s.D)}
        for f in range(0, 21, 3):
            row = np.full(s.N, -1, np.int32)
            for t in range(s.A0, s.N - 1):
                if t == s.A0 or (t - s.A0 - 1) % 21 == f: row[t] = at[t]
            out = np.zeros(s.N - s.A0); lib().account(ptr_(s.R), ptr_(s.gone), ptr_(s.bench), s.m, s.A0, s.N - 1, ptr_(row), ptr_(pick), s.m, n, keep, ctypes.c_double(cost), ptr_(out)); tot += out
        return tot / 7

    curve = lambda s, r: np.r_[1, np.cumprod(1 + r[s.A0 + 1:])]


_L = []


def lib():
    if not _L: so = PK + f"account_{os.getpid()}.so"; subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", so, os.path.join(HERE_S, "all_in.c")], check=True); _L.append(ctypes.CDLL(so)); os.remove(so)
    return _L[0]


def against(P, p, b, a, z):
    """Points a year ahead of b, and the score, from a to z."""
    dy = lambda d: int(np.searchsorted(P.dates, d)); i, j = max(dy(a) - 1 - P.A0, 0), min(dy(z) - 1 - P.A0, len(p) - 1); q = 252 / (j - i); d = np.diff(np.log(p[i:j + 1])) - np.diff(np.log(b[i:j + 1])); k = len(d) // 63; y = d[:k * 63].reshape(k, 63).sum(1); return ((p[j] / p[i]) ** q - (b[j] / b[i]) ** q) * 100, y.mean() * 4 / (y.std() * 2) * (len(d) / 252) ** .5


def side(ps, w):
    r = np.array([np.r_[0, p[1:] / p[:-1] - 1] for p in ps]); v = [1.]; w = np.array(w)
    for a in range(1, r.shape[1], 63): v += list(v[-1] * (w @ np.cumprod(1 + r[:, a:a + 63], 1)))
    return np.array(v)


def worst(P, p, b, a="2012-01-03", z="2099"):
    dy = lambda d: int(np.searchsorted(P.dates, d)); i, j = max(dy(a) - 1 - P.A0, 0), min(dy(z) - 1 - P.A0, len(p) - 1); l = np.log(p[i:j + 1]) - np.log(b[i:j + 1]); return (l[252:] - l[:-252]).min() * 100


def randoms(P, spans, k=200):
    f = PK + f"random_{P.area}_{P.N}.npy"
    if not os.path.exists(f):
        B = P.curve(P.bench); a = []
        for q in range(k):
            g = np.random.default_rng(q); x = g.standard_normal((len(P.D), P.m)).astype(np.float32)
            for t in range(1, len(x)): x[t] = .99 * x[t - 1] + .141 * x[t]
            p = P.team(x); a.append([against(P, p, B, *s_)[0] for s_ in spans])
        np.save(f, a)
    return np.load(f)


HALVES = (("2012-01-03", "2016-01-01"), ("2016-01-01", "2020-01-01"), ("2012-01-03", "2020-01-01"))


def look(P, name, why, score, **k):
    """One look at a rule. Counts: 20 an area."""
    f = PK + f"looks_{P.area}.jsonl"; old = [json.loads(q) for q in open(f)] if os.path.exists(f) else []
    if len(old) >= LIMIT: print("20 looks used up, no more."); return None
    p = P.team(score, **k); B, S = P.curve(P.bench), P.curve(P.spy); rn = randoms(P, HALVES); g = [against(P, p, B, *h) for h in HALVES]; gs = [against(P, p, S, *h) for h in HALVES]; mix = side([P.tech, p], [.75, .25]); known = int(np.median((np.isfinite(score) & P.OKD).sum(1)))
    r = dict(look=len(old) + 1, name=name, why=why, known=known, etf=[round(float(v), 2) for q in g for v in q], beats=[round(float((rn[:, i] < g[i][0]).mean()), 2) for i in range(3)], spy=[round(float(v), 2) for q in gs for v in q], worst_etf=round(float(worst(P, p, B))), worst_spy=round(float(worst(P, p, S))), mix=[round(float(v), 2) for v in against(P, mix, S, *HALVES[2])] + [round(float(worst(P, mix, S)))])
    open(f, "a").write(json.dumps(r) + "\n"); t = [against(P, P.tech, S, *HALVES[2]), worst(P, P.tech, S)]
    print(f"look {r['look']} of {LIMIT}: {name} (known for {known} companies a day)\n  against its ETFs, points a year (score): 2012-15 {g[0][0]:+.1f} ({g[0][1]:+.1f}), 2016-19 {g[1][0]:+.1f} ({g[1][1]:+.1f}), all {g[2][0]:+.1f} ({g[2][1]:+.1f}) | beats of random teams {r['beats']} | worst 12 months {r['worst_etf']}\n  against SPY: {gs[0][0]:+.1f}, {gs[1][0]:+.1f}, all {gs[2][0]:+.1f} ({gs[2][1]:+.1f}) | worst {r['worst_spy']}\n  a quarter of the money next to our tech accounts: {r['mix'][0]:+.1f} ({r['mix'][1]:+.1f}), worst {r['mix'][2]} | tech accounts alone {t[0][0]:+.1f} ({t[0][1]:+.1f}), worst {t[1]:.0f}", flush=True)
    return r


def prep():
    import contextlib, io
    g = {"__name__": "x", "__file__": os.path.join(HERE_S, "tech_numbers_why.py")}; src = open(os.path.join(HERE_S, "tech_numbers_why.py")).read(); a = src.index("SCR = {}"); b = src.index('k_ = next(n'); c = src.index("NW = NEW & ~OLD\nfor n, w in"); os.chdir(HERE_S)
    exec(compile(src[:a] + src[b:c] + "\nREC_ = ten(dish_(OLD, raw)); TECH_ = together([go2()['T'], REC_])\n", "why", "exec"), g); tech, N, M = g["TECH_"], g["N"], g["M"]; print("tech accounts", g["line"](g["g6"](tech)), flush=True)
    al = {k: np.array(g[k]) for k in ("R", "GONE", "U", "SPY", "D", "IX", "MONTH_", "DATES")}; meta = g["meta"]; val = np.load("/tmp/allin/value.npy", mmap_mode="r"); files = g["names"](); del g
    src = open(os.path.join(HERE_S, "own_etf.py")).read(); h = {"np": np}; exec(src[src.index("def sector(s):"):src.index("def finer")], h); SEC = np.array([h["sector"](int(s)) for s in meta["SIC"]])
    x = pd.read_csv(os.path.join(HERE_S, "..", "data", "long", "industry_etfs.csv.xz")); px = x.pivot(index="day", columns="etf", values="close"); dv = x.pivot(index="day", columns="etf", values="dividend").fillna(0).astype(float); er = ((px + dv) / px.shift(1) - 1).reindex(al["DATES"]).fillna(0); big = np.load("/tmp/lab_v1_numbers.npy", mmap_mode="r"); end = int(np.searchsorted(al["DATES"], "2020-01-01"))
    for area, es in AREAS.items():
        js = np.flatnonzero(np.isin(SEC, es) & al["U"].any(0)); m = len(js); v = np.array(val[:, js]); v = np.where(v > 0, v, np.nan).astype(np.float32); ok = al["U"][:, js]; D = al["D"]; w = np.stack([np.nansum(np.where(ok[:, SEC[js] == e], v[:, SEC[js] == e], np.nan), 1) for e in es], 1); w = w / np.maximum(w.sum(1, keepdims=True), 1); w = np.r_[w[:1], w[:-1]]; bench = np.where(w.sum(1) > 0, (w * er[es].values).sum(1), er[es[0]].values); ix = al["IX"][js]
        num = np.stack([np.where(ix >= 0, np.load(f, mmap_mode="r")[al["MONTH_"]][:, np.maximum(ix, 0)], np.nan).astype(np.float32) for _, _, f in files]); raw = np.stack([np.array(big[i][:, js], np.float32) for i in range(len(ITEMS))])
        for full, n in ((True, N), (False, end)):
            d = PK + ("LOCKED_" if full else "") + area + "/"; os.makedirs(d, exist_ok=True); Dn = D[D < n]
            for k, y in (("ok", ok[:n]), ("R", np.ascontiguousarray(al["R"][:n, js], np.float32)), ("value", v[:n]), ("gone", np.ascontiguousarray(al["GONE"][:n, js], np.uint8)), ("numbers", num[:, :len(Dn)]), ("raw", raw[:, :n])): np.save(d + k + ".npy", y)
            pd.to_pickle(dict(dates=al["DATES"][:n], D=Dn, sic=np.array(meta["SIC"])[js], cik=np.array([str(c) for c in np.array(meta["CIK"])[js]]), sym=np.array([str(c) for c in np.array(meta["SYM"])[js]]), etf=SEC[js], etf_r={e: er[e].values[:n].copy() for e in er}, spy=al["SPY"][:n].astype(np.float64).copy(), bench=bench[:n].astype(np.float64).copy(), tech=tech[:n - int(np.searchsorted(al["DATES"], "2012-01-03"))], names=[f"{b_}__{n_}" for b_, n_, _ in files]), d + "meta.pkl")
        print(area, m, "companies ever,", int(np.median(ok[D].sum(1))), "on a usual day", {e: int(np.median((ok[D] & (SEC[js] == e)).sum(1))) for e in es}, flush=True)


def judge():
    """The last test. Written before any helper handed in. ALL FIVE = a fifth of the money each, whether passed or not: no choosing, so the fairest single answer."""
    import importlib.util
    LATE = ("2020-01-02", "2099"); EARLY = ("2012-01-03", "2020-01-01"); out = []; ps, bs = [], []
    for area in AREAS:
        sp = importlib.util.spec_from_file_location("r_" + area, os.path.join(HERE_S, "swarm", area + ".py")); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r); n, keep = getattr(r, "N", 10), getattr(r, "KEEP", 25)
        A, P = Pack(area), Pack(area, full=True); a, b = r.score(A), r.score(P); k = len(A.D); top = lambda x, q: [set(np.argsort(-np.where(np.isfinite(z) & o, z, -9e9), kind="stable")[:10]) for z, o in zip(x[:k], q[:k])]; same = np.mean([len(u & v) / 10 for u, v in zip(top(a, A.OKD), top(b, P.OKD))])
        p = P.team(b, n=n, keep=keep); B, S = P.curve(P.bench), P.curve(P.spy); rn = randoms(P, (EARLY, LATE)); e, l = against(P, p, B, *EARLY), against(P, p, B, *LATE); beat = (rn[:, 1] < l[0]).mean(); mix = side([P.tech, p], [.75, .25]); m = [against(P, mix, S, *z) for z in (EARLY, LATE)]; t = [against(P, P.tech, S, *z) for z in (EARLY, LATE)]; ok = l[0] > 0 and beat > .95; use = ok and m[0][1] > t[0][1] and m[1][1] > t[1][1]; ps.append(p); bs.append(B)
        yr = [round(float((p[j] / p[i] - B[j] / B[i]) * 100)) for y in range(2020, 2027) for i, j in [(int(np.searchsorted(P.dates, f"{y}-01-01")) - 1 - P.A0, min(int(np.searchsorted(P.dates, f"{y + 1}-01-01")) - 1 - P.A0, len(p) - 1))]]
        out.append(dict(area=area, n=n, same_picks=round(float(same), 3), etf_12_19=e[0], score_12_19=e[1], etf_20_26=l[0], score_20_26=l[1], beats_random=beat, worst_etf_late=worst(P, p, B, *LATE), spy_20_26=against(P, p, S, *LATE)[0], mix_early=m[0][0], mix_early_score=m[0][1], mix_late=m[1][0], mix_late_score=m[1][1], mix_worst=worst(P, mix, S), PASS=ok, USEFUL=use)); print(area, {k_: (round(float(v), 2) if not isinstance(v, (str, bool, np.bool_)) else v) for k_, v in out[-1].items() if k_ != "area"}, "| years 2020-26 against its ETFs", yr, flush=True)
    five, fb = side(ps, [.2] * 5), side(bs, [.2] * 5); print("ALL FIVE against their ETFs", [tuple(round(float(v), 1) for v in against(P, five, fb, *z)) for z in (EARLY, LATE)], "| against SPY", [tuple(round(float(v), 1) for v in against(P, five, S, *z)) for z in (EARLY, LATE)]); print("tech accounts alone", [tuple(round(float(v), 1) for v in q) for q in t], "worst", round(worst(P, P.tech, S)))
    for w in (.25, .5): x = side([P.tech, five], [1 - w, w]); print(f"with {w:.0%} in all five", [tuple(round(float(v), 1) for v in against(P, x, S, *z)) for z in (EARLY, LATE, ("2012-01-03", "2099"))], "worst", round(worst(P, x, S)))
    pd.DataFrame(out).round(2).to_csv(os.path.join(HERE_S, "swarm", "judge.csv"), index=False)


if __name__ == "__main__" and sys.argv[1:] == ["prep"]: prep()
if __name__ == "__main__" and sys.argv[1:] == ["judge"]: judge()
