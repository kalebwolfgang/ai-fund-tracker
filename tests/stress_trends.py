"""Stress test for the 100 topics and the account that trades them. Run:  python tests/stress_trends.py 1 2 3

Same idea as stress_paper.py: a made-up market where every right answer is known, and the tracker's
real code run on it up to four times a day for 65 trading days, while things break: runs that stop
partway, sites that time out, SPY or QQQ missing, splits, dividends, halted and bought-out stocks,
companies that change their ticker, stocks every fund sold, days when nothing ran, half days and
holidays. Every score, every order and every dollar is then worked out a second time by separate
code (pandas, from the true prices) and compared. Nothing here touches the real data folder.

"python tests/stress_trends.py niches 1 2" does the same for the second account (collector/niches.py), with a list of
trends that changes when funds sell a stock, and checks its loner rule against the true prices.
"""
import csv
import datetime as dt
import json
import lzma
import math
import os
import random
import shutil
import sys
import tempfile
from collections import defaultdict

import numpy as np
import pandas as pd
from freezegun import freeze_time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collector import common, market, niches, papercheck, paused, prices, trends      # noqa: E402
from stress_paper import ET, Answer, Clock, World                      # noqa: E402

paused.OFF.clear()                  # paused for real, but both accounts must still work the day they are switched back on
BAD = []
SECOND = "niches" in sys.argv       # which account
TOPICS, EACH, AREAS = 60, 5, 6
FIRST, LAST = "2026-12-24", "2027-03-30"
trends.DAY_ONE = "2026-12-15"        # the 90-day clock, running in these made-up markets


def check(ok, what):
    if not ok:
        BAD.append(what)


