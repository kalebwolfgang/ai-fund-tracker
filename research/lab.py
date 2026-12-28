"""The 17-year testing lab (Dec 28, 2026): 2011 to now, companies that are gone included, big companies only.   from lab import *

WHY. Every rule so far was found on 2020 to 2026. Nothing of ours has ever been tried on 2011 to 2019, so an idea that also works there is much less likely to be luck.

WHAT CAN BE BOUGHT. On each day, the 1,000 biggest US companies by market value (shares on the newest report x price), over $5, with a year of prices, that report to the SEC like a US company (10-K, 10-Q).
One share class for each company. No fund list, no list made later: who is in it on a day depends only on that day.

PRICES come from the SEC's failed-delivery files, one every 1 to 2 days for big companies; between two prices it stands still. Splits are taken out where the price jumps by a split's ratio and the
company's own share count agrees (or, with no share count to ask, the jump is exact). Dividends are added evenly over the year from what the company reported paying. When a company stops having prices, its last
price is turned into SPY. A company that fails keeps being priced after it leaves the exchange, so the fall counts.

THE PRETEND ACCOUNT is plain on purpose: 30 stocks, equal money, looked at every 21 trading days; a stock stays while it is in the best 90. Bought one day after the decision. 0.15% of all that is traded.
run() averages 7 accounts begun 3 days apart, so start-day luck is out.

THE BAR, set before any test (see research/README.md): ahead of SPY in 13 or more of the 16 years 2011 to 2026 (12 of 15 for company numbers, which start in 2012), a score (yearly edge / its yearly swing x square root of
years) of 3 or more, and ahead in both 2011-19 and 2020-26.
"""
import functools
import glob
import os
import pickle
import re

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
LONG = os.path.join(HERE, "..", "data", "long", "")
WIDE = os.environ.get("LAB") == "wide"            # LAB=wide: also the smaller companies (for signal_lab.py)
CACHE = os.path.join(os.environ.get("TMPDIR", "/tmp"), "lab_wide.pkl" if WIDE else "lab_v1.pkl")
COST, TOP, EVER, LOWEST = .0015, 4000 if WIDE else 1000, 6000 if WIDE else 1300, 2 if WIDE else 5
E0 = pd.Timestamp("2000-01-01")


def known_from(public, dates):
    """The first trading day whose close comes after the news (after 3:30pm = the next day; no hour = the next day)."""
    p = pd.Series(public).astype(str)
    t = pd.to_datetime(p.where(p.str.len() > 10, p.str[:10] + " 23:59")) + pd.Timedelta(hours=8, minutes=30)
    return np.searchsorted(dates, t.dt.strftime("%Y-%m-%d").values)


