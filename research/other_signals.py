"""Insiders, Congress and signs of bets against a stock, as signals (sources 2, 3 and 4, Dec 28, 2026). Higher = better.

    from other_signals import signals        signals()["insiders buying"][day, stock]

HOW, set before any test was run. Everything counts from the first close after it was public (after 3:30pm = next day; a source with
only a date and no hour = next day), and looks back 90 calendar days unless said otherwise.
- insiders buying      officers and directors who bought on the open market with their own money: number of people, plus a little for the
                       dollars as a share of what the stock usually trades in a day. Buys under $10,000, owners of 10%+ who hold no job there, and buys on a preset plan are left out
- insiders together    the same, but only when 2 or more people bought within 30 days (0 otherwise)
- insiders net         people who bought minus people who sold without a preset plan
- Congress buying      members who bought minus members who sold, quick reports only, stocks only
- few failed deliveries   failed deliveries of the newest half month public, against what the stock usually trades in a day. Fewer = better
- few funds against    US funds with a short position in their newest report (reports of the last 100 days). Fewer = better
- few puts             put options against call options in big managers' newest reports, without firms that hold options on 100+ stocks (they balance books). Fewer = better
- not bet against      the average rank of those three
"""
import functools
import glob
import os
import re

import numpy as np
import pandas as pd

from kit import *

OUTSIDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "outside")
plain = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper())
COL = {plain(s): j for j, s in enumerate(STOCKS)}
DAYNO = np.array(DATES, "datetime64[D]").astype(int)
USUAL = np.exp(pd.DataFrame(np.log(np.where(np.isfinite(DOLLARS), DOLLARS, np.nan))).rolling(63, min_periods=20).mean().values)     # dollars traded on a usual day


def row_of(public):
    """The first trading day whose close comes after the news. A date without an hour counts from the next day."""
    p = pd.Series(public).astype(str)
    has_hour = p.str.len() > 10
    t = pd.to_datetime(p.where(has_hour, p.str[:10] + " 23:59"), errors="coerce") + pd.Timedelta(hours=8, minutes=30)
    return np.where(t.notna(), np.searchsorted(DATES, t.dt.strftime("%Y-%m-%d").fillna("9999").values), N)


def people(rows, cols, who, days):
    """Different people per stock in the last so many calendar days: each person counts once however often they traded."""
    out = np.zeros((N, M), np.float32)
    d = pd.DataFrame({"r": rows, "c": cols, "w": who}).drop_duplicates().sort_values(["c", "w", "r"])
    nxt = d.groupby(["c", "w"]).r.shift(-1).fillna(N).astype(int).values
    stop = np.minimum(np.searchsorted(DAYNO, DAYNO[d.r.values] + days), nxt)
    np.add.at(out, (d.r.values, d.c.values), 1)
    ok = stop < N
    np.add.at(out, (stop[ok], d.c.values[ok]), -1)
    return np.cumsum(out, 0)


def summed(rows, cols, v, days):
    out = np.zeros((N, M))
    np.add.at(out, (rows, cols), v)
    stop = np.searchsorted(DAYNO, DAYNO[rows] + days)
    ok = stop < N
    np.add.at(out, (stop[ok], cols[ok]), -v[ok])
    return np.cumsum(out, 0)


def numbers_to_stocks():
    from company_results import owners
    return {k: v[0][0] for k, v in owners().items()}


def insiders():
    cik = numbers_to_stocks()
    b = pd.read_csv(os.path.join(OUTSIDE, "insider_buys.csv.xz"), dtype={"cik": str, "person": str, "report": str, "plan": str}, low_memory=False)
    s = pd.concat([pd.read_csv(f, dtype={"cik": str, "person": str, "report": str, "plan": str}, low_memory=False) for f in sorted(glob.glob(os.path.join(OUTSIDE, "insider_sales_*.csv.xz")))])
    out = []
    for x in (b, s):
        x = x[x.status.isin(["original", "added_by_amendment"]) & ~x["flags"].fillna("").str.contains("implausible|mismatch") & (x.plan != "1")]
        x = x[x.roles.fillna("").str.contains("director|officer")]
        c = x.cik.map(cik).map(lambda t: COL.get(plain(t), -1)).values
        r = row_of(x.public.values)
        ok = (c >= 0) & (r < N)
        out.append((r[ok], c[ok].astype(int), x.person.values[ok], np.nan_to_num(x.usd.values[ok])))
    (r, c, w, u), (r2, c2, w2, u2) = out
    big = pd.DataFrame({"r": r, "c": c, "w": w, "u": u}).groupby(["r", "c", "w"], as_index=False).u.sum()
    big = big[big.u >= 1e4]
    r, c, w, u = big.r.values, big.c.values, big.w.values, big.u.values
    size = np.log1p(summed(r, c, np.minimum(u, 1e9), 90).clip(0) / np.nan_to_num(USUAL, nan=1e12) * 100)
    n90, n30, sold = people(r, c, w, 90), people(r, c, w, 30), people(r2, c2, w2, 90)
    buying = n90 + .2 * size
    return {"insiders buying": buying, "insiders together": np.where(n30 >= 2, n30 + .2 * size, 0), "insiders net": n90 - .5 * sold}


