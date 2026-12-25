"""Signals for the website's Signals page, built from the saved holdings.

Plain rules and arithmetic, no AI. Run as part of `python -m collector.site_data`.
Each part answers one question:

 1. flows            Which share changes are a manager's choice, and which come
                     from money moving in or out of the fund? (used by site_data)
 2. diffusion        Who got to a stock first: Scouts and Pickers, or index funds?
 3. conviction       Where a fund bets far more than the index funds do.
 4. herding          Were more companies buying (or selling) a stock than chance
                     would give? (the Lakonishok, Shleifer and Vishny measure)
 5. private marks    What each company says one private share is worth.
 6. theme flows      Where new money is going, by theme.
 7. launches         New theme ETFs listing (see collector/launches.py).
 8. new positions    How each company's brand-new buys have done since.
 9. neighbors        Stocks the same companies hold together.
10. crowding         How much of a company these funds own (SEC share counts).
11. active share     How different a fund is from the index funds.
12. fund styles      Concentration, turnover, countries, and exits.
"""

import csv
import math
import re
import os
import statistics
from collections import defaultdict

from collector import common, market

LEAD = ("Scout", "Picker")              # the buckets expected to move first
NOT_INDEX = ("Scout", "Picker", "Hybrid")
MATCH = 0.01                            # a flow "explains" a fund's move if within 1 point
MIN_EVENTS = 3                          # days with real money moving needed to trust a company's timing
HORIZONS = (20, 60, 120)                # collection days after a new buy
SCORE_MIN = 10                          # new buys needed before a hit rate is shown
EXIT_DAYS = 10
OUTFLOW = -0.05                         # a fund lost 5%+ of its shares in 5 days

EXCH_COUNTRY = {
    "JP": "Japan", "JT": "Japan", "KS": "South Korea", "KQ": "South Korea", "TT": "Taiwan", "TW": "Taiwan",
    "HK": "Hong Kong", "CH": "China", "C1": "China", "C2": "China", "CG": "China", "CS": "China",
    "LN": "UK", "FP": "France", "GR": "Germany", "GY": "Germany", "NA": "Netherlands", "SM": "Spain",
    "IM": "Italy", "SW": "Switzerland", "SE": "Switzerland", "SS": "Sweden", "AU": "Australia", "AT": "Australia",
    "CN": "Canada", "CT": "Canada", "IN": "India", "IB": "India", "IS": "India", "IT": "Israel",
    "FH": "Finland", "DC": "Denmark", "NO": "Norway", "BB": "Belgium", "ID": "Ireland", "SP": "Singapore",
    "MK": "Malaysia", "TB": "Thailand", "IJ": "Indonesia", "BZ": "Brazil", "PL": "Portugal", "AV": "Austria",
    "NZ": "New Zealand", "MM": "Mexico", "SJ": "South Africa", "PM": "Philippines",
}
CURRENCY_COUNTRY = {"USD": "US", "JPY": "Japan", "KRW": "South Korea", "TWD": "Taiwan", "HKD": "Hong Kong",
                    "CNY": "China", "CNH": "China", "GBP": "UK", "CAD": "Canada", "AUD": "Australia",
                    "CHF": "Switzerland", "SEK": "Sweden", "INR": "India", "ILS": "Israel", "DKK": "Denmark",
                    "NOK": "Norway", "SGD": "Singapore", "BRL": "Brazil"}
US_EXCH = {"US", "UN", "UW", "UQ", "UA", "UR", "UP", "UF", "UV", "UD", "UX"}


# ---------------------------------------------------------------- helpers
def rnd(v, n=2):
    return None if v is None else round(v, n)


def at_or_before(series, d):
    """Value on date d, or the latest one before it. series: sorted [(date, value)]."""
    best = None
    for dd, v in series:
        if dd > d:
            break
        best = v
    return best


def days_between(a, b):
    from datetime import date
    y1, m1, d1 = map(int, a.split("-"))
    y2, m2, d2 = map(int, b.split("-"))
    return (date(y2, m2, d2) - date(y1, m1, d1)).days


# ---------------------------------------------------------------- 1. flows
def fund_flow_series(stats, dates):
    """{date: share change since the fund's previous file} from shares outstanding."""
    out = {}
    for a, b in zip(dates, dates[1:]):
        x, y = (stats.get(a) or {}).get("shares_outstanding"), (stats.get(b) or {}).get("shares_outstanding")
        if x and y:
            out[b] = y / x - 1
    return out


