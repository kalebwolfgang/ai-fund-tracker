"""The 24-vote account: the pretend account being tested from Dec 27, 2026 on. Everything else is paused
(collector/paused.py).

HOW IT PICKS. Every US stock a tracked fund owns gets a score from the three kinds of data here:
  prices   how far it beat SPY over a year (skipping the last month), over 6 months, and how far it is
           above its own 200-day average. Each is a rank from worst to best; the three are averaged.
  news     how often big outlets named it inside their articles over 21 trading days (company_news.py),
           ranked the same way, counting half as much as prices.
  funds    only stocks in the top half by number of active managers that own them (managers.py).
Then it buys from the top. The 300 best are sorted into 15 groups of stocks that move together, and no
version owns more than 3 or 4 from one group, so it can't turn into one big bet.

24 VERSIONS. Nobody knows the best settings, so it runs 24 at once, $500 each: 10, 20 or 30 stocks; at most
3 or 4 from a group; checked every 21 or 42 trading days; and a stock is kept until it falls out of the top
30% or the top 15%. A stock most versions own is a bigger position. When a version's picks have been swinging a
lot against SPY, part of its money sits in SPY instead.

WHEN. All versions buy on the first day. After that their checks are spread out, a few a week. Decided from
one day's closes and news, filled at the first close after the tracker had the data, at 0.15% of whatever
is traded. If something it needs is missing, it waits, and after three trading days papercheck.py turns
the run red.

  data/paper/votes.csv    one row per version and check, never changed afterwards

TESTED Feb 2020 to Dec 2026: about 21.6% a year against 14.4% for SPY, with a worst drop of 35%. All 24
versions beat SPY. The rules were chosen with those years in view, so what counts is what happens from here.
Plain Python, no AI, no real money.
"""
import bisect
import csv
import datetime as dt
import glob
import lzma
import os
from collections import defaultdict

import numpy as np

from collector import common, company_news, managers, market, prices, trends
from collector.headlines import core_name
from collector.health import trading_days

LEDGER = os.path.join(common.DATA, "paper", "votes.csv")
COLUMNS = ["date", "known_at", "version", "in_picks", "stocks"]
STOCKS = os.path.join(common.DATA, "labels", "trend_stocks.csv")
HISTORY = (os.path.join(market.ROOT, "history", "us_stocks_2y.csv.xz"), os.path.join(market.ROOT, "history", "us_stocks_2y_more.csv.xz"))
MONEY, COST = 12000.0, 0.0015
START = "2026-12-24"                 # the first day it could decide
PRICE, DOLLARS = 5.0, 5e6            # a stock must cost more than this, and trade more than this on a usual day
BUY_AT = 0.85                        # only stocks ahead of 85% of the others are bought
TOP, GROUPS = 300, 15
SWING = 0.10                         # the most the picks may swing against SPY in a year before money moves to SPY
NEWS_DAYS, YEAR = 21, 252
ENOUGH, NEWS_GAP = 1200, 5           # it waits if fewer stocks can be scored, or more news days are missing
WAIT = 3                             # trading days it waits for a day's news before going on without
OLD = 9                              # months after which the manager counts are too old
VERSIONS = [{"key": f"{n}-{g}-{e}-{round(k * 100)}", "stocks": n, "group": g, "every": e, "keep": k}
            for e in (21, 42) for n in (10, 20, 30) for g in (3, 4) for k in (0.7, 0.85)]
for i, v in enumerate(VERSIONS):     # days after the start on which it checks again: spread evenly
    v["first"] = v["every"] // 2 + round(i % 12 * v["every"] / 12)
BY_KEY = {v["key"]: v for v in VERSIONS}


# ---------------------------------------------------------------- the score
def rank(x, ok):
    """Each row: where a stock stands among the ones that count, 0 to 1. Equal values share the middle place."""
    out = np.full(x.shape, np.nan)
    k = ok & ~np.isnan(x)
    v = x[k]
    if len(v):
        s = np.sort(v)
        out[k] = (np.searchsorted(s, v, "left") + np.searchsorted(s, v, "right") + 1) / 2 / len(v)
    return out


