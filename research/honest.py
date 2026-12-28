"""The testing kit WITH the companies that are gone (Dec 28, 2026). Use this instead of kit.py:   from honest import *

It adds about 2,000 companies that failed, were bought or changed their number (../data/outside/gone_prices_*, from the SEC) to kit.py's table, under
the same rules for what could be bought: owned by a theme fund in reports already public, over $5, a year of prices. Then it works out the ranks and
the manager numbers again for everyone together. Run it to see the live account on honest data:   python research/honest.py

HOW THE GONE COMPANIES ARE PRICED. A close every 2 to 3 days on average (days with a failed delivery), plus month-end prices from funds' own reports, which
catch a collapse while trading was halted. In between, the price stands still. Splits are taken out; no dividends (that holds them back about 1% a year).
A number that moves in step with a stock already in the table is the same company under an older number and is left out. When prices end, the money is
kept as cash until the next check.

NEWS IS BORROWED. News was only counted for companies that still exist. Leaving it blank kept the gone ones out of the strength and fame teams nearly always, which
flattered both. So each gone company borrows the daily news rank of a living one with about as many managers, drawn at random (borrow(seed) draws again). It makes
them picked at a fair rate, but says nothing about their real news, so always average a few draws. Trading volume isn't known, so the $5M a day rule can't be checked for them; the most-managers rule stands in for it.
"""
import glob
import os
import pickle

import numpy as np
import pandas as pd

import kit

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, SEC = os.path.join(HERE, "..", "data", "outside", ""), os.path.join(HERE, "..", "data", "sec_funds", "")
CACHE = os.path.join(os.environ.get("TMPDIR", "/tmp"), "honest_v1.pkl")


def gone():
    """(CUSIPs, daily returns, closes, last day with a price) of the companies to add."""
    p = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT + "gone_prices_*.csv.xz"))])[["day", "k", "price"]]
    m = pd.read_csv(SEC + "prices.csv.xz")
    m = m[m.k.isin(set(p.k)) & (m.n >= 2)][["d", "k", "p"]].set_axis(["day", "k", "price"], axis=1)
    at = np.searchsorted(kit.DATES, m.day.values, "right") - 1          # a month end on a weekend is the Friday's price
    m["day"] = np.array(kit.DATES)[at]
    p = pd.concat([p.assign(o=0), m.assign(o=1)]).sort_values("o").drop_duplicates(["day", "k"])
    p = p[(p.price > 0) & p.day.isin(set(kit.DATES))]
    q = p.pivot(index="day", columns="k", values="price").reindex(kit.DATES)
    sp = pd.read_csv(SEC + "splits.csv.xz")
    sp = {k: g for k, g in sp.groupby("k")}
    ret, close, last, use = [], [], [], []
    L = np.log(q.values)
    for j, k in enumerate(q.columns):
        i = np.where(np.isfinite(L[:, j]))[0]
        if len(i) < 60:
            continue
        x = L[i, j]
        d = np.diff(x)                          # wrong prints: a jump that comes straight back
        bad = np.zeros(len(x), bool)
        bad[1:-1] = (np.abs(d[:-1]) > .3) & (np.abs(d[:-1] + d[1:]) < .25 * np.abs(d[:-1]))
        i, x = i[~bad], x[~bad]
        d = np.diff(x)
        for r in (sp[k].itertuples() if k in sp else []):               # splits the fund reports saw
            w = np.where((np.array(kit.DATES)[i[1:]] > r.d0) & (np.array(kit.DATES)[i[1:]] <= r.d))[0]
            if len(w):
                e = np.abs(d[w] + np.log(r.x))
                if e.min() < .25:
                    d[w[e.argmin()]] += np.log(r.x)
        gap = np.diff(i)
        rnd = np.min([np.abs(d + np.log(z)) for z in (2, 3, 4, 5, 8, 10, 15, 20)], 0)
        d = np.where((rnd < .03) & (gap <= 5) & (np.exp(x[:-1]) > 60), 0, d)                # a high-priced stock falling to exactly a half, a third ...
        d = np.where(d > np.log(2.5), 0, d)     # up 2.5 times between two prices: a reverse split
        a = np.zeros(kit.N)
        a[i[1:]] = np.expm1(np.maximum(d, np.log(.005)))
        c = pd.Series(q.iloc[:, j].values).ffill().values.copy()
        c[i[-1] + 1:] = np.nan
        ret.append(a); close.append(c); last.append(i[-1]); use.append(k)
    return use, np.array(ret).T, np.array(close).T, np.array(last)