def learn_offsets(funds, fund_dates, stats, medians):
    """Each company posts holdings and shares outstanding on its own timing: the
    share change that matches today's holdings can be today's or one or two
    files back. For each company, try each lag and keep the one that explains
    the days money really moved. Too few such days: no lag (None), and the
    fund's median share move is used instead, as before."""
    tally = defaultdict(lambda: defaultdict(lambda: [0, 0]))      # company -> lag -> [matches, events]
    for fund, dates in fund_dates.items():
        flows = fund_flow_series(stats.get(fund, {}), dates)
        comp = funds[fund]["company"]
        for i, d in enumerate(dates):
            med = medians.get((fund, d))
            if med is None:
                continue
            for lag in (0, 1, 2):
                j = i - lag
                if j < 1:
                    continue
                f = flows.get(dates[j])
                if f is None:
                    continue
                if abs(med) < 0.005 and abs(f) < 0.005:
                    continue                    # nothing moved: no evidence either way
                t = tally[comp][lag]
                t[1] += 1
                t[0] += abs(med - f) < MATCH
    out = {}
    for comp, lags in tally.items():
        best = max(lags.items(), key=lambda kv: (kv[1][0] / kv[1][1] if kv[1][1] else 0, -kv[0]))
        lag, (hit, n) = best
        out[comp] = lag if n >= MIN_EVENTS and hit / n >= 0.7 else None
    return out


def flow_for(fund, d, dates, stats, lag):
    if lag is None:
        return None
    i = dates.index(d) - lag
    if i < 1:
        return None
    return fund_flow_series(stats, dates[i - 1:i + 1]).get(dates[i])


# ---------------------------------------------------------------- shared state
class Data:
    """Everything the signals need, gathered once by site_data.build()."""

    def __init__(self, funds, fund_dates, days, stats, all_dates, histories, benchmarks, private_lines, figi, names, splits=None):
        self.splits = splits or {}            # stock_id -> [(day, times)]
        self.funds = funds                    # fund -> info (company, bucket, theme, name)
        self.fund_dates = fund_dates          # fund -> [dates]
        self.days = days                      # fund -> {date: {stock_id: slim dict}}
        self.stats = stats                    # fund -> {date: stats}
        self.all_dates = all_dates
        self.histories = histories            # fund -> [change records]
        self.spy = benchmarks.get("SPY", [])
        self.private_lines = private_lines    # [(fund, date, stock_id, line name, shares, value)]
        self.figi = figi                      # stock_id -> (ticker, exch)
        self.names = names                    # stock_id -> (name, ticker)
        self.company_bucket = {v["company"]: v["bucket"] for v in funds.values()}
        self._prices = None

    def latest(self, fund):
        ds = self.fund_dates.get(fund) or []
        return self.days[fund][ds[-1]] if ds else {}

    def state_on(self, fund, d):
        """The fund's holdings in its latest file on or before d."""
        best = None
        for dd in self.fund_dates.get(fund, []):
            if dd > d:
                break
            best = dd
        return self.days[fund][best] if best else None

    def prices(self):
        """stock_id -> sorted [(date, median price)] from the funds' own files."""
        if self._prices is None:
            p = defaultdict(lambda: defaultdict(list))
            for fund, by_day in self.days.items():
                for d, held in by_day.items():
                    for k, s in held.items():
                        if s["price"] and s["main"]:
                            p[k][d].append(s["price"] / market.before_splits(self.splits, k, d))
            self._prices = {k: sorted((d, statistics.median(v)) for d, v in ds.items()) for k, ds in p.items()}
        return self._prices

    def label(self, k):
        n, t = self.names.get(k, (k, ""))
        return {"id": k, "name": n, "ticker": t}


# ---------------------------------------------------------------- 2. diffusion
def first_seen(data):
    """(stock, company) -> (first date held, held when tracking began)."""
    out = {}
    for fund, dates in data.fund_dates.items():
        comp = data.funds[fund]["company"]
        prev = set()
        for i, d in enumerate(dates):
            held = set(data.days[fund][d])
            for k in held - prev:
                key = (k, comp)
                cur = out.get(key)
                if cur is None or d < cur[0]:
                    out[key] = (d, i == 0)
            prev = held
    return out


