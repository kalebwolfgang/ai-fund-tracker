"""The slow data of the pretend accounts, made by itself every week (Kaleb, Dec 30, 2026: "as much of this project automated as possible"). Plain Python, no AI. Before that it was made by hand from the research files about every three months.

  data/labels/company_size.csv   shares and a year of research spending of every US stock tracked funds own
  data/labels/company_fame.csv   how often big outlets named it, and its place in the funds of managers who pick
  data/labels/k7_more.csv        the same for companies among the 1,000 biggest that no tracked fund owns
  data/labels/k7_clues.csv       places 0 to 1 among the 1,000 biggest: sales speeding up, profit up, developers' talk, managers' money in it, managers buying, good money; tech or not; a big takeover or not
  data/labels/k7_safe.csv        the best 40 banks and industry stocks, where money waits while tech is hot
  data/labels/tech.csv           only grows: tech companies new among the 110 biggest, so that their reports are read
  data/labels/sec_quarters.csv   the official sales of every tech quarter of the last year or so, to check what was read in the press releases
  data/labels/odd_numbers.csv    numbers that moved a lot in a week without a second one that says so: not bought on (collector/pickcheck.py)
  data/labels/other_fame.csv     news and managers of the stocks of our list that K7 doesn't pick from
  data/labels/all_companies.csv, data/status/missing.csv   every stock of our list with its numbers, and who is missing what (collector/coverage.py)
  data/status/slow.json          when, from what, and what was refused

HOW IT RUNS. .github/workflows/slow-data.yml every Saturday morning. It fetches open copies with the scripts in research/gather (prices, numbers, holders: SEC records from huggingface.co; news: GDELT; talk: Hacker News), then this file works out the rest. The big files are not saved, only these small ones.
SAME RULES AS THE TEST: research/all_buckets.py, talk.py, swarm/finance.py, swarm/industry.py. `python -m collector.slow check` compares with the files that are there.
NOTHING BAD GETS IN. A new file is only taken when it has nearly as many companies as before and still says about the same (the numbers in CHECKS). If not, the old file stays, the run turns red and GitHub sends an email. K7 itself stops deciding when a file is more than 240 days old.
"""
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys

import numpy as np
import pandas as pd

from collector import common, market, prices, votes

P = lambda *a: os.path.join(common.DATA, *a)
L = lambda *a: P("long", *a)
LABELS = lambda n: P("labels", n)
STATE = P("status", "slow.json")
NEWS_YEAR, TALK_YEAR = P("workings", "news_named_year.csv.xz"), P("workings", "talk_year.csv.xz")
TECH_READ = 110
BIGGEST, LOWEST, FRESH = 1000, 5.0, 200                       # a report counts for 200 days
WAS = {}                                                      # {a company's number at the SEC now: the one before its last merger}; its names in the news and in talk are still filed under the old one
SPELL = {"BFA": "BF-A", "BFB": "BF-B", "MOGA": "MOG-A", "HEIA": "HEI-A", "GEFB": "GEF-B", "LENB": "LEN-B", "UHALB": "UHAL-B", "ORCC": "OBDC", "BRKB": "BRK-B", "BRKA": "BRK-A"}
ADR = {r["ticker"]: float(r["shares_in_one"]) for r in market._read(LABELS("adr_ratio.csv"))}          # foreign companies with 10-K reports whose stock here is a paper for several shares (BeOne: 13). Kept by hand
RATIO = [1, 1.25, 4 / 3, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50] + [1 / z for z in (2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 35, 40, 45, 50, 60, 75, 80, 100, 125, 150, 200, 250)]
PAPERS = {"0001120193", "0000071691"}                          # Nasdaq and the New York Times: nearly every story that "names" them means the index or quotes the paper
NOT_COMMON = r"PFD|PREF|NON.?CUM|FANNIE|FREDDIE|FEDERAL (?:NATIONAL|HOME)|EXCHANGE? TRADED|\bEXCH TRADED|\bWTS?\b|\bWARRANTS?\b|CONTINGENT VALUE"
plain = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper())
np.seterr(divide="ignore", invalid="ignore")


class EVERY:
    """Says yes to every name (votes._raw asks "is this one of the names?")."""
    def __contains__(self, x):
        return True