def back_sum(c, t, k):
    return c[t] - (c[t - k] if t >= k else 0)


def day_score(t, w):
    """Every stock's place at the close of day t, 0 (worst) to 1 (best), and the parts it is made of.
    w: what world() returns."""
    c, lv = w["beat"], w["log"]
    ok = w["real"][t]
    part = {"year": back_sum(c, t - 21, YEAR - 21), "half": back_sum(c, t, 126), "above": lv[t] - lv[t - 199:t + 1].mean(axis=0),
            "news": w["drops"](t), "managers": np.log1p(w["managers"])}
    r = {k: np.nan_to_num(rank(v, ok) - 0.5) for k, v in part.items()}
    s = (r["year"] + r["half"] + r["above"]) / 3 + r["news"] / 2
    s = np.where(r["managers"] < 0, -9.0, s)
    return np.nan_to_num(rank(s, ok), nan=-1.0), r


def ward(d, k):
    """Sorts items into k groups, always joining the two whose joining spreads a group the least. d: distances."""
    n = len(d)
    if n <= k:
        return np.arange(n)
    d, size, who = d.astype(float) ** 2, np.ones(n), np.arange(n)
    np.fill_diagonal(d, np.inf)
    alive = np.ones(n, bool)
    for _ in range(n - k):
        a, b = divmod(int(np.argmin(d)), n)
        a, b = min(a, b), max(a, b)
        new = ((size + size[a]) * d[a] + (size + size[b]) * d[b] - size * d[a, b]) / (size + size[a] + size[b])
        new[~alive] = np.inf
        size[a] += size[b]
        alive[b] = False
        who[who == b] = a
        d[a], d[:, a] = new, new
        d[b], d[:, b] = np.inf, np.inf
        d[a, a] = np.inf
    return who


def groups(q, t, w):
    """{stock: group} for the best TOP stocks, by how alike they moved against SPY over the last year."""
    top = np.argsort(-q, kind="stable")[:TOP]
    top = top[q[top] >= 0]
    x = w["alike"][t - YEAR + 1:t + 1, top]
    z = (x - x.mean(axis=0)) / (x.std(axis=0) + 1e-9)
    c = np.clip(z.T @ z / len(z), -1, 1)
    return dict(zip(top.tolist(), ward(np.sqrt((1 - c) / 2), GROUPS).tolist()))


def choose(v, held, q, group):
    """The stocks version v owns next: what it holds and still likes, then the best of the rest."""
    out, n = [], defaultdict(int)

    def put(i):
        g = group.get(i, -1 - i)
        if n[g] < v["group"]:
            n[g] += 1
            out.append(i)
    for i in sorted((i for i in held if q[i] >= v["keep"]), key=lambda i: (-q[i], i)):
        put(i)
    for i in np.argsort(-q, kind="stable")[:TOP].tolist():
        if len(out) >= v["stocks"] or q[i] < BUY_AT:
            break
        if i not in out:
            put(i)
    return out


def share(picks, t, w):
    """How much of a version's money goes in its picks. The rest sits in SPY."""
    if not picks:
        return 0.0
    x = w["ret"][t - 62:t + 1, picks].mean(axis=1) - w["spy"][t - 62:t + 1]
    return float(min(1.0, SWING / (x.std() * 252 ** 0.5 + 1e-9)))


# ---------------------------------------------------------------- what goes in
def _raw(symbols):
    """symbol -> {day: (close, dollars traded)}."""
    out = defaultdict(dict)

    def take(rows):
        for r in rows:
            if r["symbol"] in symbols and r["close"] and float(r["close"]) > 0:
                out[r["symbol"]][r["date"]] = (float(r["close"]), float(r["close"]) * float(r["volume"] or 0))
    for p in HISTORY:
        if os.path.exists(p):
            with lzma.open(p, "rt", newline="", encoding="utf-8") as f:
                take(csv.DictReader(f))
    for p in sorted(glob.glob(os.path.join(market.ROOT, "stocks", "*.csv"))):
        take(market._read(p))
    return out


