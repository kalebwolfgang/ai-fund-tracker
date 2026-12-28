"""The buckets that are not about single stocks: the Fed's rate, money going in and out of ETFs, and our own trends (Dec 28, 2026). THE LIST WAS SAVED TO GITHUB BEFORE ANY RUN.
   cd research && python market_buckets.py          results: market_buckets.csv         same yardstick as all_buckets.py (LINK, SURE)

FED: the rate since 2010. (a) Does the change of the last 3, 6 or 12 months, or the level, say how SPY does next? (b) Which kinds of stocks do better while it falls, stands still or rises (last 6 months)?
There were only a few rising and falling stretches, so SURE is shown with those stretches in mind: a result needs to hold in most of them.
ETF MONEY: State Street and VanEck publish shares outstanding back to each fund's start. More shares = money came in. Does it say which fund does better next? Known two trading days later. Since 2010 where prices go back, else 2017.
The daily holdings of the active ETFs start in mid-December 2026: too short for any score. Their nearest twin with history, the monthly reports of active funds since 2019, is in all_buckets.py ("FUNDS ...").
TRENDS: three ways to group stocks. (1) our 315 trends, made in December 2026, so they know which themes became big: read their score as too good. (2) groups found from past prices only, made new every 63 days: no hindsight.
(3) the SEC's industry codes. For each: does a group's climb over a month, 3, 6 or 12 months, or the share of its stocks above their 50 days, say how the group does next? And does a stock's lead over its group carry on?
"""
import sys
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
import all_buckets as A
from all_buckets import *

rows = []
H = list(SPANS.values())
cum = np.cumsum(LR, 0, dtype=np.float64).astype(np.float32)
S = np.cumsum(np.log1p(SPY))


def fed():
    f = pd.read_csv(LONG + "fed_rate.csv")
    f["mid"] = f.high.fillna(f.low)
    r = f.set_index("day").mid.reindex(sorted(set(f.day) | set(DATES))).ffill().reindex(DATES).values
    print("\nFED\n(a) SPY after it")
    k3 = lambda k: np.r_[np.full(k, np.nan), r[k:] - r[:-k]]
    for n, x in (("change, 3 months", k3(63)), ("change, 6 months", k3(126)), ("change, 12 months", k3(252)), ("level", r)):
        for sn, h in SPANS.items():
            if h < 21:
                continue
            t = DAYS[DAYS + 1 + h < N]
            y = np.exp(S[t + 1 + h] - S[t + 1]) - 1
            a = x[t]
            g = np.isfinite(a)
            c = pd.Series(a[g]).rank().corr(pd.Series(y[g]).rank())
            e = tval((a[g] - a[g].mean()) * (y[g] - y[g].mean()) / (a[g].std() * y[g].std()), h)
            up, dn, fl = y[g & (a > .1)], y[g & (a < -.1)], y[g & (np.abs(a) <= .1)]
            rows.append(dict(bucket="fed", number="SPY after " + n, span=sn, link=c, sure=e[1], up=up.mean() * 100, flat=fl.mean() * 100, down=dn.mean() * 100))
            print(f"  {n:18} then {sn:9} link {c:+.2f} (sure {e[1]:+.1f})" + ("" if n == "level" else f"   SPY after rising {up.mean():+.1%} ({len(up)}), still {fl.mean():+.1%} ({len(fl)}), falling {dn.mean():+.1%} ({len(dn)})"))
    x = k3(126)[DAYS]
    st = np.where(x > .1, 1, np.where(x < -.1, -1, 0))
    run_ = np.r_[0, np.cumsum(st[1:] != st[:-1])]
    print("(b) kinds of stocks: extra % in the next 3 months of the top tenth, against all stocks of that size")
    Y = size_later()[2]
    P, R = files("prices"), files("results")
    kinds = {"climbing (year without last month)": P["year without the last month"], "climbing (half year)": P["last 6 months"], "calm": 1 - P["bumps, year"], "wild": P["bumps, year"], "cheap on profit": R["profit against price"], "cheap on sales": R["sales against price"],
             "big debt": R["debt against price"], "research against price": R["research against price"], "sales growing": R["sales growth, year"], "losing the most money": 1 - R["profit on assets"], "paying dividends": R["dividends against price"], "biggest": ranks(value()[DAYS])}
    for n, z in kinds.items():
        t = link(z, Y)[:, 1] * 100
        if n == "biggest":
            U = np.where(CELL[DAYS] >= 0, 1, np.nan)
        g = np.isfinite(t)
        v = {s: t[g & (st == s)] for s in (1, 0, -1)}
        parts = {s: [np.mean(t[g & (run_ == q)]) for q in np.unique(run_[g & (st == s)]) if (g & (run_ == q)).sum() >= 3] for s in (1, 0, -1)}
        d = v[-1].mean() - v[1].mean()
        rows.append(dict(bucket="fed", number=n, span="3 months", up=v[1].mean(), flat=v[0].mean(), down=v[-1].mean()))
        print(f"  {n:36} rising {v[1].mean():+5.1f}  still {v[0].mean():+5.1f}  falling {v[-1].mean():+5.1f} | falling less rising {d:+5.1f} | stretches: rising {' '.join(f'{q:+.0f}' for q in parts[1])}, falling {' '.join(f'{q:+.0f}' for q in parts[-1])}")


