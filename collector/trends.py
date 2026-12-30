"""The 100 topics: a trend score for each one every day, and one pretend account that trades them
(added Dec 26, 2026).

  data/labels/topics.csv        the topics and their stocks. Only `main` stocks count toward a score
  data/trends/scores/{month}.csv   every topic's score for every day, as it was known that day
  data/paper/trends.csv         every pretend buy and sell. Only ever added to

THE SCORE. A topic's return is the average return of its main stocks that have prices. Its "line" is
that return against SPY's. 32 simple rules each say yes or no every day, and the score is the share
that say yes, averaged over the last 5 days. Each rule is one way in and one way out:
  in   the line is above its 100-day average, or its 200-day average
       ahead of SPY by 5 points, or by 10 points, over 3 months (63 trading days)
       ahead by 10 points over 6 months (126 days)
       ahead over 6 months by 1 normal swing, or by 1.5
       one of the 20 topics furthest ahead over 6 months
  out  the line fell 15% from its best since that rule said yes
       the line's slow MACD (60 and 130 days) is below zero
       the line is under its 200-day average, or its 100-day average

THE ACCOUNT. $12,000 in 12 equal spots of $1,000. A spot with no topic sits in SPY.
  buy   score 60%+, the topic's price above its 100-day average and its line above its 50-day average.
        Highest score first (ties: furthest ahead over 3 months). At most 4 topics from one area.
        Not within 5 trading days of selling the same topic
  sell  score under 40%, or the topic is up 30% since it was bought
Everything is decided from one finished day's prices and traded at the first close after the tracker
had them (prices.first_close). Buying and selling each cost 0.15%. A topic is bought as equal money in
each of its main stocks, and left alone until it is sold.

The rules were picked on Dec 26, 2026 because they held up in older markets (industries since 1930),
where they beat the market by about 3 points a year. On these topics they did far better from 2025 on,
but the topics were chosen knowing what had already gone up. Nothing before the first trade counts.
Plain Python, no AI, no real money.

THE SECOND ACCOUNT (added Dec 27, 2026) is played by this same code with the same score, rules and money, but
on the 315 trends the whole market is split into, and with one more rule: it doesn't buy a loner. See
collector/niches.py. Nothing about the first account changed.
"""
import csv
import datetime as dt
import glob
import lzma
import os
from collections import defaultdict

import numpy as np

from collector import common, market, paused, prices
from collector.health import trading_days

TOPICS = os.path.join(common.DATA, "labels", "topics.csv")
LEDGER = os.path.join(common.DATA, "paper", "trends.csv")
COLUMNS = ["date", "known_at", "action", "topic", "reason", "score", "stocks"]
SCORE_COLUMNS = ["date", "known_at", "topic", "score", "fits", "lead_3mo", "stocks"]
SCORES = os.path.join(common.DATA, "trends", "scores")
HISTORY = os.path.join(market.ROOT, "history", "us_stocks_2y.csv.xz")
SPOTS, START_MONEY, PER_AREA = 12, 12000.0, 4
BUY_AT, SELL_UNDER, TAKE, COST, WAIT = 0.60, 0.40, 0.30, 0.0015, 5
READY = 0.95              # a day is judged once this share of the topics' stocks have its price
WARM = 126                # trading days of history before the first score
START = "2026-12-24"      # the first day scored
GOAL = 90                 # full days of fund coverage before the big review
DAY_ONE = None            # the day the count starts, like "2027-01-11". None = not started: Kaleb reset the
                          # clock on Dec 27, 2026, and day 1 waits until every area of the market is covered


# ---------------------------------------------------------------- the score
def _back(x, k):
    out = np.full_like(x, np.nan)
    out[k:] = x[:-k]
    return out


def _mean(x, k):
    """Average of the last k days, blank until there are k."""
    out = np.full_like(x, np.nan)
    if len(x) >= k:
        c = np.cumsum(np.vstack([np.zeros((1, x.shape[1])), x]), axis=0)
        out[k - 1:] = (c[k:] - c[:-k]) / k
    return out