def sector(s):
    """The industry fund a company belongs to, by its SEC industry number (as in the test, research/own_etf.py)."""
    r = lambda *z: any(a <= s <= b for a, b in z)
    if r((1200, 1399), (2900, 2999), (3533, 3533), (4600, 4619), (4922, 4924), (5170, 5172)): return "XLE"
    if r((2833, 2836), (3826, 3826), (3840, 3851), (5047, 5047), (5122, 5122), (6324, 6324), (8000, 8099), (8731, 8731)): return "XLV"
    if r((3570, 3579), (3660, 3679), (3825, 3825), (3827, 3827), (5045, 5045), (5065, 5065), (7370, 7374)): return "XLK"
    if r((4800, 4899), (7310, 7319), (7800, 7899), (2700, 2799)): return "VOX"
    if r((4950, 4959)): return "XLI"
    if r((4900, 4999)): return "XLU"
    if r((6500, 6599), (6798, 6798)): return "VNQ"
    if r((6000, 6799)): return "XLF"
    if r((100, 299), (2000, 2199), (2840, 2844), (5140, 5159), (5180, 5189), (5331, 5331), (5399, 5499), (5912, 5912)): return "XLP"
    if r((1000, 1499), (2400, 2499), (2600, 2699), (2800, 2899), (3200, 3399)): return "XLB"
    if r((1520, 1531), (2200, 2399), (2500, 2599), (3000, 3199), (3630, 3639), (3650, 3652), (3700, 3716), (3750, 3759), (3790, 3799), (3900, 3999), (5200, 5999), (7000, 7299), (7500, 7699), (7900, 7999), (8200, 8299)): return "XLY"
    return "XLI"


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
        B = B / 1e3 if B >= 6e10 else B           # given a thousand times too big (Taboola, Aug 2026: 291 billion)
        for f in (1e3, 1e6):                      # given in thousands or millions (McDonald's: 711.1)
            if B == B and B < 1e6 and any(z == z and abs(np.log(B * f / z)) < .25 for z in (good, A, A_)):
                B *= f
                break
        near = lambda x, y, r: x == x and y == y and abs(np.log(x / y)) < r
        if ago is not None:                       # last year's count given again in new shares = there was a split since (CrowdStrike 4 for 1, with no new count in the report)
            was = next((by_end[e] for e in range(end[i] - 375, end[i] - 354) if e in by_end), np.nan)
            k = ago[i] / was if ago[i] > 1e5 and was == was else 1.
            k = 1. if k > 60 or k < 1 / 150 else k             # not in the test's version: a report that got its units wrong, this year and last year alike, looked like a 1,000 for 1 split (Aeluma, May 2026)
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


def numbers():
    """Every report of companies that report like US companies, oldest first, with share counts put right (needs all years: a typing error is found by the reports before it)."""
    files = sorted(f for f in os.listdir(L()) if re.match(r"numbers_\d+_\d+\.csv\.xz", f))
    n = pd.concat([pd.read_csv(L(f), dtype={"cik": str, "shares_by": str}) for f in files], ignore_index=True)
    n = n[n.cik.isin(set(n[n.form.isin(["10-K", "10-Q"])].cik))].sort_values(["cik", "public"], kind="stable").reset_index(drop=True)          # foreign companies count shares that are not the ones traded here
    v = right_shares(n.cik.values, n.shares.values, n.shares_out.values, (n.shares_by == "profit per share").values, n.shares_ago.values, n.end.values.astype(int))
    n["raw_cover"], n["raw_own"], n["raw_eps"] = n.shares_out.values, n.shares.values, n.shares_eps.values if "shares_eps" in n else np.nan
    # The front page's own count wins where the guess is far from it and another number of the same report says the same (ServisFirst after its split, Hyperliquid Strategies; added Dec 30, 2026)
    if "front" in n:
        near = lambda a, b: np.abs(np.log(np.where(a > 0, a, np.nan) / np.where(b > 0, b, np.nan))) < .12
        fr = n.front.values
        wrong = (fr > 0) & ~(np.abs(np.log(fr / np.where(v > 0, v, np.nan))) < .15) & (near(fr, n.raw_cover.values) | near(fr, n.raw_own.values) | near(fr, n.raw_eps.values))
        v = np.where(wrong, fr, v)
    b = n.shares.values.copy()
    for f in (1e3, 1e6):
        b = np.where((b < 1e6) & (np.abs(np.log(b * f / v)) < .3), b * f, b)
    ago = n.shares_ago.values.copy()
    for f in (1e3, 1e6):
        ago = np.where((ago < 1e6) & (np.abs(np.log(ago * f / v)) < .7), ago * f, ago)
    n["shares_out"], n["shares_ago"], n["shares"] = v, ago, np.where((b > v / 3) & (b < v * 3), b, np.nan)
    n["cik"], n["day"] = n.cik.str.zfill(10), n.public.str[:10]
    return n[n.day >= n.day.max()[:3] + "0"].sort_values("public", kind="stable")


def known(n, day):
    """The newest report of every company known on `day`, not older than 200 days. The open copy gets a whole quarter at once, days or weeks after it is over: while it waits for the next one, the 200 days count back from its last day (else Costco and Micron would drop out every winter)."""
    first = (dt.date.fromisoformat(min(day, n.day.max())) - dt.timedelta(FRESH)).isoformat()
    x = n[n.day <= day]
    x = x[x.end >= x.groupby("cik").end.cummax()]              # a late paper about an older quarter doesn't count
    x = x.drop_duplicates("cik", keep="last")
    return x[x.day >= first].set_index("cik")


def companies():
    c = pd.read_csv(L("companies.csv"), dtype=str)
    c["cik"] = c.cik.str.zfill(10)
    if "was" in c:
        moved = c.dropna(subset=["was"])
        WAS.update(dict(zip(moved.cik, moved.was.str.zfill(10))))
    return c