def listed():
    """ticker -> its row in the trend list, for the US stocks funds own."""
    return {r["us_ticker"]: r for r in sorted(market._read(STOCKS), key=lambda r: r["id"], reverse=True) if r["us_ticker"]}


def world(days, names, lv, raw, spy, drops, held_by, extra=()):
    """Everything the score needs, as days x stocks. names: ticker -> company name, for the stocks that may be
    bought. extra: stocks only owned from before."""
    syms = sorted(s for s in set(names) | set(extra) if s in lv)
    n, at = len(days), {d: i for i, d in enumerate(days)}
    px = np.array([trends.grid({s: lv[s]}, days)[s] for s in syms]).T
    have = ~np.isnan(px)
    val = np.array([trends._filled(a) for a in px.T]).T
    ret = np.zeros_like(val)
    with np.errstate(invalid="ignore"):
        ret[1:] = np.nan_to_num(val[1:] / val[:-1] - 1)
    ret = np.clip(ret, -0.9, 1.5)
    close, money = np.zeros_like(ret), np.zeros_like(ret)
    for j, s in enumerate(syms):
        for d, (c, m) in raw.get(s, {}).items():
            if d in at:
                close[at[d], j], money[at[d], j] = c, m
    spy_ret = np.concatenate([[0], spy[1:] / spy[:-1] - 1])
    beat = np.log1p(ret) - np.log1p(spy_ret)[:, None]
    real = np.zeros_like(have)
    core = {s: core_name(names[s]) for s in syms if s in names}
    index = {s: j for j, s in enumerate(syms)}

    def judge(t):
        """Which stocks count on day t: owned by a fund, traded lately, not tiny, and one share class a company."""
        # 40 days with prices are enough, like in the test: before a stock was listed it counts as even with cash.
        usual = np.median(money[max(0, t - 60):t], axis=0)
        last = np.where(have[t], close[t], np.where(have[t - 1], close[t - 1], close[t - 2]))
        ok = have[max(0, t - 2):t + 1].any(axis=0) & (last > PRICE) & (usual > DOLLARS) & (have[:t].sum(axis=0) >= 40)
        ok &= np.array([s in names for s in syms])
        best = {}
        for j in np.flatnonzero(ok):
            c = core[syms[j]]
            if c not in best or usual[j] > usual[best[c]]:
                best[c] = j
        keep = np.zeros(len(syms), bool)
        keep[list(best.values())] = True
        return ok & keep
    news_days = sorted(drops)

    def named(t):
        a, b = bisect.bisect_right(news_days, days[t - NEWS_DAYS]), bisect.bisect_right(news_days, days[t])
        x = np.zeros(len(syms))
        for d in news_days[a:b]:
            for s, k in drops[d].items():
                if s in index:
                    x[index[s]] += k
        return x

    class Real(dict):                                    # judged once per day, when asked
        def __missing__(self, t):
            self[t] = judge(t)
            return self[t]
    return {"symbols": syms, "index": index, "days": days, "real": Real(), "beat": np.cumsum(beat, axis=0), "log": np.cumsum(np.log1p(ret), axis=0),
            "alike": np.log1p(np.clip(ret, -0.5, 1)) - np.log1p(spy_ret)[:, None], "ret": ret, "spy": spy_ret, "val": val, "have": have, "drops": named,
            "managers": np.array([held_by.get(s, 0) for s in syms], float)}


def news_gap(day, before, drops):
    """Days without a news file in the stretch the score looks at."""
    a, b = dt.date.fromisoformat(before), dt.date.fromisoformat(day)
    return sum((a + dt.timedelta(k)).isoformat() not in drops for k in range(1, (b - a).days + 1))


# ---------------------------------------------------------------- when
def due(v, checks, start, day):
    """Should version v check on `day`? checks: the days it already did."""
    if not checks:
        return True
    n = len(trading_days(start, day)) - 1
    last = len(trading_days(start, max(checks))) - 1
    k = (n - v["first"]) // v["every"]                   # the newest check that should have happened by now
    return k >= 0 and v["first"] + k * v["every"] > last