def _spread(x, k, need):
    """How much x usually moves in a day, over the last k days (at least `need`)."""
    out = np.full_like(x, np.nan)
    for t in range(need - 1, len(x)):
        out[t] = x[max(0, t - k + 1):t + 1].std(axis=0, ddof=1)
    return out


def _ema(x, span):
    a, out = 2 / (span + 1), np.empty_like(x)
    out[0] = x[0]
    for t in range(1, len(x)):
        out[t] = a * x[t] + (1 - a) * out[t - 1]
    return out


def score(topic, spy):
    """topic: days x topics of daily returns, spy: daily returns (both start with a 0 row).
    Returns score, fits (price and line above their averages), lead over 3 months, for every day and topic."""
    n, m = topic.shape
    lead = np.log1p(topic) - np.log1p(spy)[:, None]
    total = np.cumsum(lead, axis=0)
    line, price = np.exp(total), np.exp(np.cumsum(np.log1p(topic), axis=0))
    m50, m100, m200 = _mean(line, 50), _mean(line, 100), _mean(line, 200)
    q, h = total - _back(total, 63), total - _back(total, 126)
    with np.errstate(invalid="ignore", divide="ignore"):
        swing = h / (_spread(lead, 126, 100) * 126 ** 0.5)
        rank = np.where(np.isnan(h), m + 1, (h[:, None, :] > h[:, :, None]).sum(axis=2) + 1)
        slow = _ema(line, 60) - _ema(line, 130)
        ways_in = [line > m100, line > m200, q > .05, q > .10, h > .10, swing > 1, swing > 1.5, rank <= max(1, round(m / 5))]
        ways_out = [slow < 0, line < m200, line < m100]
        fits = (price > _mean(price, 100)) & (line > m50)
    votes = np.zeros((n, m))
    for a in ways_in:
        for x in ways_out:
            on = np.zeros(m, bool)
            for t in range(WARM, n):
                on = (on | a[t]) & ~x[t]
                votes[t] += on
        on, best = np.zeros(m, bool), np.zeros(m)
        for t in range(WARM, n):
            best = np.where(on, np.maximum(best, line[t]), 0)
            stay = on & (line[t] >= best * .85)
            new = a[t] & ~on
            best = np.where(new, line[t], best)
            on = stay | new
            votes[t] += on
    votes /= len(ways_in) * (len(ways_out) + 1)
    out = np.array([votes[max(WARM, t - 4):t + 1].mean(axis=0) if t >= WARM else np.zeros(m) for t in range(n)])
    return out, fits, np.expm1(np.nan_to_num(q))


# ---------------------------------------------------------------- prices
def topics():
    """[{area, topic, description, main: [symbols], ...}], in the file's order."""
    return [dict(r, main=r["main"].split()) for r in market._read(TOPICS)]


def _history(symbols, path=None):
    """symbol -> {day: value of $1 with dividends put back}, from the packed two-year file."""
    out, prev, path = defaultdict(dict), {}, path or HISTORY
    if not os.path.exists(path):
        return out
    with lzma.open(path, "rt", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):                      # one stock after another, oldest day first
            s = r["symbol"]
            if s in symbols and r["close"] and float(r["close"]) > 0:
                c = float(r["close"])
                last = prev.get(s)
                out[s][r["date"]] = last[1] * (c + float(r["dividend"] or 0)) / last[0] if last else 1.0
                prev[s] = (c, out[s][r["date"]])
    return out


def _renamed(symbols):
    """symbol -> the other US symbols its stock ID was saved under (a company that changed its ticker)."""
    ids, by = {}, defaultdict(set)
    for p in sorted(glob.glob(os.path.join(market.ROOT, "stocks", "*.csv"))):
        for r in market._read(p):
            if "." not in r["symbol"]:
                ids[r["symbol"]] = r["id"]
                by[r["id"]].add(r["symbol"])
    return {s: by[ids[s]] - {s} for s in symbols if s in ids and len(by[ids[s]]) > 1}


def _join(old, new):
    """Carries `old` on with `new` from the newest day both have."""
    if not old:
        return dict(new)
    both = [d for d in new if d in old]
    if not both:
        return dict(old, **{d: old[max(old)] * v / new[min(new)] for d, v in new.items() if d > max(old)})
    at = max(both)
    return dict(old, **{d: old[at] * v / new[at] for d, v in new.items() if d > at})