def few(x, Y, need=8):
    """Rank correlation when there are only some dozens of things to rank."""
    out = np.full(len(x), np.nan)
    for t in range(len(x)):
        g = np.isfinite(x[t]) & np.isfinite(Y[t])
        if g.sum() >= need and x[t][g].std() > 0:
            out[t] = pd.Series(x[t][g]).rank().corr(pd.Series(Y[t][g]).rank())
    return out


def report(bucket, n, x, Ys, need=8):
    s = []
    for (sn, h), Y in zip(SPANS.items(), Ys):
        r = few(x, Y, need)
        ok = np.where(np.isfinite(r))[0]
        if len(ok) < 40:
            continue
        mid = ok[len(ok) // 2]
        m, a, b = tval(r, h), tval(r[:mid], h), tval(r[mid:], h)
        c = np.sign(a[0]) == np.sign(b[0]) and min(abs(a[1]), abs(b[1])) >= 2 and abs(m[1]) > 3.5
        rows.append(dict(bucket=bucket, number=n, span=sn, months=len(ok), link=m[0], sure=m[1], link1=a[0], sure1=a[1], link2=b[0], sure2=b[1], counts=c))
        s.append(f"{sn} {m[0]:+.3f} ({m[1]:+.1f}){'*' if c else ''}")
    print(f"  {n:44} " + "  ".join(s))


def etf_money():
    f = pd.read_csv(os.path.join(HERE, "..", "data", "fund_stats.csv"), usecols=["fund", "as_of", "shares_outstanding", "nav"], low_memory=False)
    e = pd.concat([pd.read_csv(OUTSIDE + "etf_prices.csv.xz"), pd.read_csv(LONG + "etfs.csv")]).drop_duplicates(["day", "etf"])
    p = e.pivot(index="day", columns="etf", values="close").reindex(DATES)
    dv = e.pivot(index="day", columns="etf", values="dividend").reindex(DATES).fillna(0).astype(float)
    s = f.pivot_table(index="as_of", columns="fund", values="shares_outstanding", aggfunc="last")
    na = f.pivot_table(index="as_of", columns="fund", values="nav", aggfunc="last")
    names = [c for c in s.columns if s[c].notna().sum() > 500]
    tot, use = {}, []
    for c in names:                                                  # the fund's own price per share (NAV) works where the price file starts later
        q = pd.Series(na[c].reindex(DATES).values if c in na else np.nan, DATES)
        price = p[c] if c in p and p[c].notna().sum() > 500 else q
        if price.notna().sum() < 500:
            continue
        r = np.log(price / price.shift(1))
        k = np.log(s[c].reindex(DATES).ffill(limit=5) / s[c].reindex(DATES).ffill(limit=5).shift(1))
        split = (k.abs() > .4) & ((k + np.log(q / q.shift(1))).abs() < .15) if q.notna().any() else k.abs() > .4
        r = r.where(r.abs() < .35, 0)
        tot[c] = (r.fillna(0) + (dv[c] / price).fillna(0) if c in dv else r.fillna(0), k.where(~split, 0).clip(-.4, .4), price.notna())
        use.append(c)
    R = np.stack([tot[c][0].values for c in use], 1); K = np.stack([tot[c][1].fillna(0).values for c in use], 1); on = np.stack([tot[c][2].values for c in use], 1)
    cr, ck = np.cumsum(R, 0), np.cumsum(K, 0)
    D = np.arange(300, N - 6, 21)
    since = np.cumsum(on, 0)
    print(f"\nETF MONEY: {len(use)} funds: {' '.join(use)}")
    Ys = []
    for h in H:
        y = np.full((len(D), len(use)), np.nan)
        for i, t in enumerate(D):
            if t + 2 + h < N:
                y[i] = np.where(on[t + 2] & (since[t] > 260), cr[t + 2 + h] - cr[t + 2], np.nan)
        Ys.append(y - np.nanmean(y, 1, keepdims=True))
    b = lambda c, k: np.where(since[D] > k + 5, c[D] - c[np.maximum(D - k, 0)], np.nan)
    for n, k in (("week", 5), ("month", 21), ("3 months", 63), ("year", 252)):
        report("etf money", f"money in, last {n}", b(ck, k), Ys)
    for n, k in (("month", 21), ("3 months", 63), ("year", 252)):
        report("etf money", f"price climb, last {n}", b(cr, k), Ys)
    z = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).values
    report("etf money", "money in more than the climb explains, 3 m", z(b(ck, 63)) - z(b(cr, 63)), Ys)
    report("etf money", "money out while the price climbs, 3 m", z(b(cr, 63)) - z(b(ck, 63)), Ys)
    allin = b(ck, 21)
    a = np.nanmean(allin, 1)
    for sn, h in SPANS.items():
        t = D[D + 2 + h < N]
        y = S[t + 2 + h] - S[t + 2]
        g = np.isfinite(a[:len(t)])
        print(f"  money into all of them in a month, then SPY {sn}: correlation {np.corrcoef(a[:len(t)][g], y[g])[0, 1]:+.2f}")