def same_company(R, last, C):
    """Which of them move in step with a stock already in the table (or its days with prices are the same company's)."""
    old = np.nan_to_num(np.log1p(np.clip(kit.RET, -.9, 3)))
    old = (old * np.isfinite(np.log(kit.CLOSE))).astype(np.float32)
    dup = np.zeros(R.shape[1], bool)
    cs = np.cumsum(old, 0)
    for j in range(R.shape[1]):
        i = np.where(R[:, j] != 0)[0]
        if len(i) < 40:
            continue
        x = np.log1p(R[i[1:], j]).clip(-.5, .5)
        y = (cs[i[1:]] - cs[i[:-1]]).clip(-.5, .5)
        x, y = x - x.mean(), y - y.mean(0)
        c = (x @ y) / (np.sqrt((x ** 2).sum()) * np.sqrt((y ** 2).sum(0)) + 1e-9)
        dup[j] = c.max() > .97
    return dup


def build():
    K, R, C, last = gone()
    dup = same_company(R, last, C)
    print("gone companies with prices", len(K), "| the same as one in the table", int(dup.sum()))
    keep = np.where(~dup)[0]
    K, R, C = [K[j] for j in keep], R[:, keep], C[:, keep]
    v = pd.read_csv(SEC + "moves.csv.xz")
    v = v[v.k.isin(K)]
    months = kit.MONTHS
    tab = lambda g, col: np.nan_to_num(g.pivot_table(index="mon", columns="k", values=col, aggfunc="sum").pipe(lambda a: a.set_axis(pd.PeriodIndex(a.index, freq="M"))).reindex(months).reindex(columns=K).fillna(0).rolling(3).sum().values)
    act, top = v[v.kind == "active"], v[v.kind == "topic"]
    man = {k: tab(act, k) for k in kit.MANAGERS}
    theme = tab(top, "holders")
    return dict(K=K, R=R.astype(np.float32), C=C.astype(np.float32), man=man, theme=theme)


def extend():
    if os.path.exists(CACHE):
        with open(CACHE, "rb") as f:
            g = pickle.load(f)
    else:
        g = build()
        with open(CACHE, "wb") as f:
            pickle.dump(g, f)
    m0, m1 = kit.M, len(g["K"])
    kit.OLD_M = m0
    known = np.isfinite(g["C"])
    age = np.cumsum(known, 0)
    seen = np.where(g["R"] != 0, np.arange(kit.N)[:, None], 0)
    fresh = np.arange(kit.N)[:, None] - np.maximum.accumulate(seen, 0) <= 25
    own = kit.monthly(g["theme"], 2) >= 1
    buy = known & (age >= 240) & fresh & own & (np.nan_to_num(g["C"]) > 5)
    buy &= kit.BUYABLE.any(1)[:, None]
    cat = lambda a, b: np.concatenate([a, b], 1)
    kit.RET, kit.CLOSE = cat(kit.RET, g["R"].astype(float)), cat(kit.CLOSE, g["C"])
    kit.DOLLARS = cat(kit.DOLLARS, np.full((kit.N, m1), np.nan, np.float32))
    kit.BUYABLE, kit.NEWS = cat(kit.BUYABLE, buy), cat(kit.NEWS, np.full(buy.shape, np.nan, np.float32))
    kit.MANAGERS = {k: cat(kit.MANAGERS[k], g["man"][k]) for k in kit.MANAGERS}
    kit.HOLDERS = cat(kit.HOLDERS, g["man"]["holders"])
    kit.STOCKS, kit.M = kit.STOCKS + ["#" + k for k in g["K"]], m0 + m1
    kit._rel = np.log1p(np.clip(kit.RET, -.5, 1)) - np.log1p(kit.SPY)[:, None]
    # strength again, for everyone together, by the live account's rule (it left news out of STRENGTH, so this is the same thing)
    beat, lv = np.cumsum(kit._rel, 0), np.cumsum(np.log1p(np.clip(kit.RET, -.95, 3)), 0)
    lag = lambda x, k: np.concatenate([np.full((k, x.shape[1]), np.nan), x[:-k]])
    parts = [lag(beat, 21) - lag(beat, 252), beat - lag(beat, 126), lv - pd.DataFrame(lv).rolling(200).mean().values]
    rk = lambda x: pd.DataFrame(np.where(kit.BUYABLE, x, np.nan)).rank(axis=1, pct=True).values - .5
    kit.OLD_STRENGTH = kit.STRENGTH
    kit.STRENGTH = (sum(rk(x) for x in parts) / 3).astype(np.float32)
    n = np.nan_to_num(pd.DataFrame(np.where(kit.BUYABLE, np.log1p(kit.monthly(kit.HOLDERS)), np.nan)).rank(axis=1, pct=True).values - .5)
    kit.WIDE = n >= 0
    borrow(0)


