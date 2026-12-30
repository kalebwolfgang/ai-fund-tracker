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


def _yahoo(dates):
    """(ticker, None) -> daily log returns with splits taken out, 2018 on, for stocks that still trade (the older testing kit's prices)."""
    import kit
    at = {d: i for i, d in enumerate(dates)}
    r, out = np.log1p(np.clip(kit.RET, -.95, 9)), {}
    own = [(i, at[d]) for i, d in enumerate(kit.DATES) if d in at]
    a, b = np.array([x for x, _ in own]), np.array([y for _, y in own])
    for j, s in enumerate(kit.STOCKS):
        y = np.zeros(len(dates), np.float32); y[b] = r[a, j]; out[(str(s).upper(), None)] = y
    return out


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
    if "later" in co:          # added Dec 30, 2026: a company with a new number at the SEC after a merger (Disney 2019, Marvell 2021, BlackRock 2024) keeps having reports: the new number's follow the old one's. A stock that is younger than the old company's last report has always been the new one's.
        end_, other = num.groupby("cik").end.max(), co.groupby("cik").k.nunique(); more = []
        for i in co.index[co.later.notna()]:
            old, new_ = co.cik[i], str(co.later[i]).split(".")[0].zfill(10); stop = end_.get(old, -1)
            if stop < 0 or (pd.Timestamp("2000-01-01") + pd.Timedelta(days=int(stop))).strftime("%Y-%m-%d") < co["first"][i] or other.get(old, 1) > 1: co.loc[i, "cik"] = new_
            else: more.append(num[(num.cik == new_) & (num.end > stop)].assign(cik=old))
        print("companies that went on under a new number:", len(more), "| under the new one from the start:", int(co.later.notna().sum()) - len(more))
        num = pd.concat([num] + more)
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
    keep, R, C, F, notes, refused = [], [], [], [], [], []
    second, sym = _yahoo(dates), {k: str(a).upper() for k, a, z in zip(co.k, co.symbol, co["last"]) if z >= "2026-06-01"}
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
            s = s[s.shares > 1e5]
        for a in np.where(np.abs(e) > .28)[0]:
            r = np.exp(-e[a])                   # 2 = a 2 for 1 split, 0.1 = 1 for 10
            best = min([1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50] + [1 / z for z in (2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50, 100)] + [4 / 3, 2.5], key=lambda z: abs(np.log(r / z)))
            off = abs(np.log(r / best))
            second_ = second.get((sym.get(k), None)) if k in sym else None
            if off > .16 or i[a + 1] - i[a] > (60 if second_ is not None and second_[i[a] + 1:i[a + 1] + 1].any() else 15):          # an old price: only with the second source (Cintas, 4 for 1, September 2024)
                continue
            agree = None
            if g is not None and len(s):        # the share count for one and the same quarter, as told before and after the split
                before, after = s[s.row <= i[a]], s[(s.row > i[a + 1]) & (s.row <= i[a + 1] + 320)]
                for z in after.itertuples():
                    b = before[(before.end - (z.end - 365)).abs() <= 10]
                    if len(b) and z.shares_ago == z.shares_ago and b.shares.iloc[-1] > 0:
                        agree = abs(np.log(z.shares_ago / b.shares.iloc[-1] / best)) < .12
                        break
            why = "" if agree is None else "count"
            if agree is None and g is not None and len(s):          # the newest count before against the first one after
                u, v_ = s[s.row <= i[a]].shares, s[(s.row > i[a + 1]) & (s.row <= i[a + 1] + 200)].shares
                if len(u) and len(v_):
                    q_ = v_.iloc[0] / u.iloc[-1]
                    if abs(np.log(q_ / best)) < .12 and abs(np.log(best)) > .25: agree, why = True, "count"
                    elif abs(np.log(q_)) < .12: agree, why = False, "count"
            if agree is None or why == "" or not agree:             # a second price source (Yahoo, splits and parts given to the shareholders, like VMware by Dell, already out): it shows a crash, but not those
                y = second.get((sym.get(k), None)) if k in sym else None
                if y is not None:
                    d0, d1 = i[a], i[a + 1]
                    m_ = np.nansum(y[d0 + 1:d1 + 1])          # FIXED Dec 29, 2026, 10:30pm: only the days between the two prices. It also took the day before and after, so a crash right after a jump looked like no fall at all and was wiped out as a split (GameStop June 7, 2024, 24 cases in stocks that could be bought)
                    # FIXED Dec 30, 2026: the second source leaves out the wildest days (0.0), so a real jump looked like a reverse split (Moderna, Aug 19, 2026, +171%). No number is no proof.
                    if y[max(d0 - 5, 0):d1 + 5].any() and not (best < 1 and (y[d0 + 1:d1 + 1] == 0).any()):
                        agree, why = bool(abs(m_ - e[a]) > abs(m_ - e[a] - np.log(best))), "yahoo"
            # FIXED Dec 28, 2026, 3pm: with no proof either way, a fall of a third used to be taken for a 3 for 2 split (ServiceNow, Oct 30, 2026), which wiped out real crashes. Now it needs a whole split of 2 or more, or a reverse one, that fits to 2%.
            if agree or (agree is None and off < .02 and (best >= 2 and best != 2.5 and np.exp(x[a]) > 20 or best < 1 and np.exp(x[a]) < 12)):
                e[a] += np.log(best)
                f[:i[a + 1]] *= best
                notes.append((k, dates[i[a + 1]], round(best, 3), why or "exact jump"))
            else:
                refused.append((k, dates[i[a + 1]], round(best, 3), why or "no proof"))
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
    print("share classes", len(keep), "| splits taken out", len(notes), "by proof:", pd.Series([z[3] for z in notes]).value_counts().to_dict(), "| jumps left as real:", pd.Series([z[3] for z in refused]).value_counts().to_dict())
    return dict(dates=dates, keep=keep, R=R, C=C, F=F, etfs=etfs, num=num, cik=[cik[k] for k in keep], co=co.set_index("k").loc[keep], notes=notes, refused=refused)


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


