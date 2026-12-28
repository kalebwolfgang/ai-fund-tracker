"""Company results as signals (source 1 of 4, Dec 27, 2026): do stocks do better when sales speed up, profit and margins grow, or shares shrink?

    cd research && python company_results.py            tests all seven signals (about 20 minutes)
    cd research && python company_results.py check      coverage, delays and a few companies to compare with their reports
    from company_results import signals                 the tables themselves: signals()["sales speeding up"][day, stock]

Data: ../data/outside/results_*.csv.xz (gathered by gather/company_results.py).

HOW IT IS WORKED OUT, set before any test was run:
- A report counts from the first close after the SEC published it (after 3:30pm New York time means the next trading day), and until
  the next one, for 200 days at most. Only 10-Q, 10-K, 20-F and 40-F count, with their corrections from the day they came.
- One quarter against the same quarter a year before. Both mostly come from the same report, so splits and renamed or merged
  companies don't distort it. The last quarter of a year is the year minus the first nine months.
- sales growth        sales against a year before
- sales speeding up   that growth, minus the growth in the quarter before
- profit              change in the quarter's profit over a year, as a share of all the company owns
- margins             change in operating profit per dollar of sales over a year (net profit where operating isn't given)
- fewer shares        shares against a year before, fewer is better
- profitable          gross profit of the quarter as a share of all it owns (sales minus costs where gross isn't given)
- all together        the average rank of sales speeding up, profit, margins and fewer shares (at least 3 of the 4 known)
"""
import functools
import glob
import os
import sys

import numpy as np
import pandas as pd

from kit import *

OUTSIDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "outside")
FORMS = {"10-Q", "10-K", "20-F", "40-F", "10-KT", "10-QT"}
FORMS |= {f + "/A" for f in FORMS}
FLOWS = ["revenue", "cost_of_revenue", "gross_profit", "operating_income", "net_income"]
SHORTER = {"year": ("nine_months", 91), "nine_months": ("half_year", 91), "half_year": ("quarter", 91)}
FRESH = 200                                    # days a report stays in use


def owners():
    """SEC number -> [(stock, first day, last day)]. A number that only once or twice carried the ticker is a typo in a filing."""
    m = pd.read_csv(os.path.join(OUTSIDE, "results_companies.csv"), dtype=str, keep_default_na=False)
    m["seen"] = m.seen.astype(int)
    plain = lambda s: "".join(c for c in s if c.isalnum())
    col, out = {plain(s): s for s in STOCKS}, {}
    for t, g in m.groupby("ticker"):
        s = col.get(plain(t))
        if s is None:
            continue
        good = g[(g.cusip != "") | (g.seen >= 10)]
        good = good if len(good) else g.head(1)
        for r in good.itertuples():
            # alone: all its reports. With others: only while it had the ticker (a reused ticker, or a new parent company)
            one = len(good) == 1
            out.setdefault(r.cik, []).append((s, "0" if one or not r.first else r.first, "9" if one or not r.last else str(pd.Timestamp(r.last) + pd.Timedelta(days=45))[:10]))
    return out


@functools.lru_cache(1)
def reports():
    """One row per report: when it was public and what it says about its newest quarter, using only that and earlier reports."""
    use = ["cik", "public", "end", "kind", "form", "currency", "report", "total_assets", "shares_diluted_weighted", "shares_basic_weighted"] + FLOWS
    x = pd.concat([pd.read_csv(f, usecols=use, dtype={"cik": str}) for f in sorted(glob.glob(os.path.join(OUTSIDE, "results_2*.csv.xz")) + [os.path.join(OUTSIDE, "results_foreign.csv.xz")])])
    x = x[x.form.isin(FORMS)]
    x["e"] = (pd.to_datetime(x.end) - pd.Timestamp("2000-01-01")).dt.days
    x["shares"] = x.shares_diluted_weighted.fillna(x.shares_basic_weighted)
    x = x.sort_values(["cik", "public", "report", "e"])
    items, rows = FLOWS + ["shares"], []
    for cik, g in x.groupby("cik", sort=False):
        known, assets = {}, {}                 # (item, kind) -> {end: value}, the newest version known so far

        def at(d, e, room=12):
            """The value of the period ending on day e, give or take a few days (many companies end on a Saturday)."""
            if e in d:
                return d[e]
            k = min(d, key=lambda q: abs(q - e), default=None)
            return d[k] if k is not None and abs(k - e) <= room else np.nan

        def quarter(item, e):
            v = at(known.get((item, "quarter"), {}), e)
            for kind, (less, days) in SHORTER.items():
                if v == v or item == "shares":
                    break
                v = at(known.get((item, kind), {}), e) - at(known.get((item, less), {}), e - days, 15)
            return v
        for rep, r in g.groupby("report", sort=False):
            a = r[["e", "kind", "total_assets"] + items].values
            for row in a:
                e = int(row[0])
                if row[2] == row[2]:
                    assets[e] = row[2]
                for item, v in zip(items, row[3:]):
                    if v == v:
                        known.setdefault((item, row[1]), {})[e] = v
            ends = [int(q[0]) for q in a if q[1] in ("quarter", "year", "half_year", "nine_months") and any(v == v for v in q[3:8])]
            if not ends:
                continue
            e, o = max(ends), {}
            for item in FLOWS:
                o[item], o[item + "_ago"] = quarter(item, e), quarter(item, e - 365)
            now_, ago = quarter("revenue", e - 91), quarter("revenue", e - 91 - 365)
            for kind in ("quarter", "year"):    # shares: like with like inside one length of period
                d = known.get(("shares", kind), {})
                o["shares"], o["shares_ago"] = at(d, e), at(d, e - 365)
                if o["shares"] == o["shares"] and o["shares_ago"] == o["shares_ago"]:
                    break
            rows.append(dict(cik=cik, public=r.public.iloc[0], form=r.form.iloc[0], end=e, assets=at(assets, e), before=now_, before_ago=ago, **o))
    return pd.DataFrame(rows)


