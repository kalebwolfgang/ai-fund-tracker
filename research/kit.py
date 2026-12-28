"""The testing kit: runs the live three-team account on 2018 to 2026 and lets you try a new signal against it.

    pip install numpy pandas scipy
    python research/kit.py            runs the account as it is live. It must print about +6.5 a year over SPY

    from kit import *                 (from inside research/)
    X = a table, one row per trading day in DATES and one column per stock in STOCKS. Higher = better, NaN = unknown.
        RULE: row t may only hold what the public could know by the close of day t. Shift late data yourself.
    try_signal("my idea", X)          tests it alone, as a fourth team and inside each team, against random picks

Everything is decided at one close, bought at the next close, and pays 0.15% of whatever is traded. No real money.

WATCH OUT
- About 2,350 mixes were already tried on these same years. A new "best" is often just luck.
- THE BAR for a new team, set before testing: it beats the present account in BOTH 2020 to 2023 and 2024 to 2026,
  and clearly beats random picks from the same stocks.
- Companies that failed or were bought are MISSING, so every result is too high, by roughly 3 to 5 points a year (missing_companies.py). A renamed
  company may sit under its older or newer ticker.
"""
import functools
import io
import lzma
import os
import warnings

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

warnings.filterwarnings("ignore")
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def load(name):
    with lzma.open(os.path.join(HERE, name + ".npz.xz")) as f:
        return np.load(io.BytesIO(f.read()))


def back(x, scale):
    return np.where(x == -32768, np.nan, x / scale).astype(np.float32)


_p, _s, _m = load("prices"), load("signals"), load("managers")
DATES, STOCKS = [str(x) for x in _p["dates"]], [str(x) for x in _p["stocks"]]
N, M = len(DATES), len(STOCKS)
RET = np.nan_to_num(np.expm1(back(_p["log_return"], 2e4))).astype(float)       # each stock's return that day, dividends in
CLOSE, DOLLARS = np.exp(back(_p["log_close"], 2200)), np.exp(back(_p["log_dollars"], 1200))   # good to about 0.05%
SPY = _p["spy"].astype(float)
SPY_LEVEL = np.cumprod(1 + SPY)
BUYABLE = np.unpackbits(_s["buyable"], axis=1)[:, :M].astype(bool)              # could be bought that day: price, trading, owned by a fund
STRENGTH, NEWS = back(_s["strength"], 3e4), back(_s["news"], 3e4)               # ranks from -0.5 to 0.5
MONTHS = pd.PeriodIndex([str(x) for x in _m["months"]], freq="M")
MANAGERS = {k: _m[k].astype(float) for k in _m.files if k not in ("months", "most_holders")}
HOLDERS = _m["most_holders"].astype(float)


def news_mentions():
    """Daily counts per stock: (in the headline, named inside the article), from GDELT."""
    z = load("news_mentions")
    return tuple(sparse.csr_matrix((z[a + "_data"], z[a + "_ind"], z[a + "_ptr"]), shape=(N, M)).toarray() for a in "hd")


day = lambda d: max(i for i, c in enumerate(DATES) if c <= d)
START, END = 524, N - 1                       # Feb 3, 2020 to the last day
OLD, MID, NEW_ = (START, day("2023-12-29")), (day("2023-12-29"), day("2025-12-31")), (day("2025-12-31"), END)
BASE = SPY_LEVEL[START:END + 1] / SPY_LEVEL[START]
MONTH_OF = np.array([pd.Period(c[:7], "M").ordinal for c in DATES])
VERSIONS = [dict(size=n, cap=c, step=s, keep=k) for s in (21, 42) for n in (10, 20, 30) for c in (3, 4) for k in (.7, .85)]
TOP, GROUPS, COST = 300, 15, .0015
_rel = np.log1p(np.clip(RET, -.5, 1)) - np.log1p(SPY)[:, None]


def rank(x, where=None):
    """Rank from 0 to 1 among the stocks that could be bought; -1 for the rest."""
    return np.nan_to_num(pd.DataFrame(np.where(BUYABLE if where is None else where, x, np.nan)).rank(axis=1, pct=True).values, nan=-1.)