def build():
    etf = pd.read_csv(LONG + "etfs.csv")
    c = etf.pivot(index="day", columns="etf", values="close")
    d = etf.pivot(index="day", columns="etf", values="dividend").fillna(0).astype(float)
    c = c[(c.index >= "2010-01-04")]
    dates = [x for x in c.index if x <= "2026-11-27"]
    c, d = c.loc[dates], d.reindex(dates).fillna(0)
    etfs = ((c + d) / c.shift(1) - 1).fillna(0)
    n = len(dates)
    co = pd.read_csv(LONG + "companies.csv", dtype={"cik": str})
    num = pd.concat([pd.read_csv(f, dtype={"cik": str}) for f in sorted(glob.glob(LONG + "numbers_*.csv.xz"))])
    us = set(num[num.form.isin(["10-K", "10-Q"])].cik)
    num = num[num.cik.isin(us)].sort_values(["cik", "public"]).reset_index(drop=True)
    num["row"] = known_from(num.public, dates)
    num["endday"] = (E0 + pd.to_timedelta(num.end, "D")).dt.strftime("%Y-%m-%d")
    co = co[co.cik.isin(us)]
    p = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(LONG + "prices_*.csv.xz"))])
    p = p[p.k.isin(set(co.k)) & p.day.isin(set(dates))]
    q = p.pivot(index="day", columns="k", values="price").reindex(dates)
    cik = dict(zip(co.k, co.cik))
    by = dict(tuple(num.groupby("cik")))
    keep, R, C, F, notes = [], [], [], [], []
    Q = np.log(q.values)
    for j, k in enumerate(q.columns):
        i = np.where(np.isfinite(Q[:, j]))[0]
        if len(i) < 200:
            continue
        x = Q[i, j]
        e = np.diff(x)
        bad = np.zeros(len(x), bool)            # a wrong price: jumps away and straight back
        bad[1:-1] = (np.abs(e[:-1]) > .25) & (np.abs(e[:-1] + e[1:]) < .2 * np.abs(e[:-1]))
        i, x = i[~bad], x[~bad]
        e, f = np.diff(x), np.ones(n)
        g = by.get(cik[k])
        if g is not None:
            s = g[["endday", "shares", "row", "shares_ago", "end"]].dropna(subset=["shares"])
        for a in np.where(np.abs(e) > .28)[0]:
            r = np.exp(-e[a])                   # 2 = a 2 for 1 split, 0.1 = 1 for 10
            best = min([1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50] + [1 / z for z in (2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 100)] + [4 / 3, 2.5], key=lambda z: abs(np.log(r / z)))
            off = abs(np.log(r / best))
            if off > .16 or i[a + 1] - i[a] > 15:
                continue
            agree = None
            if g is not None and len(s):        # the share count for one and the same quarter, as told before and after the split
                before, after = s[s.row <= i[a]], s[(s.row > i[a + 1]) & (s.row <= i[a + 1] + 320)]
                for z in after.itertuples():
                    b = before[(before.end - (z.end - 365)).abs() <= 10]
                    if len(b) and z.shares_ago == z.shares_ago and b.shares.iloc[-1] > 0:
                        agree = abs(np.log(z.shares_ago / b.shares.iloc[-1] / best)) < .12
                        break
            if agree or (agree is None and off < .05 and (best > 1.4 and np.exp(x[a]) > 20 or best < 1 and np.exp(x[a]) < 12)):
                e[a] += np.log(best)
                f[:i[a + 1]] *= best
                notes.append((k, dates[i[a + 1]], round(best, 3), bool(agree)))
        lr = np.zeros(n)
        lr[i[1:]] = np.maximum(e, np.log(.003))
        cl = pd.Series(np.exp(np.where(np.isin(np.arange(n), i), Q[:, j], np.nan))).ffill().values.copy()
        cl[i[-1] + 1:] = np.nan
        keep.append(k); R.append(lr.astype(np.float32)); C.append(cl.astype(np.float32)); F.append(f.astype(np.float32))
    R, C, F = np.array(R).T, np.array(C).T, np.array(F).T
    # only what was ever among the 1,300 biggest matters; the rest would fill the memory for nothing
    sh = np.full((n, len(keep)), np.nan, np.float32)
    num["so"] = num.shares_out.fillna(num.shares)
    for j, k in enumerate(keep):
        g = by.get(cik[k])
        for z in g.assign(so=g.shares_out.fillna(g.shares)).dropna(subset=["so"]).itertuples():
            if z.row < n:
                sh[z.row:min(z.row + 160, n), j] = z.so * F[z.row, j]
    mv = np.nan_to_num(sh * C / F)
    big = np.zeros(len(keep), bool)
    for t in range(240, n, 21):
        big[np.argsort(-mv[t])[:EVER]] = True
    keep, R, C, F = [k for k, b in zip(keep, big) if b], R[:, big], C[:, big], F[:, big]
    num = num[num.cik.isin({cik[k] for k in keep})].drop(columns="so").reset_index(drop=True)
    print("share classes", len(keep), "| splits taken out", len(notes), "of them confirmed by share counts", sum(z[3] for z in notes))
    return dict(dates=dates, keep=keep, R=R, C=C, F=F, etfs=etfs, num=num, cik=[cik[k] for k in keep], co=co.set_index("k").loc[keep], notes=notes)


def load():
    if not os.path.exists(CACHE):
        with open(CACHE, "wb") as f:
            pickle.dump(build(), f)
    with open(CACHE, "rb") as f:
        return pickle.load(f)


def saved(f):
    """Worked out once, then read from the disk."""
    @functools.lru_cache(1)
    def g():
        path = CACHE.replace(".pkl", "_" + f.__name__ + ".pkl")
        if not os.path.exists(path):
            x = f()
            with open(path, "wb") as h:
                pickle.dump(x, h, 4)
        with open(path, "rb") as h:
            return pickle.load(h)
    return g


