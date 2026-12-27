"""Baskets: rules that point at a GROUP of stocks or funds every trading day (added Dec 24, 2026).

One pretend trade per rule per day: buy equal amounts of the whole basket at the next close, hold
5 trading days, compare with SPY and QQQ. Plain Python, no AI, no real money.

  snap_back      stocks owned by manager-run funds at 5+ companies: the 20% furthest behind their
                 category over 5 days
  quiet_laggard  2+ manager companies own it, in the lowest 20% of all stocks against its category
                 over 5 days, and no day in those 5 traded 1.5+ times its usual dollars
  small_fund     the 3 biggest bets of every manager-run fund under $250 million: weight minus the
                 average weight in the other manager-run funds with the same theme
  team_vote      the 25 best scores on five weak signs added up: lagging its category, companies
                 owning it, biggest bet on it, dollars traded, and no jump in trading
  look_alike     each stock's closest look-alike is the one that moved most like it over 15 days
                 (0.85+ correlation): the 10% furthest behind their look-alike over 5 days
  twin_funds     the 5 tracked funds furthest behind other funds with the same theme over 5 days
  quiet_buying   2+ manager companies own it. Among those stocks: the weakest 30% over 5 days that are
                 also in the top 40% for closing near the day's high, averaged over the same 5 days
                 (0 = closed at the day's low, 1 = at its high). Added late on Dec 24, 2026

"Against its category" means minus the middle return of the US-listed stocks in it (collector/dips.py).

data/paper/baskets.csv is only ever added to: one row per rule and day, written when the day's
prices (and trading volume, where used) are in for nearly every stock. `known_at` is that moment, so
the pretend buy is always a close that hadn't happened yet. `vix` and `vix_usual` (the 20-day
average) are kept because research says snap-backs pay more when the market is nervous.

A row with a count of 0 means the data was all in but fewer than 4 stocks fit the rule that day. No
row means the data never came in, which collector/papercheck.py watches for.

A trade is finished only when every stock in it has its price for the last day. One that was
halted that day or stopped trading (bought out, delisted) counts at its last price.

Days overlap: five baskets in a row share most of a week. `weeks` counts trades that don't overlap,
which is the honest number of tests.
"""
import csv
import datetime as dt
import glob
import os
import statistics
from collections import defaultdict

from collector import common, dips, market, paused, prices

LEDGER = os.path.join(common.DATA, "paper", "baskets.csv")
COLUMNS = ["rule", "date", "known_at", "kind", "vix", "vix_usual", "count", "symbols"]
START = "2026-12-24"
PAGE_ROWS = 160           # newest baskets shown on the page (every one stays in the ledger and the averages)
HOLD = 5
BACK = 15                 # days that say what "usual" trading is
JUMP = 1.5
SMALL_FUND = 250e6
RULES = [
    ("snap_back", "Snap-back", "Stocks owned by managers at 5+ companies that fell furthest behind their category over 5 days"),
    ("quiet_laggard", "Quiet laggard", "Owned by managers at 2+ companies, fell behind its category over 5 days, with no jump in trading"),
    ("small_fund", "Small-fund favorites", "The 3 biggest bets of every manager-run fund under $250 million"),
    ("team_vote", "Team vote", "The 25 stocks that score best on five weak signs added together"),
    ("look_alike", "Look-alikes", "Stocks that fell furthest behind the one stock that usually moves with them"),
    ("quiet_buying", "Quiet buying", "Owned by managers at 2+ companies, among the weakest over 5 days, but kept closing near the day's high"),
    ("twin_funds", "Twin funds", "The 5 funds that fell furthest behind other funds with the same theme over 5 days"),
]


FULL = 0.95               # quiet_buying waits until this share of its stocks has the day's high and low