def borrow(seed):
    """Give every gone company the news rank of a living one of like size."""
    g, a = np.random.default_rng(seed), kit.OLD_M
    n = np.nan_to_num(np.where(kit.BUYABLE, kit.monthly(kit.HOLDERS), np.nan).astype(np.float32))
    size = np.log1p(n.sum(0) / np.maximum((n > 0).sum(0), 1))
    lives = np.where(np.isfinite(kit.NEWS[kit.START:, :a]).mean(0) > .6)[0]
    lives = lives[np.argsort(size[lives])]
    at = np.searchsorted(size[lives], size[a:]) + g.integers(-15, 16, kit.M - a)
    kit.NEWS[:, a:] = np.where(kit.BUYABLE[:, a:], np.nan_to_num(kit.NEWS[:, lives[np.clip(at, 0, len(lives) - 1)]]), np.nan)
    kit.now.cache_clear()


extend()
from kit import *            # noqa: everything, now with the gone companies in it
GONE = np.arange(M) >= kit.OLD_M


def pad(x):
    """A signal made for kit.py's stocks, with the gone ones unknown."""
    return x if x.shape[1] == M else np.concatenate([x, np.full((len(x), M - x.shape[1]), np.nan, np.float32)], 1)


if __name__ == "__main__":
    a, b = kit.OLD_STRENGTH, kit.STRENGTH[:, :kit.OLD_M]
    ok = np.isfinite(a) & np.isfinite(b)
    print("rebuilt strength against the stored one: correlation", round(float(np.corrcoef(a[ok], b[ok])[0, 1]), 3))
    print("added", M - kit.OLD_M, "| could be bought on a usual day, by year (gone / all):", {y: (int(BUYABLE[i][:, GONE].sum(1).mean()), int(BUYABLE[i].sum(1).mean())) for y in map(str, range(2020, 2027)) for i in [[k for k, c in enumerate(DATES) if c[:4] == y and k >= START]]})
    names, tot = ("three teams", "strength alone", "fame alone", "managers alone", "strength without news"), {}
    for seed in range(4):
        borrow(seed)
        L = live_teams()
        for nm, t in zip(names, (L, [L[0]], [L[1]], [L[2]], [rank(np.where(kit.WIDE, STRENGTH, -9))])):
            if seed and nm in ("managers alone", "strength without news"):
                continue
            tot.setdefault(nm, []).append(account(t))
    for nm, ps in tot.items():
        v = [(yearly(p, OLD), yearly(p, (MID[0], END)), yearly(p)) for p in ps]
        print(f"{nm:24} 2020-23 {np.mean([x[0] for x in v]):+5.1f} | 2024-26 {np.mean([x[1] for x in v]):+5.1f} | all {np.mean([x[2] for x in v]):+5.1f}   (draws from {min(x[2] for x in v):+.1f} to {max(x[2] for x in v):+.1f})", flush=True)