def diffusion(data, seen, holders_now):
    prices = data.prices()
    rows = []
    for k, comps in holders_now.items():
        by = defaultdict(set)
        for c in comps:
            by[data.company_bucket[c]].add(c)
        lead = by["Scout"] | by["Picker"]
        firsts = {}
        for b in ("Scout", "Picker", "Hybrid", "Confirmer"):
            ent = [seen[(k, c)] for c in by[b] if (k, c) in seen]
            if ent:
                d = min(e[0] for e in ent)
                firsts[b] = {"date": d, "from_start": all(e[1] for e in ent if e[0] == d)}
        lead_first = min((firsts[b] for b in LEAD if b in firsts), key=lambda x: x["date"], default=None)
        conf_first = firsts.get("Confirmer")
        status = None
        if len(lead) >= 3 and not by["Confirmer"]:
            status = "not_confirmed"
        elif conf_first and not conf_first["from_start"] and lead_first and lead_first["date"] <= conf_first["date"]:
            status = "confirmed"
        if not status:
            continue
        lag = None
        if status == "confirmed":
            lag = days_between(lead_first["date"], conf_first["date"])
        start = lead_first["date"] if lead_first else None
        px = prices.get(k, [])
        ret = spy_ret = None
        if start and px:
            a, b = at_or_before(px, start) or (px[0][1] if px else None), px[-1][1]
            if a:
                ret = (b / a - 1) * 100
            s0, s1 = at_or_before(data.spy, start), data.spy[-1][1] if data.spy else None
            if s0 and s1:
                spy_ret = (s1 / s0 - 1) * 100
        rows.append(dict(data.label(k), status=status, lead=len(lead), scouts=len(by["Scout"]), pickers=len(by["Picker"]),
                         hybrids=len(by["Hybrid"]), confirmers=len(by["Confirmer"]), firsts=firsts, lag_days=lag,
                         return_pct=rnd(ret, 1), spy_pct=rnd(spy_ret, 1)))
    rows.sort(key=lambda r: (r["status"] != "not_confirmed", -r["lead"]))
    return rows


# ---------------------------------------------------------------- 3 and 11. conviction, active share
def index_weights(data):
    """Average weight of each stock across all index-fund (Confirmer) portfolios, 0 where not held."""
    conf = [f for f, v in data.funds.items() if v["bucket"] == "Confirmer" and data.fund_dates.get(f)]
    tot = defaultdict(float)
    for f in conf:
        for k, s in data.latest(f).items():
            tot[k] += s["weight"] or 0
    return {k: v / len(conf) for k, v in tot.items()} if conf else {}


def conviction(data, bench):
    per_fund, top3 = {}, defaultdict(list)
    for fund in data.fund_dates:
        held = data.latest(fund)
        tilts = []
        for k, s in held.items():
            w = s["weight"] or 0
            if w >= 1:
                tilts.append((w - bench.get(k, 0), k, w))
        tilts.sort(reverse=True)
        per_fund[fund] = [dict(data.label(k), weight=rnd(w), index_weight=rnd(bench.get(k, 0)), tilt=rnd(t))
                          for t, k, w in tilts[:8]]
        info = data.funds[fund]
        if info["bucket"] in NOT_INDEX:
            for t, k, w in tilts[:3]:
                top3[k].append({"fund": fund, "company": info["company"], "bucket": info["bucket"], "weight": rnd(w), "tilt": rnd(t)})
    consensus = []
    for k, xs in top3.items():
        comps = sorted({x["company"] for x in xs})
        if len(comps) >= 2:
            consensus.append(dict(data.label(k), companies=comps, funds=xs, index_weight=rnd(bench.get(k, 0)),
                                  avg_weight=rnd(sum(x["weight"] for x in xs) / len(xs))))
    consensus.sort(key=lambda r: (-len(r["companies"]), -r["avg_weight"]))
    return per_fund, consensus


def active_share(data, bench):
    tb = sum(bench.values()) or 1
    b = {k: v / tb * 100 for k, v in bench.items()}
    out = {}
    for fund in data.fund_dates:
        held = data.latest(fund)
        tw = sum((s["weight"] or 0) for s in held.values())
        if tw <= 0:
            continue
        w = {k: (s["weight"] or 0) / tw * 100 for k, s in held.items()}
        out[fund] = round(0.5 * sum(abs(w.get(k, 0) - b.get(k, 0)) for k in set(w) | set(b)), 1)
    return out