def centered(x, where=None):
    return np.nan_to_num(pd.DataFrame(np.where(BUYABLE if where is None else where, x, np.nan)).rank(axis=1, pct=True).values - .5)


def monthly(x, months_late=3):
    """A month-by-stock table seen from each trading day, that many months late (3 is what fund reports really are)."""
    return x[np.clip(MONTH_OF - months_late - MONTHS[0].ordinal, 0, len(MONTHS) - 1)]


# only the stocks with the most active managers. In the first weeks of 2020 no full quarter of reports is public yet, so nothing is left out
WIDE = np.nan_to_num(pd.DataFrame(np.where(BUYABLE, np.log1p(monthly(HOLDERS)), np.nan)).rank(axis=1, pct=True).values - .5) >= 0


def live_teams(months_late=3):
    """The three teams exactly as they run live: strength, fame, managers."""
    A, lag = MANAGERS, lambda x, k: np.concatenate([np.full((k, M), np.nan), x[:-k]])
    usual = lambda x: np.stack([lag(x, k) for k in (3, 6, 9, 12)])
    h = np.maximum(A["holders"], 1)
    first, more, bigger, conviction = A["n_new"] / (A["holders"] + 3), (A["n_new"] + A["n_up"]) / h, A["pts"] / h, np.log(np.maximum(A["weight"], .01) / h)
    four = [first - np.nanmean(usual(first), 0), more - np.nanmean(usual(more), 0), (bigger - np.nanmean(usual(bigger), 0)) / (np.nanstd(usual(bigger), 0) + .01), conviction - lag(conviction, 3)]
    pick = lambda s: rank(np.where(WIDE, s, -9))
    return [pick(STRENGTH + NEWS / 2), pick(NEWS + 3e-4 * STRENGTH), pick(sum(centered(monthly(x, months_late), BUYABLE & WIDE) for x in four))]