_g = load()
DATES, KS, CIK, CO, NUM, ETFS = _g["dates"], _g["keep"], np.array(_g["cik"]), _g["co"], _g["num"], _g["etfs"]
LR, PRICE, SPLIT = _g["R"], _g["C"], _g["F"]        # daily log return; price as it was; how many of today's shares one share of that day became
N, M = LR.shape
YEAR = np.array([d[:4] for d in DATES]).astype(int)
day = lambda d: int(np.searchsorted(DATES, d))
SPY = ETFS.SPY.values
np.seterr(divide="ignore", invalid="ignore")


def _fix_share_counts():
    """Some reports give shares in thousands, or a typing error 1,000 times too big. Each is held against the company's own reports up to then; more than 30 times off is not believed."""
    a, b, c = NUM.shares_out.values.copy(), NUM.shares.values.copy(), NUM.cik.values
    past, last = [], None
    for i in range(len(NUM)):
        if c[i] != last:
            past, last = [], c[i]
        now_ = [x for x in (a[i], b[i]) if x == x and x > 0]
        mid = np.median(past[-8:] + now_) if past or now_ else np.nan
        for v in (a, b):
            if v[i] == v[i] and not (v[i] > 0 and mid / 30 < v[i] < mid * 30):
                v[i] = np.nan
        past += [x for x in (a[i], b[i]) if x == x]
    a = np.where((a > b * 5) | (a < b / 5), np.where(np.isfinite(b), b, a), a)
    # Issued is not outstanding (added Dec 28, 2026, 2:10pm). Some reports give all shares ever issued, with those the company bought back itself: Coca-Cola came out at $319 billion for $196 billion. `shares` is the average that
    # really was in investors' hands in the quarter. When the count was 8% or more above it in most of the company's last 8 reports (3 at least, this one with them), the average is used. A company that just sold new shares is not caught.
    high, last = [], None
    for i in range(len(NUM)):
        if c[i] != last:
            high, last = [], c[i]
        if a[i] == a[i] and b[i] == b[i]:
            high.append(a[i] > b[i] * 1.08)
            if len(high) >= 3 and high[-1] and np.mean(high[-8:]) > .5:
                a[i] = b[i]
    NUM["shares_out"], NUM["shares"] = a, b


_fix_share_counts()
_col = {}
for j, c in enumerate(CIK):
    _col.setdefault(c, []).append(j)


@saved
def _table():
    """Every number of the reports as day x stock: known from the close after it was public, for 200 days at most."""
    n = NUM
    items = ["revenue", "gross_profit", "cost_of_revenue", "operating_income", "net_income", "operating_cash_flow", "capital_expenditure", "dividends_paid", "share_repurchase", "stock_issued", "research_and_development",
             "revenue_ago", "net_income_ago", "operating_income_ago", "q_revenue", "q_revenue_ago", "q_revenue_before", "q_revenue_before_ago", "q_net_income", "q_net_income_ago", "q_operating_income", "q_operating_income_ago", "total_assets", "total_assets_ago", "common_equity",
             "total_equity", "cash_and_equivalents", "long_term_debt", "shares", "shares_ago", "shares_out"]
    v = n[items].values.astype(np.float32)
    so, sh, ago = items.index("shares_out"), items.index("shares"), items.index("shares_ago")
    v = np.vstack([v, np.full(len(items), np.nan, np.float32)])
    v[:, so] = np.where(np.isfinite(v[:, so]), v[:, so], v[:, sh])
    dn = np.array(DATES, "datetime64[D]").astype(int)
    which, now_, newest = np.full((M, N), len(n), np.int32), np.ones((M, N), np.float32), {}      # which report is the newest one on each day
    row, cik, end = n.row.values, n.cik.values, n.end.values
    for i in np.argsort(n.public.values, kind="stable"):
        r, c = row[i], cik[i]
        if r >= N or c not in _col or end[i] < newest.get(c, -9**9):
            continue
        newest[c] = end[i]
        stop = np.searchsorted(dn, dn[r] + 200)
        for j in _col[c]:
            which[j, r:] = len(n)
            which[j, r:stop] = i
            now_[j, r:stop] = SPLIT[r, j]                # share counts in today's shares, so a later split doesn't matter
    which, now_ = which.T.copy(), now_.T.copy()
    out = np.lib.format.open_memmap(CACHE.replace('.pkl', '_numbers.npy'), 'w+', np.float32, (len(items), N, M))      # on the disk, too big for the memory
    for i in range(len(items)):
        out[i] = v[:, i][which] * (now_ if i in (so, sh, ago) else 1)          # shares_ago was forgotten until Dec 28, 2026, 12:50pm: shares / shares_ago then showed FUTURE splits
    out.flush()
    return items