def measures(r):
    """The six numbers of every report."""
    up = lambda a, b: np.where((b > 0) & (a >= 0), np.log((a + 1e5) / (b + 1e5)), np.nan)
    m = pd.DataFrame(index=r.index)
    m["sales growth"] = np.clip(up(r.revenue, r.revenue_ago), -2, 2)
    m["sales speeding up"] = m["sales growth"] - np.clip(up(r.before, r.before_ago), -2, 2)
    m["profit"] = np.clip((r.net_income - r.net_income_ago) / r.assets.where(r.assets > 0), -1, 1)
    p, q = r.operating_income.fillna(r.net_income), r.operating_income_ago.where(r.operating_income.notna(), r.net_income_ago)
    m["margins"] = np.clip(p / r.revenue.where(r.revenue > 1e6), -3, 3) - np.clip(q / r.revenue_ago.where(r.revenue_ago > 1e6), -3, 3)
    m["fewer shares"] = -np.clip(np.log((r.shares / r.shares_ago).where((r.shares > 0) & (r.shares_ago > 0))), -1.5, 1.5)
    m["profitable"] = np.clip(r.gross_profit.fillna(r.revenue - r.cost_of_revenue) / r.assets.where(r.assets > 0), -1, 1)
    return m


@functools.lru_cache(1)
def signals():
    r = reports().reset_index(drop=True)
    m, own = measures(r), owners()
    at = pd.to_datetime(r.public)
    first = (at + pd.Timedelta(hours=8, minutes=30)).dt.strftime("%Y-%m-%d").values       # after 3:30pm counts as the next day
    row, col = np.searchsorted(DATES, first), {s: j for j, s in enumerate(STOCKS)}
    day_no = pd.to_datetime(pd.Series(DATES)).values.astype("datetime64[D]").astype(int)
    pub_no = pd.to_datetime(pd.Series(first)).values.astype("datetime64[D]").astype(int)
    ends, names, v = r.end.values, list(m.columns), m.values
    X = np.full((len(names), N, M), np.nan, np.float32)
    newest = {}
    for i in np.lexsort((r.public.values,)):
        for s, a, b in own.get(r.cik[i], []):
            if not a <= r.public[i][:10] <= b or row[i] >= N or ends[i] < newest.get(s, -9**9):    # a late correction of an older quarter
                continue
            newest[s] = ends[i]
            stop = np.searchsorted(day_no, pub_no[i] + FRESH)
            X[:, row[i]:, col[s]] = np.nan
            X[:, row[i]:stop, col[s]] = v[i][:, None]
    o = {k: X[i] for i, k in enumerate(names)}
    four = np.stack([pd.DataFrame(np.where(BUYABLE, o[k], np.nan)).rank(axis=1, pct=True).values for k in ("sales speeding up", "profit", "margins", "fewer shares")])
    o["all together"] = np.where(np.isfinite(four).sum(0) >= 3, np.nanmean(four, 0), np.nan).astype(np.float32)
    return o


def check():
    r, S = reports(), signals()
    d = (pd.to_datetime(r.public).dt.normalize() - (pd.Timestamp("2000-01-01") + pd.to_timedelta(r.end, "D"))).dt.days
    d = d[r.form.isin(["10-Q", "10-K"])]
    print("reports", len(r), "| companies", r.cik.nunique(), "| days from quarter end to public: usual", d.median(), ", 9 in 10 within", d.quantile(.9))
    yrs = np.array([c[:4] for c in DATES])
    print("share of buyable stocks with a number, by year")
    print(pd.DataFrame({k: {y: round((np.isfinite(x) & BUYABLE)[yrs == y].sum() / BUYABLE[yrs == y].sum() * 100) for y in sorted(set(yrs)) if BUYABLE[yrs == y].any()} for k, x in S.items()}).to_string())
    print("\nlast three months:", {c: int(round((np.isfinite(S["profit"][day(c)]) & BUYABLE[day(c)]).sum() / BUYABLE[day(c)].sum() * 100)) for c in ("2026-09-30", "2026-10-30", "2026-11-30", "2026-12-24")})
    m = pd.concat([r, measures(r)], axis=1)
    m["end"] = (pd.Timestamp("2000-01-01") + pd.to_timedelta(m.end, "D")).dt.strftime("%Y-%m-%d")
    for n, c in (("NVIDIA", "0001045810"), ("Walmart", "0000104169"), ("Disney", "0001744489")):
        print("\n" + n); print(m[m.cik == c].tail(9)[["public", "form", "end", "revenue", "revenue_ago", "net_income", "shares", "shares_ago", "sales growth", "sales speeding up", "margins"]].to_string())


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    else:
        for k, x in signals().items():
            if len(sys.argv) < 2 or k in sys.argv[1:]:
                try_signal(k, x)