# ---------------------------------------------------------------- 4. herding
def discretionary(rec):
    """Change records a manager chose: not a whole-fund resize, not a rebalance day,
    and not an index fund trading in an index review week."""
    if rec.get("review_window") and rec.get("bucket") in ("Confirmer", "Hybrid"):
        return False                    # index funds moving in an index review week
    return not rec.get("broad_change_pct") and not rec.get("rebalance")


def lsv(B, n, p):
    """Lakonishok-Shleifer-Vishny herding for one stock: how far the share of
    buyers is from the usual share, minus what chance alone would give."""
    af = sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) * abs(k / n - p) for k in range(n + 1))
    return abs(B / n - p) - af


def herding(data, window):
    dates = set(data.all_dates[-window:])
    net = defaultdict(lambda: defaultdict(int))          # stock -> company -> +buys -sells
    for fund, recs in data.histories.items():
        comp = data.funds[fund]["company"]
        for rec in recs:
            if rec["date"] not in dates or not discretionary(rec):
                continue
            for kind, sign in (("added", 1), ("raised", 1), ("sold", -1), ("cut", -1)):
                for it in rec[kind]:
                    net[it["id"]][comp] += sign
    B = {k: sum(1 for v in c.values() if v > 0) for k, c in net.items()}
    S = {k: sum(1 for v in c.values() if v < 0) for k, c in net.items()}
    tb, ts = sum(B.values()), sum(S.values())
    if tb + ts == 0:
        return {"window": window, "buy_share": None, "rows": []}
    p = tb / (tb + ts)
    rows = []
    for k in net:
        n = B[k] + S[k]
        if n < 3:
            continue
        h = lsv(B[k], n, p)
        if h <= 0:
            continue
        side = "buy" if B[k] / n > p else "sell"
        rows.append(dict(data.label(k), side=side, herding=round(h, 3), buyers=B[k], sellers=S[k],
                         buyer_companies=sorted(c for c, v in net[k].items() if v > 0),
                         seller_companies=sorted(c for c, v in net[k].items() if v < 0)))
    rows.sort(key=lambda r: -r["herding"])
    return {"window": window, "buy_share": round(p, 3), "rows": rows[:60]}


# ---------------------------------------------------------------- 5. private marks
def private_marks(data):
    """Price per share = value / shares, for each private line a company reports."""
    series = defaultdict(dict)       # (stock, company, line name) -> {date: price}
    fund_of = {}
    for fund, d, k, name, shares, value, restricted in data.private_lines:
        if not shares or not value or shares <= 0 or value <= 0:
            continue
        # Index funds don't hold private companies: their code-less lines are listed
        # stocks that could not be matched, so they only count when marked restricted.
        if data.funds[fund]["bucket"] == "Confirmer" and not restricted:
            continue
        comp = data.funds[fund]["company"]
        key = (k, comp, re.sub(r"[^A-Z0-9]+", " ", name.upper()).strip())
        if d not in series[key]:
            series[key][d] = value / shares
            fund_of.setdefault(key, fund)
    prices = data.prices()
    groups = defaultdict(list)
    feed = []
    for (k, comp, name), by_date in series.items():
        pts = sorted(by_date.items())
        last_change, change_pct = pts[0][0], None
        for (d0, a), (d1, b) in zip(pts, pts[1:]):
            if a and abs(b / a - 1) >= 0.005:
                last_change, change_pct = d1, (b / a - 1) * 100
                feed.append(dict(data.label(k), company=comp, line=name, date=d1, before=rnd(a, 4), after=rnd(b, 4),
                                 change_pct=rnd(change_pct, 1)))
        groups[k].append({"company": comp, "bucket": data.company_bucket[comp], "fund": fund_of[(k, comp, name)],
                          "line": name, "price": rnd(pts[-1][1], 4), "date": pts[-1][0],
                          "points": [[d, rnd(v, 4)] for d, v in pts], "last_change": last_change,
                          "change_pct": rnd(change_pct, 1)})
    out = []
    for k, lines in groups.items():
        pub = prices.get(k, [])
        pub_price = pub[-1][1] if pub else None
        for ln in lines:
            ln["vs_public_pct"] = rnd((ln["price"] / pub_price - 1) * 100, 1) if pub_price else None
        ps = [ln["price"] for ln in lines]
        out.append(dict(data.label(k), companies=sorted({ln["company"] for ln in lines}), lines=lines,
                        public_price=rnd(pub_price, 4), low=min(ps), high=max(ps)))
    out.sort(key=lambda g: (-len(g["companies"]), g["name"] or ""))
    feed.sort(key=lambda x: x["date"], reverse=True)
    return {"groups": out, "feed": feed[:100]}