def right_shares(cik, own, cover, by_eps, ago=None, end=None):
    """The best guess of the shares in investors' hands for every report, using only it and earlier ones (rows sorted by company, then by day public). Third version, Dec 28, 2026, 2:50pm; checked against the next report's average and 152 published values.
    own = the report's average for the quarter; the most exact. cover = its other count, which can be all shares ever issued (McDonald's: 1,661 million for 712). by_eps = own was worked out from profit per share.
    0. Both given and cover at 80 to 103% of own, or suddenly up to 30% higher: cover, the exact count of one day.   1. own, if it fits the company's last good count (within a fifth, half as strict when it is worked out).   2. cover, put right by how far it usually is from own.
    3. A number that doesn't fit is only believed when the next report, or the other count now, says the same: a typing error doesn't come twice, a merger or a split does.   4. Nothing given: the last good count, for up to 2 years."""
    n, out = len(cik), np.full(len(cik), np.nan)
    last = None
    for i in range(n):
        if cik[i] != last:
            last, good, gaps, doubt, old, by_end = cik[i], np.nan, [], np.nan, 0, {}
        A = cover[i] if cover[i] > 0 else np.nan
        B = own[i] if own[i] > 0 else np.nan
        usual = np.median(gaps[-6:]) if len(gaps) >= 2 else (gaps[-1] if gaps else 1.)
        A_ = A / usual if .2 < usual < 5 and abs(usual - 1) > .05 else A
        for f in (1e3, 1e6):                      # given in thousands or millions (McDonald's: 711.1)
            if B == B and B < 1e6 and any(z == z and abs(np.log(B * f / z)) < .25 for z in (good, A, A_)):
                B *= f
                break
        near = lambda x, y, r: x == x and y == y and abs(np.log(x / y)) < r
        if ago is not None:                       # last year's count given again in new shares = there was a split since (CrowdStrike 4 for 1, with no new count in the report)
            was = next((by_end[e] for e in range(end[i] - 375, end[i] - 354) if e in by_end), np.nan)
            k = ago[i] / was if ago[i] > 1e5 and was == was else 1.
            k = 1. if k > 60 or k < 1 / 150 else k             # a report that got its units wrong, this year and last year alike, looked like a 1,000 for 1 split (Aeluma, May 2026)
            if (k > 1.35 or k < .7) and good == good and not near(B, good, .25) and (B != B or near(B, good * k, .25)):
                good *= k; gaps = []; A = A if near(A, good, .3) else np.nan; A_ = A
            if B == B and not by_eps[i]:
                by_end[end[i]] = B
        room = .1 if by_eps[i] else .18
        v, r = np.nan, A / B
        if .8 <= r <= 1.03 or (1.03 < r < 1.3 and len(gaps) >= 2 and np.median(gaps[-6:]) <= 1.03):
            v = A                                 # own is with the shares promised to staff, cover without: a little lower is right. Suddenly higher = new shares sold since.
        elif near(A, B, .06):
            v = B
        if v != v and near(B, doubt, .15):
            v = B                                 # the second report in a row that says so
        for x in (B, A_) if v != v else ():
            if x == x and (good != good or near(x, good, room)):
                v = x
                break
        if v != v:
            for x in (B, A_, A):
                if x == x and (near(x, doubt, .15) or (x is not A_ and near(A, B, .06))):
                    v = x
                    break
        if v != v and old >= 1 and ago is not None and not by_eps[i] and good == good and near(B, ago[i], .3) and B > 1e6 and 1 / 60 < B / good < 60:
            v = B                                 # the last good count is old, and this report gives about the same for a year ago (added Dec 30, 2026)
        if v == v:
            good, doubt, old = v, (B if B == B and not near(B, v, .2) else np.nan), 0
        else:
            doubt, old = next((x for x in (B, A_) if x == x), doubt), old + 1
            v = good if old <= 8 else np.nan
        if A == A and near(B, v, .2) and .1 < A / B < 10:
            gaps.append(A / B)
        out[i] = v if v == v and v < 6e10 else np.nan
    return out