def trends():
    lab = {}
    q = pd.read_csv(os.path.join(HERE, "..", "data", "labels", "trend_stocks.csv"))
    tcol = [c for c in q.columns if "trend" in c][0]
    q = q[q.us_ticker.notna() & (q[tcol] != "Other")]
    j = cols_of(q.us_ticker, np.full(len(q), N - 5))
    code = {x: i for i, x in enumerate(sorted(q[tcol].unique()))}
    one = np.full(M, -1)
    for t, c in zip(q[tcol], j):
        if c >= 0:
            one[c] = code[t]
    lab["OUR 315 TRENDS (labels of Dec 2026, hindsight)"] = np.repeat(one[None], len(DAYS), 0)
    old = np.full((len(DAYS), M), -1)
    rel = np.clip(LR - np.log1p(SPY)[:, None], -.15, .15)
    V = value()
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
    lab["GROUPS FOUND FROM PAST PRICES (no hindsight)"] = old
    lab["SEC INDUSTRY CODES"] = np.repeat(np.where(CO.sic.fillna(0) > 0, CO.sic.fillna(0).astype(int) // 10, -1)[None], len(DAYS), 0)
    ys = []
    for h in H:
        y = np.full((len(DAYS), M), np.nan, np.float32)
        for i, t in enumerate(DAYS):
            if t + 1 + h < N:
                y[i] = np.minimum(np.expm1(cum[t + 1 + h] - cum[t + 1]), 3)
        ys.append(y)
    up50 = np.stack([cum[d] > cum[d - 49:d + 1].mean(0) for d in DAYS]).astype(float)
    B = {k: cum[DAYS] - cum[np.maximum(DAYS - k, 0)] for k in (21, 63, 126, 252)}
    for name, L in lab.items():
        L = np.where(CELL[DAYS] >= 0, L, -1)
        G = int(L.max()) + 1

        def mean(x):
            out = np.full((len(DAYS), G), np.nan)
            for i in range(len(DAYS)):
                g = (L[i] >= 0) & np.isfinite(x[i])
                n = np.bincount(L[i][g], minlength=G)
                out[i] = np.where(n >= 4, np.bincount(L[i][g], x[i][g], G) / np.maximum(n, 1), np.nan)
            return out
        print(f"\n{name}: about {int(np.isfinite(mean(B[21])).sum(1).mean())} groups of 4 or more")
        gy = [mean(y) for y in ys]
        short = name.split(" (")[0].title()
        for k, n in ((21, "month"), (63, "3 months"), (126, "6 months"), (252, "year")):
            report("trends", f"{short}: group's climb, {n}", mean(B[k]), gy, 15)
        report("trends", f"{short}: share above their 50 days", mean(up50), gy, 15)
        spread = lambda m: np.where(L >= 0, np.take_along_axis(m, np.maximum(L, 0), 1), np.nan)
        for k, n in ((21, "month"), (126, "6 months"), (252, "year")):
            report("trends", f"{short}: stock ahead of its group, {n}", B[k] - spread(mean(B[k])), [y - spread(m) for y, m in zip(ys, gy)], 150)


if __name__ == "__main__":
    fed(); etf_money(); trends()
    pd.DataFrame(rows).round(3).to_csv(os.path.join(HERE, "market_buckets.csv"), index=False)