@functools.lru_cache(1)
def table():
    """The numbers stay on the disk and are read when needed (they would fill the memory)."""
    x = _table()
    big = np.load(CACHE.replace(".pkl", "_numbers.npy"), mmap_mode="r")
    return {k: big[i] for i, k in enumerate(x)}


@functools.lru_cache(1)
def value():
    """Market value in dollars."""
    v = table()["shares_out"] * PRICE / SPLIT
    return np.where(v < 7e12, v, np.nan).astype(np.float32)


@saved
def universe():
    age = np.cumsum(np.isfinite(PRICE), 0)
    moved = np.maximum.accumulate(np.where(LR != 0, np.arange(N)[:, None], 0), 0)
    ok = (np.nan_to_num(PRICE) > LOWEST) & (age >= 245) & (np.arange(N)[:, None] - moved <= 15) & np.isfinite(value())
    mv = np.where(ok, value(), np.nan)
    out = np.zeros((N, M), bool)
    seen = np.cumsum(LR != 0, 0)
    for t in range(245, N, 21):                         # who is in is settled once a month
        x = mv[t].copy()
        for c in {CIK[j] for j in np.where(np.isfinite(x))[0]}:
            js = [j for j in _col[c] if np.isfinite(x[j])]
            if len(js) > 1:
                b = max(js, key=lambda j: seen[t, j] - seen[t - 200, j])
                for j in js:
                    if j != b:
                        x[j] = np.nan
        top = np.argsort(-np.nan_to_num(x, nan=-1))[:TOP]
        out[t:t + 21, top] = np.isfinite(x[top])
    return out & ok


@saved
def returns():
    """Daily returns with dividends spread over the year."""
    t = table()
    y = np.clip(np.nan_to_num(np.abs(t["dividends_paid"]) / value()), 0, .12) / 252
    return (np.expm1(LR) + np.where(np.isfinite(PRICE), y, 0)).astype(np.float32)


def rk(x, ok=None):
    """0 to 1 rank among what can be bought that day; unknown stays unknown."""
    return pd.DataFrame(np.where(universe() if ok is None else ok, x, np.nan)).rank(axis=1, pct=True).values.astype(np.float32)