def levels(symbols, more=None):
    """symbol -> {day: value of $1}. The two-year file first, then the prices saved every day.
    more: a second two-year file (or several), for stocks that aren't in the first. With it, a company that changed its ticker also
    keeps the prices from before under its new one (the first account's list always has the old one)."""
    symbols = set(symbols)
    other = _renamed(symbols)
    daily = market.total_returns(symbols | {x for v in other.values() for x in v}, "stocks")
    past, out = _history(symbols | {x for v in other.values() for x in v} if more else symbols), {}
    if more:
        for path in [more] if isinstance(more, str) else more:
            past.update(_history((symbols | {x for v in other.values() for x in v}) - set(past), path))
    for s in symbols:
        by = _join(past.get(s, {}), daily.get(s, {}))
        for x in sorted(other.get(s, ()), key=lambda x: max(daily.get(x) or [""])):
            if by and daily.get(x) and max(daily[x]) > max(by):
                by = _join(by, daily[x])
            before = _join(past.get(x, {}), daily.get(x, {})) if more else {}
            if by and before and min(before) < min(by):
                by = _join(before, by)
        if by:
            out[s] = by
    return out


def grid(lv, days):
    """symbol -> its value on every one of `days` (blank where there is no price)."""
    at = {d: i for i, d in enumerate(days)}
    out = {}
    for s, by in lv.items():
        a = np.full(len(days), np.nan)
        for d, v in by.items():
            if d in at:
                a[at[d]] = v
        out[s] = a
    return out


def _filled(a):
    """Blanks take the last value before them."""
    i = np.where(np.isnan(a), 0, np.arange(len(a)))
    return a[np.maximum.accumulate(i)]


def topic_returns(tops, px, n):
    """days x topics: the average return of each topic's main stocks that have a price that day."""
    out = np.zeros((n, len(tops)))
    ret = {}
    for s, a in px.items():
        r = np.full(n, np.nan)
        r[1:] = a[1:] / _filled(a)[:-1] - 1              # after a gap, the return since the last price
        ret[s] = np.clip(r, -.5, 1)                      # one odd price can't run a topic
    for j, t in enumerate(tops):
        rs = [ret[s] for s in t["main"] if s in ret]
        if rs:
            m = np.array(rs)
            k = (~np.isnan(m)).sum(axis=0)
            out[:, j] = np.where(k > 0, np.nansum(m, axis=0) / np.maximum(k, 1), 0)
    return out


def newest_ready(px, n):
    """Index of the newest day with a price for nearly every stock that still trades, or None."""
    m = np.array([~np.isnan(a) for a in px.values()])
    for i in range(n - 1, max(n - 12, 0), -1):
        alive = m[:, max(0, i - 10):i + 1].any(axis=1)
        if alive.any() and m[alive, i].mean() >= READY:
            return i
    return None