# ---------------------------------------------------------------- 6. theme flows
def fund_flow_dollars(data):
    """fund -> {date: dollars in (+) or out (-)} = change in shares out x price per share."""
    out = {}
    for fund, dates in data.fund_dates.items():
        st = data.stats.get(fund, {})
        ds = sorted(st)
        flows = {}
        for a, b in zip(ds, ds[1:]):
            x, y = st[a].get("shares_outstanding"), st[b].get("shares_outstanding")
            nav = st[b].get("nav") or ((st[b].get("net_assets_usd") or 0) / y if y else None)
            if x and y and nav:
                flows[b] = (y - x) * nav
        out[fund] = flows
    return out


def theme_flows(data, flows):
    dates = data.all_dates
    groups = defaultdict(list)
    for fund, info in data.funds.items():
        groups[("theme", info.get("theme") or "Other")].append(fund)
        groups[("bucket", info["bucket"])].append(fund)
    picker_net = defaultdict(int)          # theme -> Picker buys minus sells in the last 20 days
    recent = set(dates[-20:])
    for fund, recs in data.histories.items():
        info = data.funds[fund]
        if info["bucket"] != "Picker":
            continue
        for rec in recs:
            if rec["date"] in recent and discretionary(rec):
                picker_net[info.get("theme") or "Other"] += len(rec["added"]) + len(rec["raised"]) - len(rec["sold"]) - len(rec["cut"])
    out = []
    for (kind, name), fs in groups.items():
        assets = sum((data.stats.get(f, {}).get(data.fund_dates[f][-1], {}) or {}).get("net_assets_usd") or 0
                     for f in fs if data.fund_dates.get(f))
        daily = [[d, round(sum(flows[f].get(d, 0) for f in fs))] for d in dates]
        f5 = sum(v for _, v in daily[-5:])
        f20 = sum(v for _, v in daily[-20:])
        z = None
        if len(daily) >= 30:
            # how unusual the last 5 days are against this group's own past 5-day totals
            rolls = [sum(v for _, v in daily[i - 5:i]) for i in range(5, len(daily) - 4)]
            if len(rolls) > 5 and statistics.pstdev(rolls) > 0:
                z = (f5 - statistics.mean(rolls)) / statistics.pstdev(rolls)
        out.append({"kind": kind, "name": name, "funds": len(fs), "assets": round(assets),
                    "flow_5d": round(f5), "flow_20d": round(f20),
                    "flow_5d_pct": rnd(f5 / assets * 100) if assets else None,
                    "flow_20d_pct": rnd(f20 / assets * 100) if assets else None,
                    "z": rnd(z), "heat": "hot" if z is not None and z >= 2 else "cold" if z is not None and z <= -2 else None,
                    "picker_net_20d": picker_net.get(name) if kind == "theme" else None,
                    "daily": daily[-120:]})
    out.sort(key=lambda r: (r["kind"], -(r["flow_20d"] or 0)))
    return out


def fund_flow_pct(data, flows, n=5):
    """Each fund's share change over its last n files (money in or out as a % of the fund)."""
    out = {}
    for fund in data.fund_dates:
        st = data.stats.get(fund, {})
        ds = sorted(d for d in st if st[d].get("shares_outstanding"))[-(n + 1):]
        if len(ds) >= 2:
            out[fund] = st[ds[-1]]["shares_outstanding"] / st[ds[0]]["shares_outstanding"] - 1
    return out


# ---------------------------------------------------------------- 7. launches
def launches():
    path = os.path.join(common.DATA, "status", "launches.csv")
    rows = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    by = defaultdict(lambda: {"new_90d": 0, "new_365d": 0, "closed_90d": 0, "closed_365d": 0})
    from datetime import date
    today = date.today().isoformat()
    for r in rows:
        age = days_between(r["date"], today)
        b = by[r["theme"]]
        k = "new" if r["event"] == "listed" else "closed"
        if age <= 90:
            b[k + "_90d"] += 1
        if age <= 365:
            b[k + "_365d"] += 1
    checked = None
    cpath = os.path.join(common.DATA, "status", "etf_directory.csv")
    if os.path.exists(cpath):
        with open(cpath, encoding="utf-8") as f:
            first = f.readline()
        checked = first.strip().split("checked ")[-1] if first.startswith("#") else None
    rows.sort(key=lambda r: r["date"], reverse=True)
    return {"checked": checked, "rows": rows[:200],
            "by_theme": sorted(({"theme": t, **v} for t, v in by.items()), key=lambda x: -x["new_365d"])}