def last_prices(day):
    """{SEC stock number: (last price, how many prices in a year, how much it swings)}"""
    y = int(day[:4])
    x = pd.concat([pd.read_csv(L(f"prices_{q}.csv.xz")) for q in (y - 1, y) if os.path.exists(L(f"prices_{q}.csv.xz"))])
    x = x[(x.day <= day) & (x.day > (dt.date.fromisoformat(day) - dt.timedelta(365)).isoformat())].sort_values(["k", "day"])
    g = x.groupby("k")
    swing = np.log(x.price).groupby(x.k).diff().groupby(x.k).std()
    o = pd.DataFrame({"price": g.price.last(), "day": g.day.last(), "n": g.size(), "swing": swing})
    return o[o.day >= (dt.date.fromisoformat(day) - dt.timedelta(60)).isoformat()], {k: list(zip(z.day, z.price)) for k, z in x.groupby("k")}


def common_stock(c, px):
    """One stock number per company: not a warrant, not a preferred share or a bond (about 25 or 100 dollars and calm), else the one with the most prices."""
    z = c[c.k.isin(px.index) & ~c.company.astype(str).str.contains(NOT_COMMON, regex=True)].copy()
    z["price"], z["n"], z["swing"] = z.k.map(px.price), z.k.map(px.n), z.k.map(px.swing)
    most = z.groupby("cik").swing.transform("max")
    par = (z.swing < .6 * most) & (z.k.str[6:8] != "10") & (z.price.between(14, 31) | z.price.between(90, 112))
    return z[~par].sort_values("n").drop_duplicates("cik", keep="last").set_index("cik")


def owned(c, day):
    """{US ticker: company number} of every stock tracked funds own."""
    own = pd.read_csv(LABELS("trend_stocks.csv"))
    own = sorted({t.replace("/", "-") for t in own.us_ticker.dropna()})          # BRK-B, as in the prices
    num = pd.read_csv(LABELS("sec_numbers.csv"))
    number, by_k = dict(zip(num.ticker.astype(str).str.replace("/", "-"), num.sec_number)), dict(zip(c.k, c.cik))
    late = c[c["last"] >= (dt.date.fromisoformat(day) - dt.timedelta(120)).isoformat()].sort_values("last")
    symbol = {plain(s): k for s, k in zip(late.symbol, late.cik)}
    alive = set(late.k)
    today = dict(zip(*[pd.read_csv(L("tickers_now.csv"), dtype=str)[q] for q in ("symbol", "cik")])) if os.path.exists(L("tickers_now.csv")) else {}          # the SEC's own list, for a stock with few prices yet (Liberty Live A)
    out = {}
    for t in own:
        k = number.get(t)
        out[t] = by_k.get(k) if k in alive else symbol.get(plain(t)) or today.get(plain(t)) or by_k.get(k)
    return {t: k for t, k in out.items() if k}, number, alive


def talkers(h, months, names):
    """month x company: how many different Hacker News writers name it, by the name most of them use that month (research/gather/talk_names.py: which names count, and if small letters do). The same function in the test (research/talk.py)."""
    x = h.merge(names, on="name")
    x = x[(x.form == "Upper") | (x.forms == "both")]
    x = x.groupby(["month", "cik", "name"]).people.sum().groupby(["month", "cik"]).max().unstack(fill_value=0)
    return x.reindex(months).fillna(0)


def talk(day, c):
    """Developers' talk: the share of Hacker News writers of the last 12 full months who name the company (research/talk.py, "dev level")."""
    h, months = pd.read_csv(L("hn_talk.csv.xz"), keep_default_na=False), pd.read_csv(L("hn_talk_months.csv"))
    if os.path.exists(TALK_YEAR):
        new = pd.read_csv(TALK_YEAR, keep_default_na=False)
        tot = new[new.name == "*all*"]
        h = pd.concat([h[~h.month.isin(tot.month)], new[new.name != "*all*"]])
        months = pd.concat([months[~months.month.isin(tot.month)], tot[["month", "people", "posts"]]])
    names = pd.read_csv(L("talk_names.csv"), dtype={"cik": str}, keep_default_na=False)
    last = sorted(m for m in months.month if m < day[:7])[-12:]
    x = talkers(h[h.month.isin(last)], last, names).sum()
    x = x[x >= 12]
    out = dict(zip(x.index, x))
    return {**{k: out[old] for k, old in WAS.items() if old in out}, **out}, last[-1]