def _checks(i):
    s, j = VERSIONS[i]["step"], i % 12
    return {0} | set(range(s // 2 + round(j * s / 12), 3000, s))


def account(teams, versions=range(24), cost=COST, look=126, every=63):
    """The whole account the way it runs live. teams: a list of day-by-stock tables from rank(). Returns its value each day, starting at 1."""
    a, b, k, vs = START, END, len(teams), list(versions)
    W, cash, hold = np.zeros((k, len(vs), M)), np.ones((k, len(vs))) / (k * len(vs)), [[[] for _ in vs] for _ in teams]
    out, plan = np.empty(b - a + 1), [_checks(i) for i in vs]
    out[0] = 1
    for t in range(a, b):                       # decided at the close of t, bought at the close of t + 1
        W *= 1 + RET[t + 1]
        cash = cash * (1 + SPY[t + 1])          # money without a stock sits in SPY
        for j, Q in enumerate(teams):
            groups = None
            for u, i in enumerate(vs):
                if t - a not in plan[u]:
                    continue
                q = Q[t]
                if groups is None:
                    order = np.argsort(-q)[:TOP]
                    x = _rel[t - 251:t + 1, order]
                    z = (x - x.mean(0)) / (x.std(0) + 1e-9)
                    d = np.sqrt((1 - np.clip(z.T @ z / len(z), -1, 1)) / 2)
                    np.fill_diagonal(d, 0)
                    groups = dict(zip(order, fcluster(linkage(squareform(d, checks=False), "ward"), GROUPS, "maxclust")))
                    best = [s for s in order if q[s] >= .85]
                v, keep, seen = VERSIONS[i], [], {}

                def put(s):
                    g = groups.get(s, -s - 1)
                    if seen.get(g, 0) < v["cap"]:
                        seen[g] = seen.get(g, 0) + 1
                        keep.append(s)
                for s in sorted((s for s in hold[j][u] if q[s] >= v["keep"]), key=lambda s: -q[s]):
                    put(s)
                for s in best:
                    if len(keep) >= v["size"]:
                        break
                    if s not in keep:
                        put(s)
                hold[j][u] = keep
                total = W[j, u].sum() + cash[j, u]
                want = np.zeros(M)
                want[keep] = total / max(len(keep), 1)
                idle = 0. if keep else total
                left = 1 - cost * (np.abs(want - W[j, u]).sum() + abs(idle - cash[j, u])) / total
                W[j, u], cash[j, u] = want * left, idle * left
        if (t - a) % every == 0:                # calmer teams get more money
            each = W.sum((1, 2)) + cash.sum(1)
            total, swings = each.sum(), []
            for j in range(k):
                w, s = W[j].sum(0), cash[j].sum()
                h = np.where(w > 0)[0]
                x = (RET[t - look + 1:t + 1][:, h] * (w[h] / (w.sum() + s))).sum(1) + SPY[t - look + 1:t + 1] * (s / (w.sum() + s) - 1)
                swings.append(x.std() if len(h) else np.nan)
            swings = np.array(swings)
            swings = np.where(np.isfinite(swings) & (swings > 1e-6), swings, np.nanmax(swings) if np.isfinite(swings).any() else 1.)
            share = 1 / swings / (1 / swings).sum()
            f, g = share * total / each, 1 - cost * np.abs(share * total - each).sum() / total
            W *= f[:, None, None] * g
            cash = cash * f[:, None] * g
        out[t + 1 - a] = W.sum() + cash.sum()
    return out


def yearly(p, span=(START, END)):
    """Points a year ahead of SPY over a stretch of days."""
    u, s = p[span[0] - START:span[1] - START + 1], BASE[span[0] - START:span[1] - START + 1]
    y = (span[1] - span[0]) / 252
    return ((u[-1] / u[0]) ** (1 / y) - (s[-1] / s[0]) ** (1 / y)) * 100


def show(name, p):
    print(f"{name:44} vs SPY a year: 2020-23 {yearly(p, OLD):+5.1f} | 2024-26 {yearly(p, (MID[0], END)):+5.1f} | all {yearly(p):+5.1f} | worst drop {(p / np.maximum.accumulate(p) - 1).min() * 100:.0f}%", flush=True)


def by_year(p):
    y, o = np.array([c[:4] for c in DATES[START:END + 1]]), {}
    for a in sorted(set(y)):
        i = np.where(y == a)[0]
        j = max(i[0] - 1, 0)
        o[str(a)] = (round(float(p[i[-1]] / p[j] - 1) * 100, 1), round(float(BASE[i[-1]] / BASE[j] - 1) * 100, 1))
    return o


@functools.lru_cache(1)
def now():
    return account(live_teams())


def random_team(has, seed):
    """Picks that mean nothing, but change as slowly as a real signal."""
    g = np.random.default_rng(seed)
    cur, o = g.normal(size=M), np.zeros((N, M), np.float32)
    for t in range(N):
        if t % 5 == 0:
            cur = .9 * cur + .436 * g.normal(size=M)
        o[t] = cur
    return rank(np.where(has, o, -9))


def try_signal(name, X, wide=True, randoms=4):
    """Runs a new signal every way that has been used so far. Takes a few minutes."""
    has = BUYABLE & np.isfinite(X) & (WIDE if wide else True)
    print(name, "| stocks it can score on a usual day:", int(has[START:].sum(1).mean()))
    L, c, pick = live_teams(), centered(X, has), lambda s: rank(np.where(WIDE, s, -9))
    team = rank(np.where(has, c + 3e-4 * np.nan_to_num(STRENGTH), -9))
    show("NOW: three teams", now())
    show("alone", account([team]))
    show("as a fourth team", account(L + [team]))
    show("inside strength", account([pick(STRENGTH + NEWS / 2 + c / 2), L[1], L[2]]))
    show("inside fame", account([L[0], pick(L[1] - .5 + c / 2), L[2]]))
    show("inside managers", account([L[0], L[1], pick(L[2] - .5 + c / 2)]))
    show("skip its worst 10%", account([pick(np.where(has & (c < -.4), -5, x)) for x in L]))
    for s in range(randoms):
        r = random_team(has, s)
        show(f"random picks {s + 1}, alone", account([r]))
        show(f"random picks {s + 1}, as a fourth team", account(L + [r]))


if __name__ == "__main__":
    p = now()
    show("the live account", p)
    print("each year, (account, SPY):", by_year(p))