def next_check(v, checks, start, from_day):
    """The day of its next check, as things stand."""
    day = max(checks + [from_day])
    ahead = trading_days(start, (dt.date.fromisoformat(day) + dt.timedelta(90)).isoformat())
    last = ahead.index(max(checks))
    return next(d for i, d in enumerate(ahead) if i > last and i >= v["first"] and (i - v["first"]) % v["every"] == 0)


def pick_day(days, ready, drops):
    """The newest day with prices whose news is in, or the newest day with prices once the news is WAIT days late."""
    for i in range(ready, max(ready - WAIT, -1), -1):
        if days[i] in drops:
            return i
    return ready


def decide(t, w, rows, start):
    """The checks due on day t: [ledger rows without known_at]."""
    q, _ = day_score(t, w)
    group, out, day = groups(q, t, w), [], w["days"][t]
    for v in VERSIONS:
        mine = [r for r in rows if r["version"] == v["key"]]
        if not due(v, [r["date"] for r in mine], start or day, day):
            continue
        held = [w["index"][s] for s in (mine[-1]["stocks"].split() if mine else []) if s in w["index"]]
        picks = choose(v, held, q, group)
        out.append({"date": day, "version": v["key"], "in_picks": round(share(picks, t, w), 4), "stocks": " ".join(w["symbols"][i] for i in picks)})
    return out


# ---------------------------------------------------------------- the account
def replay(rows, days, val, spy, upto):
    """Plays the ledger through real closes. val: ticker -> value of $1 on every day.
    Returns ({version: what it owns}, [(day, worth of everything)], orders still waiting)."""
    todo, waiting = defaultdict(list), []
    for r in rows:
        d = prices.first_close(r["known_at"], days)
        (todo[d] if d and d <= upto else waiting).append(r)
    if not todo:
        return {}, [], waiting
    start, end = days.index(min(todo)), days.index(upto) + 1
    each = MONEY / len(VERSIONS)
    own = {v["key"]: {"cash": each, "at": start, "in": {}, "since": {}} for v in VERSIONS}      # in: ticker -> dollars when last traded

    def now(p, t):
        parts = {s: x * val[s][t] / val[s][p["at"]] if s in val and val[s][p["at"]] > 0 else x for s, x in p["in"].items()}
        return parts, p["cash"] * spy[t] / spy[p["at"]]
    path = []
    for t in range(start, end):
        for r in sorted(todo.get(days[t], ()), key=lambda r: r["date"]):
            p = own[r["version"]]
            parts, idle = now(p, t)
            total, picks, x = sum(parts.values()) + idle, r["stocks"].split(), float(r["in_picks"])
            want = {s: total * x / len(picks) for s in picks}
            left = total * (1 - x) if picks else total
            traded = sum(abs(want.get(s, 0) - parts.get(s, 0)) for s in set(want) | set(parts)) + (abs(left - idle) if p["since"] or p["in"] else left)
            cut = 1 - COST * traded / total
            p.update({"in": {s: v * cut for s, v in want.items()}, "cash": left * cut, "at": t, "since": {s: p["since"].get(s, days[t]) for s in picks}})
        path.append((days[t], sum(sum(a.values()) + b for a, b in (now(p, t) for p in own.values()))))
    for p in own.values():
        p["parts"], p["idle"] = now(p, end - 1)
        p["worth"] = sum(p["parts"].values()) + p["idle"]
    return own, path, waiting


def ready_problem(w, t, drops, through):
    """Why it can't decide today, or None."""
    n, day = int(w["real"][t].sum()), w["days"][t]
    if n < ENOUGH:
        return f"only {n} stocks could be scored"
    gap = news_gap(day, w["days"][t - NEWS_DAYS], drops)
    if gap > NEWS_GAP:
        return f"{gap} days of company news are missing"
    if not through or (int(day[:4]) - int(through[:4])) * 12 + int(day[5:7]) - int(through[5:7]) > OLD:
        return f"the manager counts stop at {through or 'nothing'}"
    return None