def news(day):
    """(function company -> stories in the last 7, 30, 91 and 365 days that are there, newest day)"""
    d = pd.read_csv(L("news_named.csv.xz"), dtype={"day": str, "cik": str})
    if os.path.exists(NEWS_YEAR):
        new = pd.read_csv(NEWS_YEAR, dtype={"day": str, "cik": str})
        d = pd.concat([d[~d.day.isin(set(new.day))], new])
    d["day"] = d.day.str.replace("-", "")
    d = d[d.day <= day.replace("-", "")]
    days = sorted(d.day.unique())
    names = set(pd.read_csv(L("news_names.csv"), dtype=str).cik.str.zfill(10))
    d = d[(d.cik != "all") & d.day.isin(days[-365:])]
    d["cik"] = d.cik.str.zfill(10)
    sums = [d[d.day.isin(days[-k:])].groupby("cik").stories.sum() for k in (7, 30, 91, 365)]
    count = lambda k: [int(max(s.get(k, 0), s.get(WAS.get(k), 0))) if k in names or WAS.get(k) in names else "" for s in sums]
    return count, f"{days[-1][:4]}-{days[-1][4:6]}-{days[-1][6:]}"


def finance(sic, now, year, two, value):
    """Good, not dear, fewer shares: research/swarm/finance.py, each number ranked among companies of the same kind."""
    g, ix = sic // 100, now.index
    kind = pd.Series(np.select([g.isin([60, 61]), g.isin([63, 64]), (g == 65) | (sic == 6798)], [0, 1, 3], 2), ix)
    land = kind == 3
    r = lambda x: pd.Series(np.asarray(x, float), ix).replace([np.inf, -np.inf], np.nan).groupby(kind).rank(pct=True)
    looks = [x.reindex(ix) for x in (now, year, two)]
    equity = [x.common_equity.where(x.common_equity.notna(), x.total_equity) for x in looks]
    own = [x.operating_cash_flow.where(land, x.net_income) for x in looks]
    back = [o / x.total_assets.where(land, e.where(e > 0)) for o, x, e in zip(own, looks, equity)]
    several = lambda z, how: getattr(pd.concat(z, axis=1), how)(axis=1).where(pd.concat(z, axis=1).notna().sum(axis=1) >= 2)
    both = lambda a, b: pd.concat([a, b], axis=1).mean(axis=1)
    so = [x.shares_out for x in looks]
    good = both(r(back[0]), r(several(back, "min")))
    cheap = both(r(own[0] / value), r(several([o / s for o, s in zip(own, so)], "mean") * so[0] / value))
    fewer = both(r(-so[0] / so[1]), r(-so[0] / so[2]))
    x = pd.concat([good, cheap, fewer], axis=1)
    return x.fillna(.5).mean(axis=1).where(x.notna().sum(axis=1) >= 2)


def industry(now, year, two, value):
    """Lasting cash returns, free cash and buybacks against price, fewer shares: research/swarm/industry.py."""
    ix = now.index
    looks = [x.reindex(ix) for x in (now, year, two)]
    lasting = pd.concat([x.operating_cash_flow / x.total_assets.where(x.total_assets > 0) for x in looks], axis=1).mean(axis=1)
    there = now.net_income.notna() | now.operating_cash_flow.notna()
    free = (now.operating_cash_flow - now.capital_expenditure.abs().fillna(0)) / value
    x = pd.concat([lasting.rank(pct=True), free.rank(pct=True), (now.share_repurchase.abs().fillna(0).where(there) / value).rank(pct=True), (-now.shares / now.shares_ago).rank(pct=True)], axis=1)
    return x.fillna(.5).mean(axis=1).where(x.notna().sum(axis=1) >= 2)