def congress():
    x = pd.read_csv(os.path.join(OUTSIDE, "officials_trades.csv.xz"), dtype=str, keep_default_na=False)
    x = x[(x.form == "ptr") & (x.kind.isin(["stock", "other"])) & x.what.isin(["purchase", "sale_full", "sale_partial"])]
    # `replaced` points at a line that repeats this trade, sometimes a later correction. Dropping those would use the future, so keep the first time each trade was seen
    x = x.sort_values("filed").drop_duplicates(["member_id", "member", "ticker", "traded", "what", "low"])
    c, r = x.ticker.map(lambda t: COL.get(plain(t), -1)).values, row_of(x.filed.values)
    ok = (c >= 0) & (r < N)
    buy = (x.what == "purchase").values
    who = (x.member_id + x.member).values
    return {"Congress buying": people(r[ok & buy], c[ok & buy], who[ok & buy], 90) - people(r[ok & ~buy], c[ok & ~buy], who[ok & ~buy], 90)}


def against():
    out = {}
    f = pd.concat([pd.read_csv(p) for p in sorted(glob.glob(os.path.join(OUTSIDE, "bets_fails_*.csv.xz")))])
    f["usd"] = f.shares * f.price
    f = f.groupby(["public", "stock"], as_index=False).usd.sum()             # one half month
    X = np.full((N, M), np.nan)
    dates = sorted(f.public.unique())
    for i, p in enumerate(dates):
        g = f[f.public == p]
        a, b = row_of([p])[0], row_of([dates[i + 1]])[0] if i + 1 < len(dates) else N
        c = g.stock.map(lambda t: COL.get(plain(t), -1)).values
        v = np.zeros(M)
        v[c[c >= 0]] = g.usd.values[c >= 0]
        if a < N:
            X[a:b] = v / 11 / USUAL[a]
    out["few failed deliveries"] = -X
    u = pd.read_csv(os.path.join(OUTSIDE, "bets_funds.csv.xz"))
    u = u[u.kind == "stock"]
    c, r = u.stock.map(lambda t: COL.get(plain(t), -1)).values, row_of(u.public.values)
    ok = (c >= 0) & (r < N)
    n = people(r[ok], c[ok], u.fund.values[ok], 100).astype(float)
    n[:max(day("2019-12-31"), 0)] = np.nan
    out["few funds against"] = -n
    p = pd.concat([pd.read_csv(q, dtype={"manager": str}) for q in sorted(glob.glob(os.path.join(OUTSIDE, "bets_puts_*.csv.xz")))])
    many = p.groupby(["manager", "quarter"]).stock.transform("nunique")
    p = p[(many < 100) & (p.usd_doubtful != 1)]
    p["c"], p["r"] = p.stock.map(lambda t: COL.get(plain(t), -1)), row_of(p.public.values)
    p = p[(p.c >= 0) & (p.r < N)]
    a, b = (people(p.r[p.side == s].values, p.c[p.side == s].values, p.manager[p.side == s].values, 100) for s in ("put", "call"))
    out["few puts"] = np.where(a + b >= 3, -(a - b) / (a + b + 2), np.nan)
    three = np.stack([pd.DataFrame(np.where(BUYABLE, x, np.nan)).rank(axis=1, pct=True).values for x in out.values()])
    out["not bet against"] = np.where(np.isfinite(three).sum(0) >= 2, np.nanmean(three, 0), np.nan)
    return out


@functools.lru_cache(1)
def signals():
    return {k: np.asarray(v, np.float32) for d in (insiders(), congress(), against()) for k, v in d.items()}


if __name__ == "__main__":
    yrs = np.array([c[:4] for c in DATES])
    for k, x in signals().items():
        print(f"{k:24}", {y: (f"{(np.isfinite(x) & BUYABLE)[yrs == y].sum() / BUYABLE[yrs == y].sum():.0%} known", f"{((x > 0) & BUYABLE)[yrs == y].sum() / BUYABLE[yrs == y].sum():.0%} above 0") for y in ("2020", "2023", "2026")})