def today_names(rows, names):
    """The ledger with every stock under the ticker it has now, so a company that changed its ticker isn't sold and
    bought again. The file itself is never changed."""
    old = {s for r in rows for s in r["stocks"].split()} - set(names)
    new = {s: [x for x in sorted(xs) if x in names] for s, xs in trends._renamed(old).items()} if old else {}
    new = {s: xs[0] for s, xs in new.items() if len(xs) == 1}
    return [dict(r, stocks=" ".join(dict.fromkeys(new.get(s, s) for s in r["stocks"].split()))) for r in rows]


def carried(names):
    """{old ticker: new one} for companies that changed theirs. The news counts, the manager counts and
    the dollars traded from before are still under the old one."""
    was = {}
    for s, xs in trends._renamed(set(names)).items():
        for x in xs - set(names):
            was[x] = s
    return was


def load(rows):
    """(rows, world, days, SPY, QQQ, ready, drops, newest month of the manager counts)."""
    names = {s: r["name"] for s, r in listed().items()}
    rows = today_names(rows, names)
    extra = {s for r in rows for s in r["stocks"].split()}
    bench = market.total_returns({"SPY", "QQQ"})
    lv = trends.levels(set(names) | extra, HISTORY[1])
    first = min(min(by) for by in lv.values())
    days = [d for d in sorted(bench.get("SPY", {})) if d >= first and common.is_trading_day(dt.date.fromisoformat(d))]
    hole = next((d for d in trading_days(days[-15], days[-1]) if d not in set(days)), None)       # SPY is missing a day: wait there
    days = [d for d in days if not hole or d < hole]
    b = {s: trends._filled(a) for s, a in trends.grid(bench, days).items()}
    held_by, through = managers.saved()
    held_by = {s: v["managers"] for s, v in held_by.items()}
    was, drops = carried(names), {}
    for d, by in company_news.saved().items():
        drops[d] = {}
        for s, n in by.items():
            s = was.get(s, s)
            drops[d][s] = drops[d].get(s, 0) + n
    for old, new in was.items():
        held_by[new] = max(held_by.get(new, 0), held_by.get(old, 0))
    raw = _raw(set(names) | extra | set(was))
    for old, new in was.items():
        raw[new] = {**raw.get(old, {}), **raw.get(new, {})}
    w = world(days, names, lv, raw, b["SPY"], drops, held_by, extra)
    ready = trends.newest_ready({s: np.where(w["have"][:, j], 1.0, np.nan) for j, s in enumerate(w["symbols"])}, len(days))
    if ready is None:
        raise RuntimeError("no day has prices for nearly every stock")
    return rows, w, days, b["SPY"], b.get("QQQ", b["SPY"]), ready, drops, through


def build(coverage=None):
    """Records the checks that are due, then plays the account. Returns docs/data/votes.json."""
    rows, w, days, spy, qqq, ready, drops, through = load(market._read(LEDGER))
    t = pick_day(days, ready, drops)
    start, last = min((r["date"] for r in rows), default=None), max((r["date"] for r in rows), default="")
    problem = ready_problem(w, t, drops, through)
    if not problem and days[t] >= max(last, START):
        new = [dict(r, known_at=common.COLLECTED_AT) for r in decide(t, w, rows, start)]
        market._append(LEDGER, COLUMNS, new)
        rows += new
    return dict(page(rows, w, days, spy, qqq, ready, t, drops, through, problem), coverage=coverage)