def make(day=None):
    """{file: table} as of `day`, and what they are made from."""
    raw = votes._raw(EVERY(), None)
    newest = max(max(v) for v in raw.values())
    day = day or newest
    c, n = companies(), numbers()
    now, ago = known(n, day), lambda k: known(n, (dt.date.fromisoformat(day) - dt.timedelta(k)).isoformat())
    px, sec_prices = last_prices(day)
    one = common_stock(c, px)
    own, number, alive = owned(c, day)
    stories, news_to = news(day)
    h = pd.read_csv(L("holders.csv.xz"), dtype={"k": str})
    late = (dt.date.fromisoformat(day) - dt.timedelta(45)).isoformat()          # a quarter's reports are in 45 days after its end
    quarter = max(q for q in h.quarter.unique() if q <= late)
    h = h[h.quarter == quarter].set_index("k")
    h["net"] = (h["new"] + h.up - h.down - h.gone) / h.pickers.clip(lower=5)
    recent = c[(c["last"] >= (dt.date.fromisoformat(day) - dt.timedelta(210)).isoformat()) & c.k.isin(h.index)].groupby("cik").k.apply(list)

    def number_of(ticker, cik):
        k = number.get(ticker)
        if k in h.index and k in alive:
            return k
        ks = recent.get(cik, [])
        return max(ks, key=lambda q: h.pickers[q]) if ks else None

    # ------------------------------------------------ sizes of what funds own
    def close(t):
        d = [x for x in raw.get(t, {}) if x <= day]
        return raw[t][max(d)][0] if d else np.nan

    splits = [(r["symbol"], r["date"], float(r["value"])) for r in market._read(P("market", "events.csv")) if r["kind"] == "split" and float(r["value"] or 0) > 0]

    def later(t, k, since):
        """How many of today's shares one share of the report's day is: the price as it was (SEC) over the same day's price in today's shares. A crash moves both, a split only one."""
        q = [p / raw[t][d][0] for d, p in sec_prices.get(k, ()) if d >= since and d in raw.get(t, {})][:3]          # right after the report: a split can come a month later
        if not q:
            return float(np.prod([v for s, d, v in splits if s == t and d > since]))
        m = float(np.median(q))
        best = min(RATIO, key=lambda z: abs(np.log(m / z)))
        return best if abs(np.log(m / best)) < (.06 if m < 1 else .003) else -1. if m > 1.08 else 1.          # a split fits to the cent (SanDisk 8.00, Amphenol 2.00). A part of the company given away as a new stock also makes old prices look too high, but by an odd number (Corteva 6.67, Oct 1, 2026): the count stays, and the report still has the other half's research in it (-1)

    old_enough = set(one.index[pd.to_numeric(c.set_index("k").prices).reindex(one.k).values >= 200])          # about a year on the market
    rows = {}
    for t, k in own.items():
        if k in now.index and now.shares_out[k] > 0 and (k in old_enough or sum(d <= day for d in raw.get(t, ())) >= 245):
            r = now.loc[k]
            times = later(t, number_of(t, k), r.day)
            rows[t] = dict(ticker=t, cik=k, shares=int(r.shares_out * abs(times) / ADR.get(t, 1)), research=int(r.research_and_development) if r.research_and_development > 0 and times > 0 else "", public=r.day, counted=newest)
    size = pd.DataFrame(rows.values()).sort_values("ticker")
    size["value"] = [s * close(t) for t, s in zip(size.ticker, size.shares)]
    # ------------------------------------------------ the 1,000 biggest, also those nobody we track owns
    have = set(size.cik)
    rest = one[~one.index.isin(have) & one.index.isin(now.index) & (one.price > LOWEST) & (one.n >= 10) & one.index.isin(old_enough)].copy()
    rest["shares"] = now.shares_out.reindex(rest.index) / rest.symbol.map(ADR).fillna(1)
    rest["value"] = rest.shares * rest.price
    rest = rest[(rest.value > 0) & (rest.value < 7e12) & ~(rest.value > 500 * now.total_assets.reindex(rest.index))]          # worth 500 times all it owns = a misread share count
    biggest = pd.concat([size.drop_duplicates("cik").set_index("cik").value, rest.value]).dropna().sort_values(ascending=False)
    top = biggest.index[:BIGGEST]
    near = set(biggest.index[:BIGGEST + 100])
    mine = {t for f in ("k7.csv", "k7_continued.csv", "k8.csv", "k8_continued.csv") for r in market._read(P("paper", f)) for t in r.get("stocks", "").split()}          # what an account ever bought stays in, to follow its price
    near |= {k for k, t in zip(rest.index, rest.symbol) if SPELL.get(t, t) in mine}
    rest = rest[rest.index.isin(near)]
    giants = set(biggest.index[:300])          # the news source can't read some names (AT&T, 3M, Phillips 66): a giant with less than a story a month is "unknown", which counts as average, and not "never in the news" (Dec 30, 2026)
    told = lambda k: [""] * 4 if k in PAPERS or k in giants and (stories(k)[3] or 0) < 12 else stories(k)
    fame = lambda t, k: dict(zip(("news_week", "news_month", "news_3_months", "news_year"), told(k)), managers_place=round(float(h.weight[number_of(t, k)]), 5) if number_of(t, k) else "")
    more = pd.DataFrame([dict(ticker=SPELL.get(r.symbol, r.symbol), cik=k, name=str(r.company).title(), shares=int(r.shares), research=int(now.research_and_development[k]) if now.research_and_development[k] > 0 else "", public=now.day[k], counted=now.day[k], price_day=px.day[r.k], price=round(r.price, 2), **fame(SPELL.get(r.symbol, r.symbol), k)) for k, r in rest.iterrows()])
    more = more[~more.ticker.isin(set(size.ticker))].sort_values("ticker").drop_duplicates("ticker")
    out = {"company_size.csv": size.drop(columns="value"), "k7_more.csv": more}
    f = pd.DataFrame([dict(ticker=t, cik=k, **fame(t, k)) for t, k in zip(size.ticker, size.cik)])
    out["company_fame.csv"] = f.assign(news_to=news_to, managers_to=quarter)
    # the same for the stocks of our list that K7 doesn't pick from (foreign, new): only for the list of who's missing (collector/coverage.py)
    out["other_fame.csv"] = pd.DataFrame([dict(ticker=t, cik=k, **fame(t, k)) for t, k in sorted(own.items()) if t not in rows], columns=["ticker", "cik", "news_week", "news_month", "news_3_months", "news_year", "managers_place"])
    # ------------------------------------------------ the clues
    x, value = now.reindex(top), biggest[top]
    said, talk_to = talk(day, c)
    ticker = {**dict(zip(more.cik, more.ticker)), **dict(zip(size.cik[::-1], size.ticker[::-1]))}
    stock = {k: number_of(ticker.get(k), k) for k in top}
    per = lambda a, b: (a / b).replace([np.inf, -np.inf], np.nan)
    z = pd.DataFrame({"speeding": per(x.q_revenue, x.q_revenue_ago) - per(x.q_revenue_before, x.q_revenue_before_ago), "profit": per(x.q_operating_income - x.q_operating_income_ago, x.total_assets), "talk": pd.Series(said).reindex(top),
                      "funds_in": [h.weight[stock[k]] if stock[k] else np.nan for k in top], "funds_buying": [h.net[stock[k]] if stock[k] else np.nan for k in top], "good_money": per(x.operating_income, x.total_assets)}, index=top)
    places = z.rank(pct=True).round(4)
    sic = c.dropna(subset=["sic"]).sort_values("last").drop_duplicates("cik", keep="last").set_index("cik").sic.astype(float).astype(int)
    both = pd.concat([size[["ticker", "cik"]], more[["ticker", "cik"]]], ignore_index=True)
    clues = both.copy()
    clues["tech"] = [int(sector(int(sic.get(k, 0))) == "XLK") if k in sic.index else 0 for k in clues.cik]
    for k in places:
        clues[k] = clues.cik.map(places[k])
    a1, a0 = x.total_assets, x.total_assets_ago
    clues["took_over"] = clues.cik.map(((a1 > 1.6 * a0) & (a0 > 0)).astype(int).where(a1.notna() & a0.notna())).astype("Int64")
    out["k7_clues.csv"] = clues.assign(as_of=day)
    # ------------------------------------------------ where money waits
    area = pd.Series([sector(int(sic.get(k, 0))) for k in top], top)
    year, two, safe = ago(365), ago(730), []
    for name, etfs, how in (("finance", ("XLF", "VNQ"), lambda i: finance(sic.reindex(i).fillna(0).astype(int), now.loc[i], year, two, value[i])), ("industry", ("XLI", "XLU"), lambda i: industry(now.loc[i], year, two, value[i]))):
        i = area.index[area.isin(etfs)]
        s = how(i).dropna().sort_values(ascending=False)[:40]
        safe += [dict(rule=name, place=p + 1, ticker=ticker.get(k, ""), name_then=ticker.get(k, k), score=round(v, 4), as_of=day) for p, (k, v) in enumerate(s.items())]
    out["k7_safe.csv"] = pd.DataFrame(safe)
    # ------------------------------------------------ tech companies that grew into the biggest: their reports get read from now on (collector/reports.py)
    tech = [k for k in top if area[k] == "XLK"][:TECH_READ]
    known_ = {q.zfill(10) for r in market._read(LABELS("tech.csv")) for q in r["ciks"].split()} | {"0001326801", "0001730168", "0001441634"}
    title = {**dict(zip(c.cik, c.company)), **one.company.to_dict()}
    joined = [dict(ticker=ticker[k], name=str(title.get(k, "")).title(), ciks=k.lstrip("0"), years=day[:4], best_place=i + 1, still_here=True) for i, k in enumerate(tech) if k not in known_ and k in ticker]
    # ------------------------------------------------ the official sales of every tech quarter, to check what was read in the press releases (collector/pickcheck.py)
    from collector import reports
    who = reports.companies()
    q = n[n.cik.isin(who) & (n.day >= (dt.date.fromisoformat(day) - dt.timedelta(420)).isoformat()) & (n.day <= day) & n.q_revenue.notna()]
    out["sec_quarters.csv"] = pd.DataFrame([dict(name=who[r.cik], quarter_end=(dt.date(2000, 1, 1) + dt.timedelta(int(r.end))).isoformat(), public=r.day, sales=round(r.q_revenue / 1e9, 5), sales_ago=round(r.q_revenue_ago / 1e9, 5) if r.q_revenue_ago == r.q_revenue_ago else "", report=getattr(r, "report", "")) for r in q.itertuples()]).sort_values(["name", "public"])
    # ------------------------------------------------ numbers that moved a lot in a week, or are out of line: held back until something else says the same (collector/pickcheck.py)
    out["odd_numbers.csv"] = odd(size, now, splits, day)
    return out, joined, {"day": day, "company_reports_to": n.day.max(), "managers_to": quarter, "news_to": news_to, "talk_to": talk_to, "prices_to": px.day.max()}