def mean_rank(xs, need=None):
    tot, k = np.zeros((N, M), np.float32), np.zeros((N, M), np.int8)
    for z in xs:
        z = rk(z)
        tot += np.nan_to_num(z)
        k += np.isfinite(z)
    return np.where(k >= (need or (len(xs) + 1) // 2), tot / np.maximum(k, 1), np.nan).astype(np.float32)


class Shelf(dict):
    """A dict of day x stock tables that lie on the disk."""
    def __init__(self, name, items=()):
        super().__init__()
        self.dir = CACHE.replace(".pkl", "_" + name)
        os.makedirs(self.dir, exist_ok=True)
        for k, v in dict(items).items():
            self[k] = v() if callable(v) else v

    def __setitem__(self, k, v):
        f = os.path.join(self.dir, f"{len(self)}.npy")
        np.save(f, np.broadcast_to(np.asarray(v), (N, M)).astype(np.float32))
        super().__setitem__(k, np.load(f, mmap_mode="r"))


def account(score, start, n=30, keep=90, step=21, off=0, cost=COST, end=None, sector_cap=None):
    R, U, end = returns(), universe(), end or N - 1
    w, idle, out, held, turn = np.zeros(M), 1., [1.], np.zeros(0, int), 0.
    lab = CO.sic.fillna(0).astype(int).values // 100
    for t in range(start, end):
        gone = np.isnan(PRICE[t + 1]) & (w > 0)
        w = w * (1 + R[t + 1])
        idle = idle * (1 + SPY[t + 1]) + w[gone].sum()
        w[gone] = 0
        if t > start and (t - start - 1) % step == off or t == start:
            s = np.where(U[t], score[t], np.nan)
            o = np.argsort(-np.nan_to_num(s, nan=-9e9))[:np.isfinite(s).sum()]
            stay = [j for j in o[:keep] if w[j] > 0][:n]
            new, cnt = list(stay), {}
            for j in stay:
                cnt[lab[j]] = cnt.get(lab[j], 0) + 1
            for j in o:
                if len(new) >= n:
                    break
                if w[j] == 0 and (sector_cap is None or cnt.get(lab[j], 0) < sector_cap):
                    new.append(j); cnt[lab[j]] = cnt.get(lab[j], 0) + 1
            tot = w.sum() + idle
            z = np.zeros(M)
            if len(new) >= 10:
                z[new] = tot / n
            tr = np.abs(z - w).sum()
            turn += tr / tot
            w = z * (1 - cost * tr / tot)
            idle = (tot - z.sum()) * (1 - cost * tr / tot)
        out.append(w.sum() + idle)
    account.turn = turn / ((end - start) / 252)
    return np.array(out)


def run(score, start="2012-01-03", **k):
    a = day(start)
    return np.mean([account(score, a, off=o, **k) for o in range(0, 21, 3)], 0), a


def grade(p, a):
    """What the bar needs, against SPY."""
    s = np.r_[1, np.cumprod(1 + SPY[a + 1:a + len(p)])]
    yr = YEAR[a:a + len(p)]
    y = {}
    for g in sorted(set(yr)):
        i = np.where(yr == g)[0]
        lo = max(i[0] - 1, 0)
        y[g] = ((p[i[-1]] / p[lo]) - (s[i[-1]] / s[lo])) * 100
    an = lambda lo, hi: np.nan if hi <= lo else ((p[hi] / p[lo]) ** (252 / (hi - lo)) - (s[hi] / s[lo]) ** (252 / (hi - lo))) * 100
    d = np.diff(np.log(p)) - np.diff(np.log(s))
    q = np.add.reduceat(d[:len(d) // 63 * 63], np.arange(0, len(d) // 63 * 63, 63))
    m = min(max(day("2019-12-31") - a, 1), len(p) - 1)
    r12 = np.array([d[i:i + 252].sum() for i in range(0, len(d) - 252, 21)])
    return dict(old=an(0, m), new=an(m, len(p) - 1), all=an(0, len(p) - 1), won=sum(v > 0 for v in y.values()), years=len(y), score=q.mean() * 4 / (q.std() * 2) * (len(d) / 252) ** .5, worst12=r12.min() * 100, drop=(p / np.maximum.accumulate(p) - 1).min() * 100, by=y)


def show(name, p, a):
    g = grade(p, a)
    print(f"{name:52} 2011-19 {g['old']:+5.1f} | 2020-26 {g['new']:+5.1f} | all {g['all']:+5.1f} | won {g['won']:2} of {g['years']} | score {g['score']:+.1f} | worst 12 months {g['worst12']:+.0f} | " + " ".join(f"{str(k)[2:]}:{v:+.0f}" for k, v in g["by"].items()), flush=True)
    return g


if __name__ == "__main__":
    U = universe()
    print("days", N, DATES[0], DATES[-1], "| share classes", M, "| can be bought, by year", {y: int(U[YEAR == y].sum(1).mean()) for y in range(2011, 2027)})
    a = day("2012-01-03")
    R = returns()
    ew = np.r_[1, np.cumprod(1 + np.array([R[t + 1][U[t]].mean() for t in range(a, N - 1)]))]
    show("all 1,000 in equal amounts, no costs", ew, a)
    V = np.where(U, value(), 0)
    show("all 1,000 by size, no costs (should be close to SPY)", np.r_[1, np.cumprod(1 + np.array([(R[t + 1] * V[t]).sum() / V[t].sum() for t in range(a, N - 1)]))], a)
    for e in ("RSP", "IWB", "MDY"):
        show(e + " (a real fund, to compare)", np.r_[1, np.cumprod(1 + ETFS[e].values[a + 1:])], a)
    t = day("2015-06-30"); o = np.argsort(-V[t])[:12]
    print("biggest in June 2015:", [(CO.symbol.iloc[j], round(V[t, j] / 1e9)) for j in o])
    t = N - 40; o = np.argsort(-V[t])[:12]
    print("biggest at the end:", [(CO.symbol.iloc[j], round(V[t, j] / 1e9)) for j in o])