# ---------------------------------------------------------------- the account
def replay(rows, days, px, spy, upto=None):
    """Plays the ledger through real closes. Returns (spots, closed trades, value for every day from the start).
    A spot is {topic or None, cash (dollars when it was filled), at (day index), stocks, row}."""
    val = {s: _filled(a) for s, a in px.items()}
    todo = defaultdict(list)
    waiting = []
    for r in rows:
        d = prices.first_close(r["known_at"], days)
        if d and (upto is None or d <= upto):
            todo[d].append(r)
        else:
            waiting.append(r)
    if not todo:
        return [], [], [], waiting
    end = len(days) if upto is None else days.index(upto) + 1
    start = days.index(min(todo))
    spots = [{"topic": None, "cash": START_MONEY / SPOTS, "at": start, "stocks": [], "row": None} for _ in range(SPOTS)]

    def worth(p, t):
        got = [val[s][t] / val[s][p["at"]] for s in p["stocks"] if s in val and val[s][p["at"]] > 0]
        return p["cash"] * (sum(got) / len(got) if got else spy[t] / spy[p["at"]] if p["topic"] is None else 1.0)
    closed, path = [], []
    for t in range(start, end):
        for r in sorted(todo.get(days[t], ()), key=lambda r: (r["date"], r["action"] != "sell")):
            if r["action"] == "sell":
                p = next((p for p in spots if p["topic"] == r["topic"]), None)
                if p is None:
                    continue
                gain = worth(p, t) / p["cash"]
                closed.append({"topic": p["topic"], "bought": days[p["at"]], "sold": days[t], "reason": r["reason"],
                               "ret": ((1 - COST) ** 2 * gain - 1) * 100, "spy": (spy[t] / spy[p["at"]] - 1) * 100,
                               "days": t - p["at"], "stocks": p["stocks"]})
                p.update(topic=None, cash=worth(p, t) * (1 - COST), at=t, stocks=[], row=None)
            else:
                p = next((p for p in spots if p["topic"] is None), None)
                if p is None:
                    continue
                p.update(topic=r["topic"], cash=worth(p, t) * (1 - COST), at=t, stocks=r["stocks"].split(), row=r)
        path.append((days[t], sum(worth(p, t) for p in spots)))
    for p in spots:
        p["worth"] = worth(p, end - 1)
    return spots, closed, path, waiting


def decide(d, days, tops, sc, fits, lead, rows, px, spy, skip=None):
    """The orders for finished day d: [(action, topic, reason, score, stocks)].
    skip: days x topics, True where a topic can't be bought (the second account's extra rule)."""
    i = days.index(d)
    at, area = {t["topic"]: j for j, t in enumerate(tops)}, {t["topic"]: t["area"] for t in tops}
    spots, _, _, waiting = replay(rows, days, px, spy, d)
    held = {p["topic"]: p for p in spots if p["topic"]}
    leaving = {r["topic"] for r in waiting if r["action"] == "sell"}
    coming = {r["topic"] for r in waiting if r["action"] == "buy"}
    out, sold = [], set()
    for name, p in held.items():
        if name in leaving:
            continue
        s = sc[i, at[name]] if name in at else 0.0
        gain = p["worth"] / p["cash"] - 1
        why = "Topic was taken off the list" if name not in at else f"Score fell to {s * 100:.0f}%" if s < SELL_UNDER - 1e-9 else \
            f"Up {gain * 100:.0f}%, profit taken" if gain >= TAKE else None
        if why:
            out.append(("sell", name, why, s, []))
            sold.add(name)
    have = (set(held) | coming) - sold - leaving
    count = defaultdict(int)
    for name in have:
        count[area.get(name, "")] += 1
    recent = set(days[max(0, i - WAIT + 1):i + 1])
    cooling = leaving | sold | {r["topic"] for r in rows if r["action"] == "sell" and (prices.first_close(r["known_at"], days) or "9") in recent}
    order = sorted(range(len(tops)), key=lambda j: (-round(sc[i, j], 4), -lead[i, j], tops[j]["topic"]))
    for j in order:
        t = tops[j]
        name = t["topic"]
        if len(have) >= SPOTS or sc[i, j] < BUY_AT - 1e-9:
            break
        if not fits[i, j] or skip is not None and skip[i, j] or name in have or name in cooling or count[t["area"]] >= PER_AREA:
            continue
        stocks = [s for s in t["main"] if s in px and not np.isnan(px[s][max(0, i - 2):i + 1]).all()]
        if stocks:
            out.append(("buy", name, f"Score {sc[i, j] * 100:.0f}%", sc[i, j], stocks))
            have.add(name)
            count[t["area"]] += 1
    return out