class Topics(World):
    """Stocks move together inside a topic, and topics drift up and down for months, so they turn on and off."""

    def __init__(self, seed):
        rnd = random.Random(seed + 7)
        drift = {}
        for j in range(TOPICS):
            i, by = 0, []
            while i < 400:
                n = rnd.randint(15, 70)
                by += [rnd.gauss(0.0004, 0.008)] * n
                i += n
            drift[j] = [x + rnd.gauss(0, 0.012) for x in by]
        names = [f"S{chr(65 + n // 676 % 26)}{chr(65 + n // 26 % 26)}{chr(65 + n % 26)}" for n in range(TOPICS * EACH)]
        where = {s: n // EACH for n, s in enumerate(names)}
        super().__init__(seed, TOPICS * EACH, dt.date(2026, 3, 2), dt.date(2027, 4, 9), lambda s, i: drift[where[s]][i] if s in where else 0)
        self.long_blank = set(rnd.sample(sorted(self.long_blank), len(self.long_blank) // 2))
        free = [s for s in self.stocks if s not in self.gone and s not in self.split and s not in self.div]
        live = [x for x in self.days if FIRST < x < LAST]
        self.lost = set()
        self.rename = {s: (rnd.choice(live[5:-20]), "R" + s) for s in rnd.sample(free, 8)}
        self.old = {new: s for s, (_, new) in self.rename.items()}
        self.dropped = {s: rnd.choice(live[3:-10]) for s in rnd.sample([s for s in free if s not in self.rename], 12)}   # every fund sold it
        self.topic = {s: f"Topic {where[s]:02d}" for s in self.stocks}
        self.stock_of = defaultdict(list)
        for s, t in self.topic.items():
            self.stock_of[t].append(s)
        self.area = {f"Topic {j:02d}": f"Area {j % AREAS}" for j in range(TOPICS)}

        self.lists = {}

    def group(self, held):
        out = defaultdict(list)
        for s in held:
            out[self.topic[self.old.get(s, s)]].append(s)
        return out

    def answer(self, s, now):
        today = now.date().isoformat()
        base = self.old.get(s, s)
        if base in self.rename:
            when, new = self.rename[base]
            if (s == base and today >= when) or (s == new and today < when):
                return 404, None
        return self.yahoo(base, now)

    def held(self, today):
        """What the funds own today: symbol -> stock ID."""
        out = {}
        for s in self.stocks:
            if today > self.dropped.get(s, "9") or today > self.gone.get(s, "9"):
                continue
            when, new = self.rename.get(s, ("9", s))
            out[new if today >= when else s] = "ID" + s
        return out


def simulate(seed):
    w = Topics(seed)
    rnd = random.Random(seed + 500)
    tmp = tempfile.mkdtemp()
    data = os.path.join(tmp, "data")
    for x in ("paper", "labels", "market/history"):
        os.makedirs(os.path.join(data, x))
    keep = {(o, k): getattr(o, k) for o, k in [(common, "ROOT"), (common, "DATA"), (common, "COLLECTED_AT"), (market, "ROOT"), (market, "time"), (market, "stock_list"),
            (market, "GAUGES"), (market.requests, "get"), (prices, "exchanges"), (trends, "TOPICS"), (trends, "LEDGER"), (trends, "SCORES"), (trends, "HISTORY"),
            (niches, "STOCKS"), (niches, "TRENDS"), (niches, "LEDGER"), (niches, "SCORES"), (niches, "HISTORY")]}
    common.ROOT, common.DATA, market.ROOT = tmp, data, os.path.join(data, "market")
    trends.TOPICS, trends.LEDGER = os.path.join(data, "labels", "topics.csv"), os.path.join(data, "paper", "trends.csv")
    trends.SCORES, trends.HISTORY = os.path.join(data, "trends", "scores"), os.path.join(data, "market", "history", "us_stocks_2y.csv.xz")
    niches.STOCKS, niches.TRENDS = os.path.join(data, "labels", "trend_stocks.csv"), os.path.join(data, "labels", "trends.csv")
    niches.LEDGER, niches.SCORES = os.path.join(data, "paper", "niches.csv"), os.path.join(data, "trends", "niche_scores")
    niches.HISTORY = os.path.join(data, "market", "history", "more.csv.xz")
    book = niches if SECOND else trends
    market.GAUGES = {"SPY": "", "QQQ": ""}
    with open(os.path.join(tmp, "funds.csv"), "w") as f:
        f.write("ticker\nFAA\n")
    with open(trends.TOPICS, "w") as f:
        f.write("area,topic,description,main,related,foreign\n" + "".join(f"{w.area[t]},{t},,{' '.join(ss)},,\n" for t, ss in sorted(w.stock_of.items())))
    with open(niches.TRENDS, "w") as f:
        f.write("trend,area,description,added\n" + "".join(f"{t},{w.area[t]},,\n" for t in sorted(w.stock_of)) + "Other,Other,,\nTiny,Area 0,,\n")
    listed = lambda held: [[w.area[w.topic[w.old.get(s, s)]], w.topic[w.old.get(s, s)], s, "Company " + k, "", "", k, s] for s, k in sorted(held.items())]

    def list_today(held):                                    # what trend_list.py writes: a stock every fund sold is gone from it
        with open(niches.STOCKS, "w", newline="") as f:
            csv.writer(f).writerows([["area", "trend", "ticker", "name", "on_the_list_since", "also_fits", "id", "us_ticker"]] + listed(held)
                                    + [["Area 0", "Tiny", "DG FP", "Vinci", "", "", "V", ""], ["Area 0", "Tiny", "SAAA", "Another Name", "", "", "W", "SAAAF"]])
    half = set(rnd.sample(sorted(w.stocks), len(w.stocks) // 4)) if SECOND else set()       # these are in the second price file
    for path, mine in ((trends.HISTORY, [s for s in w.stocks if s not in half]), (niches.HISTORY, sorted(half))):
      with lzma.open(path, "wt", newline="") as f:              # saved once, on Dec 23, 2026
        f.write("date,symbol,open,high,low,close,volume,dividend\n")
        for s in mine:
            for x in w.days:
                if x <= "2026-12-23" and w.trades(s, x):
                    f.write(f"{x},{s},,,,{w.bars[s][x]['close'] * w.split.get(s, (0, 1))[1]},1,\n")
    os.makedirs(os.path.join(data, "market", "etf"))
    with open(os.path.join(data, "market", "etf", "2026.csv"), "w") as f:
        f.write(",".join(market.ETF_COLUMNS) + "\n" + "".join(f"{x},{s},,,,{w.bars[s][x]['close']},1,\n" for x in w.days if x <= "2026-12-22" for s in ("SPY", "QQQ")))
    trouble = {"p": 0, "no": set()}

    def get(url, **_):
        s = url.split("/chart/")[1].split("?")[0]
        if s in trouble["no"] or rnd.random() < trouble["p"]:
            return Answer(502, None)
        return Answer(*w.answer(s, dt.datetime.now(ET)))
    market.requests.get = get
    clock = market.time = Clock()
    page, before, runs, alarms, files = None, [], 0, [], {"FAA": [], "FBB": []}
    live = [x for x in w.days if FIRST <= x <= LAST]
    skipped = set(rnd.sample(live[4:-6], 3))
    try:
        day = dt.date(2026, 12, 24)
        while day.isoformat() <= LAST:
            times = [] if day.isoformat() in skipped else [t for t in [(3, 30), (8, 1), (14, 5), (20, 1)] if rnd.random() > 0.15]
            if rnd.random() < 0.2 and times:
                times[-1] = rnd.choice([(12, 29), (12, 31), (14, 0), (15, 29), (15, 31), (15, 59), (16, 30), (17, 59), (18, 30)])
            for h, m in times:
                at = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=ET)
                with freeze_time(at.astimezone(dt.timezone.utc)):
                    runs += 1
                    trouble["no"] = rnd.choice([{"QQQ"}, {"SPY"}]) if rnd.random() < 0.12 else set()
                    trouble["p"] = rnd.choice([0, 0.01, 0.03, 0.3 if rnd.random() < 0.15 else 0])
                    common.COLLECTED_AT = at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                    market.stock_list = lambda now=day.isoformat(): {s: (k, {}) for s, k in w.held(now).items()}
                    notes = market.Notes()
                    clock.t = 0.0
                    market.funds_and_gauges(notes)
                    clock.t = 0.0
                    market.stocks(notes, rnd.choice([market.STOCK_SECONDS, 60]) if rnd.random() < 0.3 else market.STOCK_SECONDS)
                    notes.save()
                    files = {"FAA": [x for x in w.days if "2026-12-15" <= x < day.isoformat()], "FBB": [x for x in w.days if "2026-12-15" <= x < day.isoformat() and x != "2027-01-20"]}
                    if SECOND:
                        list_today(w.held(day.isoformat()))
                        w.lists[common.COLLECTED_AT] = {t: [w.old.get(s, s) for s in ss] for t, ss in w.group(w.held(day.isoformat())).items()}
                        page = trends.build(files, files, niches)
                    else:
                        page = trends.build(files, files)
                    rows = [open(p).read() for p in [book.LEDGER] + sorted(os.path.join(book.SCORES, n) for n in os.listdir(book.SCORES))]
                    check(all(new.startswith(old) for old, new in zip(before, rows)), f"{at}: an old row changed")
                    before = rows
                    due = max(x for x in w.days if x < day.isoformat())
                    due = max((x for x in w.days if x < due), default=due)
                    alarms += [f"{at}: {x}" for x in papercheck.trend_problems(due, page, SECOND and niches or None) if "STALLED" not in x]
            day += dt.timedelta(1)
        check(not alarms, f"{len(alarms)} false alarms: {alarms[:3]}")
        said = verify(w, page, market._read(book.LEDGER), trends.recorded(book.SCORES), live, skipped)
        broken(page)
    finally:
        for (o, k), v in keep.items():
            setattr(o, k, v)
        shutil.rmtree(tmp)
    return runs, said


def broken(page):
    """The alarm has to notice each kind of trouble."""
    two = SECOND and niches or None
    book = two or trends
    rows, sc = market._read(book.LEDGER), trends.recorded(book.SCORES)
    own = page["held"][0]["topic"]
    new = {"date": LAST, "known_at": "2027-03-31T01:00:00Z", "reason": "x", "score": 1, "stocks": "SAAA"}
    for what, bad in [("bought while owned", dict(new, action="buy", topic=own)), ("sold but not owned", dict(new, action="sell", topic="Nothing")),
                      ("before its day", dict(new, action="sell", topic=own, known_at="2027-03-30T15:00:00Z"))]:
        old = open(book.LEDGER).read()
        market._append(book.LEDGER, trends.COLUMNS, [bad])
        check(any(what in x for x in papercheck.trend_problems(LAST, page, two)), f"the alarm missed: {what}")
        open(book.LEDGER, "w").write(old)
    check(any("STALLED" in x for x in papercheck.trend_problems("2027-04-08", page, two)), "the alarm missed: no scores for days")
    jump = dict(page, lines={"account": [["2027-03-29", 5.0], ["2027-03-30", 40.0]]})
    check(any("in one day" in x for x in papercheck.trend_problems(LAST, jump, two)), "the alarm missed: an impossible jump")
    check(rows and sc, "nothing was recorded")


def truth(w, groups=None):
    """Every topic's true score, from true prices, the way the research did it. groups: topic -> its stocks."""
    groups = groups or w.stock_of
    days = w.days
    lv = {}
    for s in w.stocks:
        v, a, last = 1.0, [], None
        for x in days:
            if w.trades(s, x):
                if last:
                    r = w.bars[s][x]["close"] / w.bars[s][last]["close"]
                    if s in w.div and w.div[s][0] == x and x >= FIRST:
                        r += 0.01 * w.bars[s][days[days.index(x) - 1]]["close"] / w.bars[s][last]["close"]
                    v *= r
                a.append(v)
                last = x
            else:
                a.append(np.nan)
        lv[s] = a
    L = pd.DataFrame(lv, index=days)
    ret = L / L.ffill().shift(1) - 1
    X = pd.DataFrame({t: ret[ss].mean(axis=1) for t, ss in groups.items()}).fillna(0)
    spy = pd.Series([w.bars["SPY"][x]["close"] for x in days], days).pct_change().fillna(0)
    e = np.log1p(X).sub(np.log1p(spy), axis=0)
    c = e.cumsum()
    R, P = np.exp(c), np.exp(np.log1p(X).cumsum())
    q, h = c - c.shift(63), c - c.shift(126)
    z = h / (e.rolling(126, min_periods=100).std() * math.sqrt(126))
    macd = R.ewm(span=60, adjust=False).mean() - R.ewm(span=130, adjust=False).mean()
    ma = lambda k: R.rolling(k).mean()
    ins = [R > ma(100), R > ma(200), q > .05, q > .10, h > .10, z > 1, z > 1.5, h.rank(axis=1, ascending=False, method="min") <= round(len(groups) / 5)]
    outs = [macd < 0, R < ma(200), R < ma(100), None]
    V = pd.DataFrame(0.0, days, X.columns)
    for a in ins:
        for o in outs:
            for t in X.columns:
                on, best, A, r = False, 0, a[t].values, R[t].values
                O = o[t].values if o is not None else None
                for i in range(126, len(days)):
                    if O is not None:
                        on = (on or A[i]) and not O[i]
                    elif on:
                        best = max(best, r[i])
                        if r[i] < best * .85:
                            on = False
                    elif A[i]:
                        on, best = True, r[i]
                    if on:
                        V.iat[i, V.columns.get_loc(t)] += 1 / 32
    S = pd.DataFrame({d: V.iloc[max(126, i - 4):i + 1].mean() for i, d in enumerate(days) if i >= 126}).T
    fits = (P > P.rolling(100).mean()) & (R > ma(50))
    return L.ffill(), X, S, fits, q


def truths(w, scores):
    """The second account's list changes as funds sell stocks, so each day's truth goes by the list of that run."""
    when, seen, cut = {r["date"]: r["known_at"] for r in scores}, {}, {}
    for d, at in when.items():
        g = {t: sorted(ss) for t, ss in w.lists[at].items() if len(ss) >= niches.FEWEST}
        seen.setdefault(json.dumps(g, sort_keys=True), (g, []))[1].append(d)
    L = X = None
    S, fits, q = [pd.DataFrame(np.nan, w.days, sorted(w.stock_of)) for _ in range(3)]
    for g, ds in sorted(seen.values(), key=lambda x: x[1][0]):
        L, X, s1, f1, q1 = truth(w, g)
        for big, one in ((S, s1), (fits, f1.astype(float)), (q, q1)):
            big.loc[ds, list(g)] = one.loc[ds, list(g)]
    return L, X, S, fits == 1, q


def loners(w, scores, S, q, orders):
    """Were the others counted right, and was no loner bought?"""
    bought, wrong, count, loner = {(r["date"], r["topic"]) for r in orders if r["action"] == "buy"}, 0, 0, set()
    for r in scores:
        d, t = r["date"], r["topic"]
        others = [x for x in w.area if w.area[x] == w.area[t] and x != t and not np.isnan(S.at[d, x])]
        up = sum(q.at[d, x] > 0 for x in others)
        close = sum(abs(q.at[d, x]) < .004 for x in others)
        wrong += abs(int(r["others"]) - len(others)) > 1 or abs(int(r["others_up"]) - up) > close + 1
        count += 1
        if len(others) >= 2 and int(r["others_up"]) < .25 * int(r["others"]):
            loner.add((d, t))
    check(wrong <= .01 * count, f"the others were counted wrong {wrong} of {count} times")
    check(not bought & loner, f"loners were bought: {sorted(bought & loner)[:3]}")
    return loner


def verify(w, page, orders, scores, live, skipped):
    L, X, S, fits, q = truths(w, scores) if SECOND else truth(w)
    alone = loners(w, scores, S, q, orders) if SECOND else set()
    days = w.days
    got = defaultdict(dict)
    for r in scores:
        got[r["date"]][r["topic"]] = float(r["score"])
    check(set(live[:-3]) <= set(got) and all(TOPICS - 3 * SECOND <= len(v) <= TOPICS for v in got.values()), f"days without a score: {sorted(set(live[:-3]) - set(got))}")
    off = [abs(v - S.at[d, t]) for d, by in got.items() for t, v in by.items() if not np.isnan(S.at[d, t])]
    check(len(off) > .95 * sum(map(len, got.values())), "many scores for trends that shouldn't have one")
    check(np.mean(off) < 0.01 and np.quantile(off, .99) < 0.10, f"scores differ from the truth: average {np.mean(off):.3f}, 99% within {np.quantile(off, .99):.3f}")

    # the account, by hand: dollars in each spot, with true prices
    def closes_after(at):
        at = dt.datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(ET)
        return next((x for x in days if common.closes_at(dt.date.fromisoformat(x)) - at > dt.timedelta(minutes=30)), None)
    spy = pd.Series([w.bars["SPY"][x]["close"] for x in days], days)
    through = page["through"]
    money, own, sold_on, decided = dict.fromkeys(range(12), 1000.0), {}, {}, defaultdict(list)     # money: idle spots, in SPY. The first idle one is filled first
    for r in orders:
        decided[r["date"]].append(r)
        check(dt.datetime.fromisoformat(r["known_at"].replace("Z", "+00:00")) >= common.closes_at(dt.date.fromisoformat(r["date"])), f"ordered before {r['date']} was over")
    todo = defaultdict(list)
    begin = min((closes_after(r["known_at"]) for r in orders))
    worth = lambda g, x: g[1] * np.mean([L.at[x, s] / L.at[g[0], s] for s in g[2]])
    path, closed, asked = {}, 0, judged_days(scores)
    for i, x in enumerate(days):
        if x > through:
            break
        if x > begin:
            money = {k: m * spy[x] / spy[days[i - 1]] for k, m in money.items()}
        for r in sorted(todo.pop(x, []), key=lambda r: r["action"] != "sell"):
            t = r["topic"]
            if r["action"] == "sell":
                money[own[t][3]] = worth(own[t], x) * .9985
                del own[t]
                sold_on[t] = i
                closed += 1
            else:
                k = min(money)
                own[t] = (x, money.pop(k) * .9985, [w.old.get(s, s) for s in r["stocks"].split()], k)       # by its first ticker
        if x >= begin:
            path[x] = sum(money.values()) + sum(worth(g, x) for g in own.values())
        for r in decided.get(x, []):
            todo[closes_after(r["known_at"])].append(r)
        # was every order right, and was nothing forgotten? (near the line, a tiny price fix can tip it)
        if x in got and (x == max(got) or x in decided or x not in skipped):
            named = {r["topic"]: r for r in decided.get(x, [])}
            waiting = {r["topic"] for rs in todo.values() for r in rs}
            for t, g in own.items():
                gain = worth(g, x) / g[1] - 1
                now = got[x].get(t, 0)
                must = now < .4 - 1e-6 or gain > .315
                may = now < .4 + 1e-6 or gain > .285
                if x in asked:
                    check(not must or t in waiting, f"{x}: {t} should have been sold (score {now}, up {gain:.3f})")
                if t in named and named[t]["action"] == "sell":
                    check(may, f"{x}: {t} was sold for no reason (score {now}, up {gain:.3f})")
            buys = [t for t, r in named.items() if r["action"] == "buy"]
            after = (set(own) | waiting) - {r["topic"] for rs in todo.values() for r in rs if r["action"] == "sell"}
            check(len(after) <= 12, f"{x}: {len(after)} topics")
            many = defaultdict(int)
            for t in after:
                many[w.area[t]] += 1
            check(max(many.values(), default=0) <= 4, f"{x}: too many from one area")
            for t in buys:
                check(got[x][t] >= .6 - 1e-6, f"{x}: bought {t} at a score of {got[x][t]}")
                check(i - sold_on.get(t, -99) >= 5, f"{x}: bought {t} back too soon")
            worst = min((got[x][t] for t in buys), default=0 if len(after) >= 12 else .6)
            if x in asked:
                for t, s in got[x].items():
                    near = S.at[x, t] - s
                    clear = fits.at[x, t] and abs(near) < .1
                    skip = (x, t) in alone or t in own or t in waiting or many[w.area[t]] >= 4 or i - sold_on.get(t, -99) < 5
                    if len(after) < 12 and s >= .6 and clear and not skip:
                        FORGOT.append((x, t, s))
                    elif buys and s > worst + 1e-6 and clear and not skip:
                        FORGOT.append((x, t, s))
    n = sum(len(v) for v in decided.values())
    check(len(FORGOT) <= 0.05 * n, f"{len(FORGOT)} topics forgotten, {FORGOT[:4]}")
    FORGOT.clear()
    line = dict(page["lines"]["account"])
    check(set(line) == set(path), f"days in the account's line: {len(line)}, should be {len(path)}")
    # When the source failed for an owned stock on the very last run, its newest price is a day late: judge the days before.
    lv = trends.levels({s for h in page["held"] for s in h["stocks"]}, niches.HISTORY if SECOND else None)
    late = {h["topic"] for h in page["held"] if any(through not in lv.get(s, {}) and w.trades(w.old.get(s, s), through) for s in h["stocks"])}
    check(len(late) <= 4, f"prices are late for {late}")
    far = max(abs((1 + line[x] / 100) / (path[x] / 12000) - 1) for x in line if x in path and not (late and x == through))
    check(far < 0.004, f"the account is off by up to {far:.2%}")
    true_spy = (spy[through] / spy[begin] - 1) * 100
    check(abs(page["lines"]["spy"][-1][1] - true_spy) < 0.35, f"SPY shows {page['lines']['spy'][-1][1]}, truth {true_spy:.2f}")
    avg = (np.prod(1 + X.loc[begin:through].mean(axis=1).iloc[1:]) - 1) * 100
    check(abs(page["lines"]["topics"][-1][1] - avg) < 0.5, f"average topic shows {page['lines']['topics'][-1][1]}, truth {avg:.2f}")
    check({h["topic"] for h in page["held"]} == set(own) and len(page["closed"]) == closed, "owned topics or closed trades differ")
    for h in page["held"]:
        if h["topic"] in late:
            continue
        true = (worth(own[h["topic"]], through) / own[h["topic"]][1] - 1) * 100
        check(abs(h["ret"] - true) < 1.5 and h["bought"] == own[h["topic"]][0], f"{h['topic']} shows {h['ret']}, truth {true:.2f}")
    full = len([x for x in days if "2026-12-15" <= x < LAST and x != "2027-01-20"])
    check(page["coverage"]["done"] == full and page["coverage"]["missed"] == ["2027-01-20"], f"coverage {page['coverage']}, should be {full}")
    check(closed > 2, f"only {closed} trades closed")
    if SECOND:
        check(len({t for _, t in alone}) > 3, f"only {len(alone)} loners")
        check([x['topic'] for x in page['unscored']][-1:] == ['Tiny'] and len(page['board']) + len(page['unscored']) == TOPICS + 1, 'the page lost a trend')
        said = {x['topic']: (x['area_up'], x['area_all']) for x in page['board']}
        last = {r['topic']: float(r['lead_3mo']) > 0 for r in scores if r['date'] == through}
        check(all(v == (sum(last[u] for u in last if w.area[u] == w.area[t]), sum(w.area[u] == w.area[t] for u in last)) for t, v in said.items()), "the page counts an area's rising trends wrong")
    return (f"{len({t for _, t in alone})} trends were loners, " if SECOND else '') + f"{len(got)} days scored (off by {np.mean(off):.4f} on average), {n} orders, {closed} trades closed, account within {far:.3%} of the truth"


FORGOT = []


def judged_days(scores):
    """Days that were judged as the newest day (others were only filled in later)."""
    by = defaultdict(set)
    for r in scores:
        by[r["known_at"]].add(r["date"])
    return {max(v) for v in by.values()}


if __name__ == "__main__":
    import contextlib
    import io
    wrong = 0
    for seed in [int(x) for x in sys.argv[1:] if x.isdigit()] or [1]:
        with contextlib.redirect_stdout(io.StringIO()):
            n, said = simulate(seed)
        print(f"market {seed}: {n} runs, {said}")
        for x in BAD[:12]:
            print("  PROBLEM", x)
        wrong += len(BAD)
        BAD.clear()
    print("ALL GOOD" if not wrong else f"{wrong} PROBLEMS")
    sys.exit(bool(wrong))