def _adr(cik, public):
    """How many shares are in one paper traded here, for the few foreign companies with 10-K reports (data/labels/adr_ratio.csv, kept by hand)."""
    t = pd.read_csv(os.path.join(HERE, "..", "data", "labels", "adr_ratio.csv"), dtype={"cik": str}); out = np.ones(len(cik)); c = pd.Series(cik).str.zfill(10).values; p = pd.Series(public).str[:10].values
    for r in t.itertuples():
        out[(c == r.cik) & (p >= r.since)] = r.shares_in_one
    return out


def _fix_share_counts():
    """NUM["shares_out"] = the number for the company's value; NUM["shares"] stays the report's own average, without typing errors, for "fewer shares than a year ago"."""
    by = (NUM.shares_by == "profit per share").values if "shares_by" in NUM else np.zeros(len(NUM), bool)
    v = right_shares(NUM.cik.values, NUM.shares.values, NUM.shares_out.values, by, NUM.shares_ago.values, NUM.end.values.astype(int))
    b = NUM.shares.values.copy()
    for f in (1e3, 1e6):
        b = np.where((b < 1e6) & (np.abs(np.log(b * f / v)) < .3), b * f, b)
    ago = NUM.shares_ago.values.copy()
    for f in (1e3, 1e6):
        ago = np.where((ago < 1e6) & (np.abs(np.log(ago * f / v)) < .7), ago * f, ago)
    NUM["shares_ago"] = ago
    NUM["shares_out"] = v / _adr(NUM.cik.values, NUM.public.values)
    NUM["shares"] = np.where((b > v / 3) & (b < v * 3), b, np.nan)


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
    # FIXED Dec 30, 2026: the class with the most prices was taken, sometimes a preferred share or a bond of the same company (Citigroup, Ford, AT&T, Prudential: 1 in 100 of all looks). Out now: other funds under the same number, warrants, and a class
    # that costs about its face value of 25 or 100 and swings less than 0.6 of what another class does.
    other = CO.company.astype(str).str.contains(r"EXCHANGE? TRADED|\bEXCH TRADED|\bWTS?\b|\bWARRANTS?\b|CONTINGENT VALUE", regex=True).values
    swing = lambda t, j: np.std(LR[max(t - 250, 0):t, j])
    for t in range(245, N, 21):                         # who is in is settled once a month
        x = mv[t].copy()
        for c in {CIK[j] for j in np.where(np.isfinite(x))[0]}:
            js = [j for j in _col[c] if np.isfinite(x[j])]
            if len(js) > 1:
                x[[j for j in js if other[j]]] = np.nan; js = [j for j in js if not other[j]] or js
                sw = {j: swing(t, j) for j in js}; most = max(sw.values())
                par = [j for j in js if sw[j] < .6 * most and str(KS[j])[6:8] != "10" and (14 < PRICE[t, j] < 31 or 90 < PRICE[t, j] < 112)]
                x[par] = np.nan; js = [j for j in js if j not in par]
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