# ---------------------------------------------------------------- 90 full days
def coverage(funds, fund_dates, day_one="set above"):
    """How many trading days have a file from every fund tracked by then, and when 90 is likely."""
    day_one = DAY_ONE if day_one == "set above" else day_one
    first = {f: min(ds) for f, ds in fund_dates.items() if f in funds and ds}
    newest = max((max(ds) for ds in fund_dates.values() if ds), default=None)
    if not newest or not day_one:
        return {"done": 0, "goal": GOAL, "since": day_one, "likely": None, "missed": []}
    have = {f: set(ds) for f, ds in fund_dates.items()}
    d = dt.date.fromisoformat(day_one)
    since, full, short = d.isoformat(), [], []
    while d.isoformat() <= newest:
        if common.is_trading_day(d):
            x = d.isoformat()
            gone = [f for f, a in first.items() if a <= x and x not in have[f]]
            (short if gone else full).append(x)
        d += dt.timedelta(1)
    left, day = max(0, GOAL - len(full)), dt.date.fromisoformat(full[-1]) if full else common.previous_trading_day(d.fromisoformat(since))
    while left:
        day += dt.timedelta(1)
        left -= common.is_trading_day(day)
    # A day newer than the last full one may still be filling up; an older one is a real miss.
    return {"done": min(len(full), GOAL), "goal": GOAL, "since": since, "likely": day.isoformat(),
            "missed": [x for x in short if full and x < full[-1]]}


# ---------------------------------------------------------------- every run
def recorded(folder=None):
    """Every saved score row, oldest first."""
    return [r for p in sorted(glob.glob(os.path.join(folder or SCORES, "*.csv"))) for r in market._read(p)]


def build(funds, fund_dates, second=None):
    """Records the newest day's scores and orders, then plays the account. Returns docs/data/trends.json.
    second: collector/niches.py, for the second account. It brings its own list, files and extra rule."""
    ledger, folder = (second.LEDGER, second.SCORES) if second else (LEDGER, SCORES)
    rows, old = market._read(ledger), recorded(folder)
    tops = second.topics(rows) if second else topics()
    bench = market.total_returns({"SPY", "QQQ"})
    lv = levels({s for t in tops for s in t["main"]} | {s for r in rows for s in r["stocks"].split()}, second and second.HISTORY)
    first = min((min(by) for by in lv.values()), default="9")
    days = [d for d in sorted(bench.get("SPY", {})) if d >= first and common.is_trading_day(dt.date.fromisoformat(d))]
    # If SPY is missing a day, everything waits at the day before until it is filled in.
    hole = next((d for d in trading_days(START, days[-1]) if d not in set(days)), None) if days[-1] >= START else None
    days = [d for d in days if not hole or d < hole]
    px = grid(lv, days)
    b = {s: _filled(a) for s, a in grid(bench, days).items()}
    main = {s: px[s] for t in tops for s in t["main"] if s in px}
    ready = newest_ready(main, len(days))
    if ready is None:
        raise RuntimeError("no day has prices for the topics' stocks")
    if second:                                           # only trends with enough priced stocks can be scored
        tops, rest = second.scored(tops, px, ready, rows)
    ret = topic_returns(tops, px, len(days))
    spy_ret = np.concatenate([[0], b["SPY"][1:] / b["SPY"][:-1] - 1])
    sc, fits, lead = score(ret[:ready + 1], spy_ret[:ready + 1])
    family = second.family(tops, lead) if second else None
    skip = second.skip(tops, family) if second else None
    newest = days[ready]
    judged = {r["date"] for r in old} | {r["date"] for r in rows}
    if newest not in judged and newest > max(judged, default=""):
        new = [{"date": newest, "known_at": common.COLLECTED_AT, "action": a, "topic": n, "reason": why, "score": round(float(s), 4),
                "stocks": " ".join(ks)} for a, n, why, s, ks in ([] if paused.off("niches" if second else "trends") else decide(newest, days, tops, sc, fits, lead, rows, px, b["SPY"], skip))]
        if new or not os.path.exists(ledger):
            market._append(ledger, COLUMNS, new)
        rows += new
        # A day the tracker never got to in time is filled in too, marked with when it really was.
        for i in [i for i in range(ready + 1) if days[i] > max(judged, default=days[ready - 1])]:
            add = [{"date": days[i], "known_at": common.COLLECTED_AT, "topic": t["topic"], "score": round(float(sc[i, j]), 4),
                    "fits": int(fits[i, j]), "lead_3mo": round(float(lead[i, j]) * 100, 2),
                    "stocks": sum(1 for s in t["main"] if s in px and not np.isnan(px[s][i])),
                    **({"others": len(t["others"]), "others_up": int(family[i, j])} if second else {})} for j, t in enumerate(tops)]
            market._append(os.path.join(folder, days[i][:7] + ".csv"), second.SCORE_COLUMNS if second else SCORE_COLUMNS, add)
            old += add
    page = _page(tops, days, ready, rows, old, px, b, ret, coverage(funds, fund_dates))
    return second.finish(page, tops, rest, old) if second else page