# ---------------------------------------------------------------- 8. new positions
def new_positions(data, seen, handed=None):
    given = {(k, data.funds[f]["company"], d) for f, (got, _) in (handed or {}).items() for d, ks in got.items() for k in ks}
    prices = data.prices()
    idx = {d: i for i, d in enumerate(data.all_dates)}
    rows = []
    for (k, comp), (d, from_start) in seen.items():
        if from_start or (k, comp, d) in given:         # handed over by a merger: not a buy
            continue
        px = prices.get(k)
        if not px:
            continue
        p0 = at_or_before(px, d)
        s0 = at_or_before(data.spy, d)
        if not p0:
            continue
        r = dict(data.label(k), company=comp, bucket=data.company_bucket[comp], date=d, entry_price=rnd(p0, 4))
        i = idx.get(d)
        for h in HORIZONS + (None,):
            if h is None:
                dd = data.all_dates[-1]
            elif i is not None and i + h < len(data.all_dates):
                dd = data.all_dates[i + h]
            else:
                r[f"ret_{h}"] = r[f"excess_{h}"] = None
                continue
            p1, s1 = at_or_before(px, dd), at_or_before(data.spy, dd)
            ret = (p1 / p0 - 1) * 100 if p1 else None
            exc = ret - (s1 / s0 - 1) * 100 if ret is not None and s0 and s1 else None
            key = "now" if h is None else h
            r[f"ret_{key}"], r[f"excess_{key}"] = rnd(ret, 1), rnd(exc, 1)
        rows.append(r)
    rows.sort(key=lambda r: r["date"], reverse=True)
    score = []
    for comp in sorted({r["company"] for r in rows} | set(data.company_bucket)):
        mine = [r for r in rows if r["company"] == comp]
        s = {"company": comp, "bucket": data.company_bucket[comp], "new_buys": len(mine)}
        for h in HORIZONS:
            done = [r[f"excess_{h}"] for r in mine if r.get(f"excess_{h}") is not None]
            s[f"n_{h}"] = len(done)
            s[f"avg_excess_{h}"] = rnd(sum(done) / len(done), 1) if done else None
            s[f"hit_{h}"] = rnd(sum(1 for x in done if x > 0) / len(done) * 100, 0) if len(done) >= SCORE_MIN else None
        now = [r["excess_now"] for r in mine if r.get("excess_now") is not None]
        s["avg_excess_now"] = rnd(sum(now) / len(now), 1) if now else None
        score.append(s)
    score.sort(key=lambda s: -s["new_buys"])
    return {"rows": rows[:300], "score": score, "min": SCORE_MIN, "horizons": list(HORIZONS)}


# ---------------------------------------------------------------- 9. neighbors and outflow exposure
def neighbors(data, holders_now, top=8):
    comp_stocks = defaultdict(set)
    lead_holders = {}
    for k, comps in holders_now.items():
        lc = {c for c in comps if data.company_bucket[c] in NOT_INDEX}
        if len(lc) >= 2:
            lead_holders[k] = lc
            for c in lc:
                comp_stocks[c].add(k)
    out = {}
    for k, lc in lead_holders.items():
        cnt = defaultdict(int)
        for c in lc:
            for j in comp_stocks[c]:
                if j != k:
                    cnt[j] += 1
        # Ranked by overlap relative to how widely each stock is held (cosine), so the
        # names everyone owns (Nvidia, Microsoft) don't top every list.
        best = sorted(((n / math.sqrt(len(lc) * len(lead_holders[j])), n, j) for j, n in cnt.items() if n >= 2),
                      reverse=True)[:top]
        out[k] = [[j, n, round(sc, 3)] for sc, n, j in best]
    return out


# ---------------------------------------------------------------- 10. crowding
def sec_shares():
    path = os.path.join(common.DATA, "status", "sec_shares.csv")
    out = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                try:
                    out[r["ticker"].upper()] = (float(r["shares"]), r["as_of"])
                except ValueError:
                    pass
    return out