def odd(size, now, splits, day):
    """Rows (ticker, what, now, before, why) for numbers that can't be trusted yet. A share count far from last week's needs a second number of the same report that says the same: the count on its front page, the average, or profit / profit per share."""
    was = {r["ticker"]: r for r in market._read(LABELS("company_size.csv"))}
    open_ = {r["ticker"]: r for r in market._read(LABELS("odd_numbers.csv")) if r["what"] == "size"}          # not cleared up yet: measured against the last count that was trusted, not against last week's
    split = {s for s, d, _ in splits if d >= (dt.date.fromisoformat(day) - dt.timedelta(120)).isoformat()}
    f, rows = lambda v: float(v) if v not in ("", None) else np.nan, []
    for r in size.itertuples():
        k = now.loc[r.cik] if r.cik in now.index else None
        if k is None:
            continue
        o = open_.get(r.ticker)
        old, new = f(o["before"]) if o else f((was.get(r.ticker) or {}).get("shares", "")), float(r.shares)
        if old > 0 and abs(np.log(new / old)) > .18 and r.ticker not in split:
            seen = [f(k.get(c)) for c in ("raw_cover", "raw_own", "raw_eps", "front")]
            v = float(k.shares_out)
            same = [x for x in seen if x > 0 and abs(np.log(x / v)) < .12]
            if len(same) < 2:
                rows.append(dict(ticker=r.ticker, what="size", now=int(new), before=int(old), why=f"the share count moved {100 * (new / old - 1):+.0f}% and only one number of the report says so", since=o["since"] if o else day))
        a, b = f(k.get("research_and_development")), f(k.get("research_and_development_ago"))
        gain = next((x for x in (f(k.get("operating_income")), f(k.get("net_income"))) if x == x), np.nan)
        costs = max(f(k.get("revenue")), 0) - gain if f(k.get("revenue")) == f(k.get("revenue")) else -gain          # all it spent: research is a part of it
        if a > 5e7 and not .5 < a / b < 2 and (a > 1.15 * costs or costs != costs):          # about the same a year ago = fine (Roivant and SoFi have gains that hide what they spend)
            rows.append(dict(ticker=r.ticker, what="research", now=int(a), before="" if b != b else int(b), why="research spending is more than everything the company spent" if costs == costs else "research spending is far from the year before and nothing confirms it", since=day))
    return pd.DataFrame(rows, columns=["ticker", "what", "now", "before", "why", "since"])