def _page(tops, days, ready, rows, old, px, b, ret, cover):
    spots, closed, path, waiting = replay(rows, days, px, b["SPY"], days[ready])
    r2 = lambda v: round(float(v), 2)
    start = path[0][0] if path else None
    i0 = days.index(start) if start else ready
    line = {"account": [[d, r2((v / START_MONEY - 1) * 100)] for d, v in path]}
    if start:
        avg = np.cumprod(np.concatenate([[1], 1 + ret[i0 + 1:ready + 1].mean(axis=1)]))
        for name, a in (("spy", b["SPY"]), ("qqq", b.get("QQQ", b["SPY"]))):
            line[name] = [[days[i], r2((a[i] / a[i0] - 1) * 100)] for i in range(i0, ready + 1)]
        line["topics"] = [[days[i0 + k], r2((v - 1) * 100)] for k, v in enumerate(avg)]
    last = {}
    for r in old:
        last.setdefault(r["topic"], []).append(r)
    now = {n: v[-1] for n, v in last.items()}
    before = {n: v[-6] for n, v in last.items() if len(v) > 5}
    area = {t["topic"]: t["area"] for t in tops}
    spy_since = lambda i: (b["SPY"][ready] / b["SPY"][i] - 1) * 100
    held = [{"topic": p["topic"], "area": area.get(p["topic"], ""), "bought": days[p["at"]], "days": ready - p["at"], "why": p["row"]["reason"],
             "score": float(now[p["topic"]]["score"]) if p["topic"] in now else None, "worth": r2(p["worth"]),
             "ret": r2((p["worth"] / p["cash"] - 1) * 100), "spy": r2((p["worth"] / p["cash"] - 1) * 100 - spy_since(p["at"])), "stocks": p["stocks"],
             "leaving": any(r["action"] == "sell" and r["topic"] == p["topic"] for r in waiting)}
            for p in spots if p["topic"]]
    done = [dict(t, area=area.get(t["topic"], ""), ret=r2(t["ret"]), spy=r2(t["ret"] - t["spy"])) for t in closed]
    own, coming = {h["topic"] for h in held}, {r["topic"] for r in waiting if r["action"] == "buy"}
    board = []
    for t in tops:
        r = now.get(t["topic"])
        s, ok = (float(r["score"]), r["fits"] in (1, "1")) if r else (0.0, False)
        was = float(before[t["topic"]]["score"]) if t["topic"] in before else None
        board.append({"area": t["area"], "topic": t["topic"], "help": t["description"], "score": s, "was": was,
                      "lead": float(r["lead_3mo"]) if r else None, "stocks": t["main"],
                      "state": "Owned" if t["topic"] in own else "Buying next" if t["topic"] in coming else
                      "On" if s >= BUY_AT and ok else "On, but slipping" if s >= BUY_AT else "In between" if s >= SELL_UNDER else "Off"})
    return {"through": days[ready], "start": start, "spots": SPOTS, "money": START_MONEY, "per_area": PER_AREA, "buy_at": BUY_AT * 100, "sell_under": SELL_UNDER * 100,
            "take": TAKE * 100, "cost": COST * 100, "value": r2(path[-1][1]) if path else START_MONEY, "lines": line,
            "coverage": cover, "held": held, "closed": sorted(done, key=lambda t: (t["sold"], t["topic"]), reverse=True),
            "waiting": [{"action": r["action"], "topic": r["topic"], "area": area.get(r["topic"], ""), "reason": r["reason"], "date": r["date"],
                         "known_at": r["known_at"], "stocks": r["stocks"].split()} for r in waiting],
            "board": sorted(board, key=lambda x: (-x["score"], -(x["lead"] or 0)))}