def day_ranges(ids):
    """day -> stock -> where it closed between the day's low (0) and high (1). Rows that can't be
    right (no high or low, a close outside them) are left out, and so are days with no trading range."""
    out = defaultdict(dict)
    for p in sorted(glob.glob(os.path.join(common.DATA, "market", "stocks", "*.csv")))[-3:]:
        with open(p, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["currency"] != "USD" or r["id"] not in ids:
                    continue
                try:
                    hi, lo, c = float(r["high"]), float(r["low"]), float(r["close"])
                except ValueError:
                    continue
                slack = 0.001 * c
                if 0 < lo < hi and lo - slack <= c <= hi + slack:
                    out[r["date"]][r["id"]] = min(1.0, max(0.0, (c - lo) / (hi - lo)))
    return out


def quiet_buying(px, ranges, own, days, i):
    """The weak stocks that kept closing near the day's high, or None while prices are still coming in."""
    span = days[i - HOLD + 1:i + 1]
    pool = [k for k in own if len(own[k]) >= 2 and any(k in ranges.get(x, {}) for x in span)]
    if len(pool) < 100 or any(sum(k in ranges.get(x, {}) for k in pool) < FULL * len(pool) for x in span):
        return None
    ks = [k for k in pool if all(k in ranges[x] for x in span) and px[days[i]].get(k) and px[days[i - HOLD]].get(k)]
    gain = {k: px[days[i]][k] / px[days[i - HOLD]][k] - 1 for k in ks}
    gain = {k: v for k, v in gain.items() if abs(v) < 1}
    near = _rank({k: statistics.mean(ranges[x][k] for x in span) for k in gain})
    weak = _rank(gain)
    return sorted(k for k in gain if weak[k] <= 0.3 and near[k] >= 0.6)


def dollars_traded(ids):
    """day -> stock -> dollars traded, from the saved closes and volume."""
    out = defaultdict(dict)
    for p in sorted(glob.glob(os.path.join(common.DATA, "market", "stocks", "*.csv")))[-3:]:
        with open(p, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["currency"] == "USD" and r["id"] in ids and r["close"] and r["volume"]:
                    out[r["date"]][r["id"]] = float(r["close"]) * float(r["volume"])
    return out


def _rank(values):
    """key -> 0..1, highest value 1 (ties share the average)."""
    order, out, i = sorted(values, key=lambda k: values[k]), {}, 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = ((i + j) / 2 + 1) / len(order)
        i = j + 1
    return out


def owners(builds, d):
    """(stock -> manager companies owning it, fund -> stock -> weight) from each fund's newest file up to d."""
    own, weights = defaultdict(set), {}
    for f in builds.managers:
        ds = [x for x in builds.dates[f] if x <= d]
        if ds:
            weights[f] = builds.held(f, ds[-1])
            for k in weights[f]:
                own[k].add(builds.funds[f]["company"])
    return own, weights


def big_bets(builds, weights, universe):
    """fund -> stock -> weight minus the average weight in similar manager-run funds."""
    w = {f: {k: v for k, v in x.items() if k in universe} for f, x in weights.items()}
    w = {f: x for f, x in w.items() if sum(x.values()) > 20}
    theme = {f: builds.funds[f].get("theme") for f in w}
    out = {}
    for f, x in w.items():
        peers = [g for g in w if g != f and theme[g] == theme[f]]
        peers = peers if len(peers) >= 3 else [g for g in w if g != f]
        out[f] = {k: v - sum(w[g].get(k, 0) for g in peers) / max(1, len(peers)) for k, v in x.items()}
    return out


def jump(vol, days, i, k):
    """Busiest of the 5 days against the usual before them, or None when volume is missing."""
    usual = [vol[d][k] for d in days[max(0, i - HOLD - BACK):i - HOLD + 1] if k in vol.get(d, {})]
    week = [vol[d][k] for d in days[i - HOLD + 1:i + 1] if k in vol.get(d, {})]
    return max(week) / statistics.median(usual) if len(usual) >= 5 and len(week) >= 3 and statistics.median(usual) else None


def look_alikes(px, days, i, held):
    """stock -> its 5-day return minus its closest look-alike's."""
    import numpy as np
    span = days[max(0, i - BACK + 1):i + 1]
    ks = sorted(k for k in held if all(px[d].get(k) for d in span) and px[days[i - HOLD]].get(k))
    if len(span) < 10 or len(ks) < 50:
        return {}
    m = np.array([[px[d][k] for d in span] for k in ks])
    r = m[:, 1:] / m[:, :-1] - 1
    r = r - r.mean(axis=1, keepdims=True)
    size = np.sqrt((r ** 2).sum(axis=1))
    ok = size > 0
    ks, r = [k for k, o in zip(ks, ok) if o], r[ok] / size[ok][:, None]
    c = r @ r.T
    np.fill_diagonal(c, -1)
    best = c.argmax(axis=1)
    five = np.array([px[days[i]][k] / px[days[i - HOLD]][k] - 1 for k in ks])
    return {k: float(five[a] - five[b]) for a, (k, b) in enumerate(zip(ks, best)) if c[a, b] >= 0.85}


def stock_baskets(px, vol, traded, builds, sizes, d, days, ranges=None):
    """rule -> [stock IDs] for day d ([] if fewer than 4 fit). A rule is left out while its data isn't all in."""
    i = days.index(d)
    if i < HOLD:
        return {}
    week = {k: v for k, v in dips.against(px, builds.area_of, days[i - HOLD], d).items()}
    own, weights = owners(builds, d)
    if not week:
        return {}
    out = {"snap_back": [], "small_fund": [], "look_alike": []}
    pool = sorted((k for k in week if len(own.get(k, ())) >= 5), key=lambda k: week[k])
    if len(pool) >= 25:
        out["snap_back"] = pool[:round(len(pool) * 0.2)]
    bets = big_bets(builds, weights, week.keys())
    favorites = set()
    for f, x in bets.items():
        if 0 < sizes(f, d) < SMALL_FUND:
            favorites |= set(sorted(x, key=lambda k: -x[k])[:3])
    if favorites:
        out["small_fund"] = sorted(favorites)
    out["quiet_buying"] = quiet_buying(px, ranges or {}, {k: v for k, v in own.items() if k in week}, days, i)
    gap = look_alikes(px, days, i, [k for k in week if own.get(k)])
    if len(gap) >= 100:
        out["look_alike"] = sorted(gap, key=lambda k: gap[k])[:round(len(gap) * 0.1)]
    if len(vol.get(d, {})) >= dips.NEARLY_ALL * max((len(vol.get(x, {})) for x in days[max(0, i - 10):i + 1]), default=1) > 0:
        busy = {k: v for k in week for v in [jump(vol, days, i, k)] if v is not None}
        low = dips._cut(week.values(), 0.2)
        out["quiet_laggard"] = [k for k in sorted(busy) if week[k] <= low and busy[k] < JUMP and len(own.get(k, ())) >= 2]
        best = {k: max((x.get(k, 0) for x in bets.values()), default=0) for k in busy}
        parts = [(_rank(week), -1), (_rank({k: len(own.get(k, ())) for k in busy}), 1), (_rank(best), 1),
                 (_rank({k: traded.get(k, 0) for k in busy}), 1), (_rank(busy), -0.5)]
        score = {k: sum(w * p[k] for p, w in parts) for k in busy}
        out["team_vote"] = sorted(score, key=lambda k: (-score[k], k))[:25]
    return {r: ks if len(ks) >= 4 else [] for r, ks in out.items() if ks is not None}


def fund_basket(tr, funds, d, days):
    """The 5 funds furthest behind the middle fund of their theme over 5 days (themes with 4+ funds)."""
    i = days.index(d)
    if i < HOLD:
        return []
    r = {f: tr[f][d] / tr[f][days[i - HOLD]] - 1 for f in funds if d in tr.get(f, {}) and days[i - HOLD] in tr[f]}
    if len(r) < dips.NEARLY_ALL * len(funds):
        return []
    by = defaultdict(list)
    for f in r:
        by[funds[f].get("theme") or ""].append(f)
    x = {f: r[f] - statistics.median(r[g] for g in fs) for fs in by.values() if len(fs) >= 4 for f in fs}
    return sorted(x, key=lambda f: x[f])[:5]


def _score(row, tr, days):
    t = dict(row, symbols=row["symbols"].split("|"), buy=None, sell=None, ret=None, spy=None, qqq=None, status="waiting")
    buy = prices.first_close(row["known_at"], days)
    if not buy:
        return t
    t["buy"], t["status"] = buy, "holding"
    i = days.index(buy)
    if i + HOLD >= len(days):
        return t
    end = days[i + HOLD]
    owned = [s for s in t["symbols"] if buy in tr.get(s, {})]
    settled = i + HOLD + 10 < len(days)      # by then a price that is still missing isn't coming: use the last one
    last = {s: max(d for d in tr[s] if d <= end) if settled else end for s in owned}
    got = [tr[s][last[s]] / tr[s][buy] - 1 for s in owned if last[s] in tr[s]]
    if any(end not in tr.get(s, {}) or buy not in tr[s] for s in ("SPY", "QQQ")) or \
            (len(got) < len(t["symbols"]) and not settled) or len(got) < dips.NEARLY_ALL * len(t["symbols"]):
        t["status"] = "prices coming"
        return t
    r = statistics.mean(got) * 100
    t.update(status="done", sell=end, ret=round(r, 2),
             spy=round(r - (tr["SPY"][end] / tr["SPY"][buy] - 1) * 100, 2), qqq=round(r - (tr["QQQ"][end] / tr["QQQ"][buy] - 1) * 100, 2))
    return t


def _total(key, name, help_, trades):
    ts = [t for t in trades if t["rule"] == key]
    done = sorted((t for t in ts if t["status"] == "done"), key=lambda t: t["buy"])
    weeks, last = 0, ""
    for t in done:
        if t["buy"] >= last:
            weeks, last = weeks + 1, t["sell"]
    mean = lambda k, xs=None: round(statistics.mean(t[k] for t in (done if xs is None else xs)), 2) if (done if xs is None else xs) else None
    nervous = [t for t in done if t["vix"] and t["vix_usual"] and float(t["vix"]) > float(t["vix_usual"])]
    calm = [t for t in done if t["vix"] and t["vix_usual"] and float(t["vix"]) <= float(t["vix_usual"])]
    return {"key": key, "name": name, "help": help_, "days": len(ts), "done": len(done), "weeks": weeks, "ret": mean("ret"),
            "spy": mean("spy"), "qqq": mean("qqq"), "nervous": mean("spy", nervous), "calm": mean("spy", calm),
            "beat": round(100 * sum(t["spy"] > 0 and t["qqq"] > 0 for t in done) / len(done)) if done else None}


def build(px, traded, builds, funds, stats, symbol):
    """Adds today's baskets to the ledger and scores every one. Returns docs/data/baskets.json."""
    rows = []
    if os.path.exists(LEDGER):
        with open(LEDGER, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    have = {(r["rule"], r["date"]) for r in rows}
    etf = market.total_returns(set(funds) | {"SPY", "QQQ", "^VIX"})
    days = sorted(etf.get("SPY", {}))
    vix = {}
    for p in sorted(glob.glob(os.path.join(common.DATA, "market", "etf", "*.csv")))[-2:]:
        with open(p, newline="", encoding="utf-8") as f:
            vix.update({r["date"]: float(r["close"]) for r in csv.DictReader(f) if r["symbol"] == "^VIX" and r["close"]})

    def sizes(f, d):
        st = stats.get(f, {})
        ds = [x for x in st if x <= d and st[x].get("net_assets_usd")]
        return st[max(ds)]["net_assets_usd"] if ds else 0

    def add(rule, d, kind, symbols):
        if paused.off("baskets") or (rule, d) in have or d < START:
            return
        v = [vix[x] for x in sorted(vix) if x <= d][-20:]
        now = vix.get(d)
        added.append({"rule": rule, "date": d, "known_at": common.COLLECTED_AT, "kind": kind, "vix": now or "",
                      "vix_usual": round(statistics.mean(v), 2) if v and now else "", "count": len(symbols), "symbols": "|".join(symbols)})

    added = []
    stock_days = [d for d in sorted(px) if common.is_trading_day(dt.date.fromisoformat(d))]
    ready = dips.ready_day(px, stock_days)
    if ready and ready >= START:
        for rule, ks in stock_baskets(px, dollars_traded(set(px[ready])), traded, builds, sizes, ready, stock_days, day_ranges(set(px[ready]))).items():
            add(rule, ready, "stock", [symbol[k] for k in ks if symbol.get(k)])
    twins = fund_basket(etf, funds, days[-1], days) if days else []
    if twins:
        add("twin_funds", days[-1], "etf", twins)
    fresh = not os.path.exists(LEDGER)
    if added or fresh:
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            if fresh:
                w.writeheader()
            w.writerows(added)
        rows += added
    stocks = market.carry_stopped(market.total_returns({s for r in rows if r["kind"] == "stock" and r["symbols"] for s in r["symbols"].split("|")}, "stocks"), days)
    trades = [_score(r, {**stocks, **{k: etf[k] for k in ("SPY", "QQQ") if k in etf}} if r["kind"] == "stock" else etf, days) for r in rows if r["symbols"]]
    return {"hold": HOLD, "start": START, "rules": [_total(k, n, h, trades) for k, n, h in RULES],
            "trades": sorted(trades, key=lambda t: (t["date"], t["rule"]), reverse=True)[:PAGE_ROWS]}