def _tool(name):
    """A script of research/gather, without running it."""
    import importlib.util
    at = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(common.DATA), "research", "gather", name + ".py"))
    m = sys.modules[name] = importlib.util.module_from_spec(at)          # known by its name, so that two processes can share the work
    at.loader.exec_module(m)
    return m


def gather_news():
    """The stories of the days we don't have yet, up to yesterday, counted by company; a year and a bit is kept."""
    from multiprocessing import Pool
    d = pd.read_csv(L("news_named.csv.xz"), dtype={"day": str, "cik": str})
    if os.path.exists(NEWS_YEAR):
        new = pd.read_csv(NEWS_YEAR, dtype={"day": str, "cik": str})
        d = pd.concat([d[~d.day.isin(set(new.day))], new])
    last = dt.datetime.strptime(d.day.max(), "%Y%m%d").date()
    first, end = last - dt.timedelta(1), dt.date.today() - dt.timedelta(1)          # the last two days again, in case one was cut short
    if first > end:
        return
    subprocess.run([sys.executable, "-m", "collector.news_history", str(first), str(end), "news_new"], check=True, env={**os.environ, "NEWS_WIDE": "1"})
    tool = _tool("news_names")
    rows = []
    with Pool(2) as p:
        for c, tot in p.imap_unordered(tool.one, sorted(glob.glob(os.path.join("news_new", "20??-??-??.tsv.xz")))):
            rows += [(a, k, v) for (a, k), v in c.items()] + [(a, "all", v) for a, v in tot.items()]
    new = pd.DataFrame(rows, columns=["day", "cik", "stories"])
    d = pd.concat([d[~d.day.isin(set(new.day))], new])
    d = d[d.day >= f"{end - dt.timedelta(380):%Y%m%d}"].sort_values(["day", "cik"])
    os.makedirs(os.path.dirname(NEWS_YEAR), exist_ok=True)
    d.to_csv(NEWS_YEAR, index=False, lineterminator="\n")
    pd.DataFrame(sorted({(k, q) for q, v in tool.table().items() for k in v}), columns=["cik", "name"]).to_csv(L("news_names.csv"), index=False, lineterminator="\n")
    print("news", first, "to", end, len(new), "counts,", new.day.nunique(), "days")


def gather_talk():
    """The newest months of Hacker News, counted by name; 15 months are kept."""
    h = pd.read_csv(L("hn_talk.csv.xz"), keep_default_na=False)
    tot = pd.read_csv(L("hn_talk_months.csv"))
    d = pd.concat([h, tot.assign(name="*all*", form="")])
    if os.path.exists(TALK_YEAR):
        new = pd.read_csv(TALK_YEAR, keep_default_na=False)
        d = pd.concat([d[~d.month.isin(set(new.month))], new])
    since = (dt.date.today().replace(day=1) - dt.timedelta(75)).isoformat()[:7]          # the last two or three months again: a month is only whole when it is over
    since = min(since, d.month.max())
    subprocess.run([sys.executable, "-u", os.path.join(os.path.dirname(common.DATA), "research", "gather", "hn_talk.py")], check=True, env={**os.environ, "SINCE": since}, cwd=os.path.dirname(common.DATA))
    new = pd.read_csv(os.path.join(os.path.dirname(common.DATA), "talk_new.csv"), keep_default_na=False)
    d = pd.concat([d[~d.month.isin(set(new.month))], new])
    d = d[d.month >= (dt.date.today() - dt.timedelta(470)).isoformat()[:7]].sort_values(["month", "name", "form"])
    d.to_csv(TALK_YEAR, index=False, lineterminator="\n")
    print("talk from", since, "to", d.month.max())