def page(rows, w, days, spy, qqq, ready, t, drops, through, problem):
    r2 = lambda v: round(float(v), 2)
    val = {s: w["val"][:, j] for s, j in w["index"].items()}
    own, path, waiting = replay(rows, days, val, spy, days[ready])
    about = listed()
    who = lambda s: {"ticker": s, "name": about.get(s, {}).get("name", ""), "trend": about.get(s, {}).get("trend", ""), "id": about.get(s, {}).get("id", "")}
    total = path[-1][1] if path else MONEY
    start = path[0][0] if path else None
    lines = {"account": [[d, r2((v / MONEY - 1) * 100)] for d, v in path]}
    if start:
        i0 = days.index(start)
        for name, a in (("spy", spy), ("qqq", qqq)):
            lines[name] = [[days[i], r2((a[i] / a[i0] - 1) * 100)] for i in range(i0, ready + 1)]
    q, parts = day_score(t, w)
    # What every version has decided to own, filled or not
    plan, before = {}, {}
    for r in rows:
        if r["version"] in plan:
            before[r["version"]] = plan[r["version"]]
        plan[r["version"]] = r
    votes, money, since = defaultdict(int), defaultdict(float), {}
    for p in own.values():
        for s, v in p["parts"].items():
            votes[s] += 1
            money[s] += v
            since[s] = min(p["since"][s], since.get(s, "9"))
    held = [dict(who(s), votes=votes[s], share=r2(money[s] / total * 100), since=since[s], ret=r2((val[s][ready] / val[s][days.index(since[s])] - 1) * 100),
                 place=round(float(q[w["index"][s]]) * 100, 1) if q[w["index"][s]] >= 0 else None) for s in sorted(money, key=lambda s: -money[s])]
    order = defaultdict(lambda: [0, 0.0])
    for r in waiting:
        for s in r["stocks"].split():
            order[s][0] += 1
            order[s][1] += float(r["in_picks"]) / len(r["stocks"].split()) / len(VERSIONS)
    # Every past check: what came in and what went out
    log, mine = [], {}
    for r in sorted(rows, key=lambda r: r["date"]):
        old, new = set(mine.get(r["version"], ())), set(r["stocks"].split())
        log.append((r["date"], r["version"], new - old, old - new))
        mine[r["version"]] = new
    changes = []
    for d in sorted({x[0] for x in log}, reverse=True):
        got, gone = defaultdict(int), defaultdict(int)
        for _, _, a, b in (x for x in log if x[0] == d):
            for s in a:
                got[s] += 1
            for s in b:
                gone[s] += 1
        top = lambda c: [[s, n] for s, n in sorted(c.items(), key=lambda x: (-x[1], x[0]))]
        changes.append({"date": d, "versions": sum(x[0] == d for x in log), "bought": top(got), "sold": top(gone)})
    taken = {s for r in plan.values() for s in r["stocks"].split()}
    best = [i for i in np.argsort(-q, kind="stable").tolist() if q[i] >= 0]
    board = [dict(who(w["symbols"][i]), place=round(float(q[i]) * 100, 1), owned=w["symbols"][i] in taken,
                  **{k: round((float(parts[k][i]) + 0.5) * 100) for k in ("year", "half", "above", "news", "managers")}) for i in best[:100]]
    begin = min((r["date"] for r in rows), default=None)
    done = lambda k: [r["date"] for r in rows if r["version"] == k]
    return {"through": days[ready], "judged": days[t], "start": start, "money": MONEY, "value": r2(total), "cost": COST * 100, "lines": lines,
            "in_spy": r2(sum(p["idle"] for p in own.values()) / total * 100) if own else None, "held": held, "problem": problem,
            "waiting": {"date": max((r["date"] for r in waiting), default=None), "versions": len(waiting), "in_spy": r2((1 - sum(o[1] for o in order.values()) * len(VERSIONS) / max(len(waiting), 1)) * 100),
                        "stocks": [dict(who(s), votes=n, share=r2(x * 100 * len(VERSIONS) / len(waiting))) for s, (n, x) in sorted(order.items(), key=lambda o: (-o[1][1], o[0]))]},
            "versions": [dict({k: v[k] for k in ("key", "stocks", "group", "every")}, keep=round((1 - v["keep"]) * 100), owns=len(plan[v["key"]]["stocks"].split()) if v["key"] in plan else 0,
                              ret=r2((own[v["key"]]["worth"] / (MONEY / len(VERSIONS)) - 1) * 100) if own else None,
                              next=next_check(v, done(v["key"]), begin, days[t]) if done(v["key"]) else None) for v in VERSIONS],
            "changes": changes[:40], "board": board, "scored": int(w["real"][t].sum()), "news_through": max(drops, default=None), "managers_through": through}