# ---------------------------------------------------------------- 12. styles, countries, exits
def country_of(data, k, s):
    if k.startswith(("PRIVATE:", "UNMATCHED:")):
        return "Private or unlisted"
    t, ex = data.figi.get(k, ("", ""))
    ex = (ex or "").split(" ")[0]
    if ex in US_EXCH:
        return "US"
    if ex in EXCH_COUNTRY:
        return EXCH_COUNTRY[ex]
    return CURRENCY_COUNTRY.get((s.get("currency") or "").upper(), "Other")


def styles(data, active):
    per_fund = {}
    recent = set(data.all_dates[-20:])
    for fund, dates in data.fund_dates.items():
        held = data.latest(fund)
        ws = sorted(((s["weight"] or 0) for s in held.values()), reverse=True)
        tot = sum(ws) or 1
        hhi = sum((w / tot) ** 2 for w in ws) * 10000
        recs = [r for r in data.histories.get(fund, []) if r["date"] in recent]
        names_changed = sum(len(r["added"]) + len(r["sold"]) for r in recs)
        avg_n = statistics.mean(len(data.days[fund][d]) for d in dates[-20:]) if dates else 0
        # how long positions sold during tracking were held (only ones bought during tracking count)
        held_days = []
        first_in = {}
        for i, d in enumerate(dates):
            cur = data.days[fund][d]
            for k in cur:
                if k not in first_in:
                    first_in[k] = None if i == 0 else d
            if i:
                for k in set(data.days[fund][dates[i - 1]]) - set(cur):
                    if first_in.get(k):
                        held_days.append(days_between(first_in[k], d))
                    first_in.pop(k, None)
        geo = defaultdict(float)
        for k, s in held.items():
            geo[country_of(data, k, s)] += s["weight"] or 0
        per_fund[fund] = {
            "holdings": len(held), "top10_pct": rnd(sum(ws[:10])), "hhi": round(hhi), "active_share": active.get(fund),
            "turnover_20d_pct": rnd(names_changed / avg_n * 100, 1) if avg_n and len(recs) else None,
            "median_days_held": statistics.median(held_days) if held_days else None,
            "countries": sorted(([c, rnd(w, 1)] for c, w in geo.items() if w >= 0.5), key=lambda x: -x[1])[:6],
            "days": len(dates),
        }
    # countries by bucket, value-weighted, on each date
    by_bucket = {}
    for b in ("Scout", "Picker", "Hybrid", "Confirmer"):
        fs = [f for f, v in data.funds.items() if v["bucket"] == b and data.fund_dates.get(f)]
        series = defaultdict(dict)
        for d in data.all_dates:
            tot = defaultdict(float)
            for f in fs:
                held = data.state_on(f, d)
                if not held:
                    continue
                for k, s in held.items():
                    if s["value"]:
                        tot[country_of(data, k, s)] += s["value"]
            t = sum(tot.values())
            if t:
                for c, v in tot.items():
                    series[c][d] = v / t * 100
        top = sorted(series, key=lambda c: -series[c].get(data.all_dates[-1], 0))[:8]
        by_bucket[b] = [{"country": c, "points": [[d, rnd(series[c].get(d, 0), 2)] for d in data.all_dates]} for c in top]
    return per_fund, by_bucket


def exits(data, window=EXIT_DAYS):
    """Stocks that 2+ companies dropped completely (from every fund they run) in the last `window` days."""
    dates = data.all_dates[-(window + 1):]
    if len(dates) < 2:
        return []
    comp_funds = defaultdict(list)
    for f, v in data.funds.items():
        comp_funds[v["company"]].append(f)

    def comp_held(comp, d):
        s = set()
        for f in comp_funds[comp]:
            h = data.state_on(f, d)
            if h:
                s |= set(h)
        return s

    gone = defaultdict(list)
    for comp in comp_funds:
        prev = comp_held(comp, dates[0])
        for d in dates[1:]:
            cur = comp_held(comp, d)
            for k in prev - cur:
                gone[k].append({"company": comp, "bucket": data.company_bucket[comp], "date": d})
            prev = cur
    rows = [dict(data.label(k), companies=xs, count=len({x["company"] for x in xs}))
            for k, xs in gone.items() if len({x["company"] for x in xs}) >= 2]
    rows.sort(key=lambda r: -r["count"])
    return rows