# speeding (how much faster sales grow than a quarter ago) turns round with nearly every new quarter, and so does profit in part: from one quarter's reports to the next it was 0.01 and 0.57 (Dec 30, 2026)
# file: (key, least share of the old rows, {column: least likeness of the order, 0 to 1}, least share of the same names)
CHECKS = {"company_size.csv": (["ticker"], .93, {"shares": .98, "research": .97}, .93),
          "company_fame.csv": (["ticker"], .93, {"news_year": .9, "managers_place": .85}, .93),
          "k7_more.csv": (["ticker"], .5, {}, .5),
          "k7_clues.csv": (["ticker"], .93, {"talk": .9, "funds_in": .85, "good_money": .8, "speeding": -.7, "profit": -.2, "funds_buying": .0}, .93),
          "k7_safe.csv": (["rule", "name_then"], .9, {}, .3)}


def compare(name, new):
    """(how alike the new file is to the one that is there, [reasons to refuse it])"""
    key, rows, like, same = CHECKS[name]
    old, bad = pd.read_csv(LABELS(name)), []
    if name == "k7_safe.csv":                                  # its names were the SEC's before
        old, new = old.assign(name_then=old.ticker), new.assign(name_then=new.ticker)
    m = old.merge(new, on=key, suffixes=("", "_new"))
    said = {"rows": f"{len(old)} to {len(new)}", "same names": round(len(m) / max(len(old), 1), 3)}
    if len(new) < rows * len(old):
        bad.append(f"{name}: only {len(new)} rows, {len(old)} before")
    if len(m) < same * len(old):
        bad.append(f"{name}: only {len(m)} of {len(old)} names are still in it")
    for k, least in like.items():
        a, b = pd.to_numeric(m[k], errors="coerce"), pd.to_numeric(m[k + "_new"], errors="coerce")
        ok = a.notna() & b.notna()
        r = a[ok].rank().corr(b[ok].rank()) if ok.sum() > 30 else 0
        if k == "news_year" and old.news_to.max() <= "2026-12-29":          # once: from here on headlines count too (Kaleb's yes, Dec 30, 2026). Looked at by hand: 0.865 alike, nobody has fewer stories, the jumps are Berkshire, Tesla, Amazon, JPMorgan. Used a second time that night for the third version (all companies). Turns itself off as soon as a newer file is in
            least = .8
        said[k] = f"{r:.3f} on {ok.sum()} (known before {a.notna().sum()}, now {b.notna().sum()})"
        if not r >= least or b.notna().sum() < .8 * a.notna().sum():
            bad.append(f"{name}: {k} is too different from before ({said[k]})")
    return said, bad


def main():
    if sys.argv[1:2] == ["gather"]:
        for step in (gather_news, gather_talk):
            try:
                step()
            except Exception as e:                             # yesterday's news missing is no reason to stop: the last counts stay, and problems() watches their age
                print(f"::warning::{step.__name__}: {type(e).__name__} {e}")
        return
    check = sys.argv[1:2] == ["check"]
    out, joined, made = make(sys.argv[2] if len(sys.argv) > 2 else None)
    refused = []
    for name, table in out.items():
        if name not in CHECKS:                                 # made new every time
            print(name, len(table), "rows")
            if not check:
                table.to_csv(LABELS(name), index=False, lineterminator="\n")
            continue
        said, bad = compare(name, table)
        print(name, said, "REFUSED" if bad else "", flush=True)
        refused += bad
        if not check and not bad:
            table.to_csv(LABELS(name), index=False, lineterminator="\n")
    print(made)
    print("tech companies to read from now on:", [r["ticker"] for r in joined])
    if check:
        for name, table in out.items():
            table.to_csv(os.path.join("/tmp", "slow_" + name), index=False)
        return
    have = set(pd.read_csv(LABELS("company_size.csv")).ticker) | set(pd.read_csv(LABELS("k7_more.csv")).ticker)
    print("owned by an account, but size not known:", sorted({t for f in ("k7.csv", "k7_continued.csv", "k8.csv", "k8_continued.csv") for r in market._read(P("paper", f)) for t in r["stocks"].split()} - have))
    if joined and not refused:
        t = pd.read_csv(LABELS("tech.csv"), dtype=str)
        pd.concat([t, pd.DataFrame(joined).astype(str)]).to_csv(LABELS("tech.csv"), index=False, lineterminator="\n")
    from collector import coverage
    try:                                                       # who is missing what
        raw = votes._raw(EVERY(), None)
        refused += coverage.save({t: v[max(v)][0] for t, v in raw.items() if v})
    except Exception as e:
        refused.append(f"the list of who's missing couldn't be made: {type(e).__name__} {e}")
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump({"ran": common.COLLECTED_AT, **made, "refused": refused}, f, indent=1)
    if refused:
        print("::error::Slow data: " + "; ".join(refused))


if __name__ == "__main__":
    main()
