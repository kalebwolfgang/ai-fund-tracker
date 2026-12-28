"""Stress test for the three-team account, the one being tested. Run:  python tests/stress_votes.py 1 2

A made-up market where every right answer is known, and the tracker's real code (prices, company news, picks,
account, alarms) run on it up to four times a day for 70 trading days while things break: news files that come
days late or never, runs that stop partway or don't happen, SPY or QQQ missing, splits, dividends, halted and
bought-out stocks, companies that change their ticker, stocks every fund sold. Then every pick, every check day
and every dollar is worked out a second time by separate code (pandas and scipy, from the true prices).
Nothing here touches the real data folder.
"""
import contextlib
import csv
import datetime as dt
import io
import lzma
import os
import random
import shutil
import sys
import tempfile
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
from freezegun import freeze_time
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collector import common, company_news, managers, market, papercheck, prices, trends, votes      # noqa: E402
from stress_paper import ET, Answer, Clock, World                      # noqa: E402

BAD = []
STOCKS, EACH = 330, 6
FIRST, LAST = "2026-12-24", "2027-04-08"


def check(ok, what):
    if not ok:
        BAD.append(what)


class Market(World):
    def __init__(self, seed):
        rnd = random.Random(seed + 7)
        drift = {}
        for j in range(STOCKS // EACH):
            by = []
            while len(by) < 520:
                by += [rnd.gauss(0.0003, 0.004)] * rnd.randint(30, 120)
            drift[j] = [x + rnd.gauss(0, 0.012) for x in by]
        names = [f"S{chr(65 + n // 676 % 26)}{chr(65 + n // 26 % 26)}{chr(65 + n % 26)}" for n in range(STOCKS)]
        where = {s: n // EACH for n, s in enumerate(names)}
        super().__init__(seed, STOCKS, dt.date(2025, 9, 2), dt.date(2027, 4, 16), lambda s, i: drift[where[s]][i] if s in where else 0)
        self.long_blank = set(rnd.sample(sorted(self.long_blank), len(self.long_blank) // 2))
        live = [x for x in self.days if FIRST < x < LAST]
        free = [s for s in self.stocks if s not in self.gone and s not in self.split and s not in self.div]
        self.lost = set()
        self.rename = {s: (rnd.choice(live[5:-20]), "R" + s) for s in rnd.sample(free, 14)}
        self.old = {new: s for s, (_, new) in self.rename.items()}
        rest = [s for s in free if s not in self.rename]
        self.dropped = {s: rnd.choice(live[3:-10]) for s in rnd.sample(rest, 14)}     # every fund sold it
        self.thin = set(rnd.sample(rest, 20))                                         # hardly trades
        for s in self.thin:
            for b in self.bars[s].values():
                b["volume"] = 900
        self.twin = dict(zip(*[iter(rnd.sample([s for s in rest if s not in self.dropped and s not in self.thin], 12))] * 2))   # a second share class
        for a, b in self.twin.items():
            for x in self.days:
                self.bars[a][x]["volume"], self.bars[b][x]["volume"] = 5 * 10 ** 7, 5 * 10 ** 5
        self.managers = {s: int(rnd.lognormvariate(4, 1)) for s in self.stocks}
        self.odd = [{s: [round(rnd.gauss(0, 1), 4) for _ in votes.UNUSUAL] for s in self.stocks} for _ in range(3)]       # what managers do: changes twice
        loud = {s: rnd.choice([0, 0, 0, 0, 0.05, 0.2, 1, 4]) for s in self.stocks}
        self.news, day = {}, dt.date(2026, 11, 1)
        while day.isoformat() <= LAST:
            self.news[day.isoformat()] = {s: min(np.random.default_rng([seed, day.toordinal(), n]).poisson(k), 30) for n, (s, k) in enumerate(loud.items()) if k}
            day += dt.timedelta(1)
        self.late = {x: rnd.choice([1, 2, 4, 6, 999]) for x in rnd.sample([d for d in self.news if d > FIRST], 12)}

    def name(self, s):
        """Company name: letters only, unlike any other. The second share class has its twin's."""
        s = {b: a for a, b in self.twin.items()}.get(self.old.get(s, s), self.old.get(s, s))
        return f"q{s.lower()} {s[::-1].lower()} works"

    def news_file(self, d, now):
        x = d.isoformat()
        if x not in self.news or now < dt.datetime.combine(d + dt.timedelta(1 + self.late.get(x, 0)), dt.time(6), ET):
            return d, None, "no file"
        rows = [f"{x}\tcnbc.com\tmarkets|nothing to see here today number {n}\tsome town;a person" for n in range(90)]
        for s, k in self.news[x].items():
            rows += [f"{x}\tcnbc.com\tmarkets|a story about something else {n}\tsome town;{self.name(s)} inc" for n in range(k)]
        rows += [f"{x}\tcnbc.com\tmarkets|{self.name(s)} does something big\t{self.name(s)}" for s in self.stocks[:5]]      # in the headline: not a drop
        return d, rows, ""

    def answer(self, s, now):
        today, base = now.date().isoformat(), self.old.get(s, s)
        if base in self.rename:
            when, new = self.rename[base]
            if (s == base and today >= when) or (s == new and today < when):
                return 404, None
        return self.yahoo(base, now)

    def held(self, today):
        out = {}
        for s in self.stocks:
            if today > self.dropped.get(s, "9") or today > self.gone.get(s, "9"):
                continue
            when, new = self.rename.get(s, ("9", s))
            out[new if today >= when else s] = "ID" + s
        return out


def phase(day):
    return (day >= "2027-02-01") + (day >= "2027-03-10")


def simulate(seed):
    w, rnd, tmp = Market(seed), random.Random(seed + 500), tempfile.mkdtemp()
    data = os.path.join(tmp, "data")
    for x in ("paper", "labels", "market/history", "market/etf", "sec_funds"):
        os.makedirs(os.path.join(data, x))
    keep = {(o, k): getattr(o, k) for o, k in [(common, "ROOT"), (common, "DATA"), (common, "COLLECTED_AT"), (market, "ROOT"), (market, "time"), (market, "stock_list"),
            (market, "GAUGES"), (market.requests, "get"), (prices, "exchanges"), (trends, "HISTORY"), (votes, "LEDGER"), (votes, "SPLITS"), (votes, "STOCKS"), (votes, "HISTORY"),
            (votes, "ENOUGH"), (votes, "TOP"), (company_news, "saved"), (managers, "saved")]}
    common.ROOT, common.DATA, market.ROOT = tmp, data, os.path.join(data, "market")
    votes.SPLITS = os.path.join(data, "paper", "team_money.csv")
    votes.LEDGER, votes.STOCKS = os.path.join(data, "paper", "teams.csv"), os.path.join(data, "labels", "trend_stocks.csv")
    votes.HISTORY = tuple(os.path.join(data, "market", "history", n) for n in ("a.csv.xz", "b.csv.xz"))
    trends.HISTORY, votes.ENOUGH, votes.TOP = votes.HISTORY[0], 150, 120
    folder, saved_news, saved_managers = os.path.join(data, "news"), keep[company_news, "saved"], keep[managers, "saved"]
    company_news.saved = lambda f=folder: saved_news(f)
    managers.saved = lambda p=os.path.join(data, "sec_funds", "managers.csv"): saved_managers(p)
    market.GAUGES = {"SPY": "", "QQQ": ""}
    with open(os.path.join(tmp, "funds.csv"), "w") as f:
        f.write("ticker\nFAA\n")
    with open(os.path.join(data, "labels", "topics.csv"), "w") as f:
        f.write("area,topic,description,main,related,foreign\n")
    with open(os.path.join(data, "labels", "company_names.csv"), "w") as f:
        f.write("name,tickers,in_headline,inside\n" + "".join(f"{w.name(s)},{s},0,yes\n" for n, s in enumerate(w.stocks) if s not in w.twin.values() and n % 9))      # the others are found by name

    def list_today(held):
        with open(votes.STOCKS, "w", newline="") as f:
            csv.writer(f).writerows([["area", "trend", "ticker", "name", "on_the_list_since", "also_fits", "id", "us_ticker"]]
                                    + [["Area", "Trend", s, w.name(s).title() + " Inc", "", "", k, s] for s, k in sorted(held.items())])
        with open(os.path.join(data, "sec_funds", "managers.csv"), "w") as f:
            f.write(",".join(managers.COLUMNS) + "\n" + "".join(",".join(map(str, [s, w.managers[s], *w.odd[phase(day.isoformat())][s], "2027-01"])) + "\n" for s in w.stocks))        # under the first ticker, like the real file
    half = set(rnd.sample(sorted(w.stocks), len(w.stocks) // 4))
    for path, mine in ((votes.HISTORY[0], [s for s in w.stocks if s not in half]), (votes.HISTORY[1], sorted(half))):
        with lzma.open(path, "wt", newline="") as f:
            f.write("date,symbol,open,high,low,close,volume,dividend\n")
            for s in mine:
                for x in w.days:
                    if x <= "2026-12-23" and w.trades(s, x):
                        f.write(f"{x},{s},,,,{w.bars[s][x]['close'] * w.split.get(s, (0, 1))[1]},{w.bars[s][x]['volume']},\n")
    with open(os.path.join(data, "market", "etf", "2026.csv"), "w") as f:
        f.write(",".join(market.ETF_COLUMNS) + "\n" + "".join(f"{x},{s},,,,{w.bars[s][x]['close']},1,\n" for x in w.days if x <= "2026-12-22" for s in ("SPY", "QQQ")))
    trouble = {"p": 0, "no": set()}

    def get(url, **_):
        s = url.split("/chart/")[1].split("?")[0]
        if s in trouble["no"] or rnd.random() < trouble["p"]:
            return Answer(502, None)
        return Answer(*w.answer(s, dt.datetime.now(ET)))
    market.requests.get, clock = get, Clock()
    market.time = clock
    page, before, runs, alarms, news_in, lists = None, ["", ""], 0, [], {}, {}
    live = [x for x in w.days if FIRST <= x <= LAST]
    first_skip = rnd.randint(12, 40)
    skipped = set(rnd.sample(live[4:-6], 3)) | set(live[first_skip:first_skip + 3])        # and once three days in a row
    try:
        day = dt.date(2026, 12, 24)
        while day.isoformat() <= LAST:
            times = [] if day.isoformat() in skipped else [t for t in [(3, 30), (8, 1), (14, 5), (20, 1)] if rnd.random() > 0.2]
            for h, m in times:
                at = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=ET)
                with freeze_time(at.astimezone(dt.timezone.utc)):
                    runs += 1
                    trouble["no"] = rnd.choice([{"QQQ"}, {"SPY"}]) if rnd.random() < 0.12 else set()
                    trouble["p"] = rnd.choice([0, 0.01, 0.03, 0.3 if rnd.random() < 0.15 else 0])
                    common.COLLECTED_AT = at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                    held = w.held(day.isoformat())
                    market.stock_list = lambda: {s: (k, {}) for s, k in held.items()}
                    notes = market.Notes()
                    clock.t = 0.0
                    market.funds_and_gauges(notes)
                    clock.t = 0.0
                    market.stocks(notes, market.STOCK_SECONDS)
                    notes.save()
                    list_today(held)
                    lists[common.COLLECTED_AT] = {w.old.get(s, s) for s in held}
                    if rnd.random() > 0.1:                                                  # now and then the news step fails
                        company_news.run(day, lambda d: w.news_file(d, at), folder, os.path.join(data, "labels"))
                    news_in[common.COLLECTED_AT] = set(company_news.saved())
                    page = votes.build()
                    now = [open(p, newline="").read() if os.path.exists(p) else "" for p in (votes.LEDGER, votes.SPLITS)]
                    check(all(a.startswith(b) for a, b in zip(now, before)), f"{at}: an old row changed")
                    before = now
                    due = max(x for x in w.days if x < day.isoformat())
                    due = max((x for x in w.days if x < due), default=due)
                    alarms += [f"{at}: {x}" for x in papercheck.vote_problems(due, page) if not skipped & set(w.days[w.days.index(due) - 6:w.days.index(due) + 3])]
            day += dt.timedelta(1)
        check(not alarms, f"{len(alarms)} false alarms: {alarms[:3]}")
        said = verify(w, page, market._read(votes.LEDGER), market._read(votes.SPLITS), news_in, lists, skipped)
        broken(page)
    finally:
        for (o, k), v in keep.items():
            setattr(o, k, v)
        shutil.rmtree(tmp)
    return runs, said


def broken(page):
    """Every alarm must go off when its trouble is really there."""
    old, last = open(votes.LEDGER, newline="").read(), market._read(votes.LEDGER)[-1]
    for bad, word in ((dict(last), "twice"), (dict(last, date="2027-04-08", known_at="2027-04-08T15:00:00Z"), "before that day"),
                      (dict(last, date="2027-04-09", stocks=last["stocks"] + " " + " ".join(f"X{n}" for n in range(40))), "can't be right"),
                      (dict(last, date="2027-04-09", team="fame" if last["team"] != "fame" else "strength"), "can't be right"), (dict(last, date="2027-04-09", stocks=""), "can't be right")):
        market._append(votes.LEDGER, votes.COLUMNS, [bad])
        check(any(word in x for x in papercheck.vote_problems("2027-04-08", page)), f"no alarm: {word}")
        open(votes.LEDGER, "w", newline="").write(old)
    check(any("STALLED, version" in x for x in papercheck.vote_problems("2027-07-08", page)), "no alarm when it stalls")
    check(any("STALLED, the money" in x for x in papercheck.vote_problems("2027-07-08", page)), "no alarm when the money isn't split")
    old = open(votes.SPLITS, newline="").read()
    market._append(votes.SPLITS, votes.SPLIT_COLUMNS, [{"date": "2027-04-09", "known_at": "2027-04-09T23:00:00Z", "strength": 0.5, "fame": 0.6, "managers": 0.2}])
    check(any("money split" in x for x in papercheck.vote_problems("2027-04-08", page)), "no alarm for a wrong split")
    open(votes.SPLITS, "w", newline="").write(old)
    check(any("company news" in x for x in papercheck.vote_problems("2027-04-30", page)), "no alarm when the news stops")
    check(any("manager reports" in x for x in papercheck.vote_problems("2027-10-08", page)), "no alarm for old manager counts")
    jump = dict(page, lines={"account": [["2027-01-04", 1.0], ["2027-01-05", 30.0]]})
    check(any("in one day" in x for x in papercheck.vote_problems("2027-04-08", jump)), "no alarm for a jump")


# ---------------------------------------------------------------- the same thing again, from the true prices
def verify(w, page, rows, splits, news_in, lists, skipped):
    days = [d for d in w.days if d <= page["through"]]
    level = {}
    for s in w.stocks + ["SPY", "QQQ"]:
        got = pd.Series({d: w.bars[s][d]["close"] for d in days if w.trades(s, d)}).reindex(days).ffill()
        if s in w.div and w.div[s][0] in days and w.trades(s, w.div[s][0]):
            i = days.index(w.div[s][0])
            got.iloc[i:] *= 1 + 0.01 * w.bars[s][days[i - 1]]["close"] / w.bars[s][days[i]]["close"]
        level[s] = got
    P = pd.DataFrame(level)
    ret = P.pct_change().fillna(0)
    spy = ret["SPY"]
    S = w.stocks
    rel = np.log1p(ret[S]).sub(np.log1p(spy), axis=0)
    raw = pd.DataFrame({s: [w.bars[s][d]["close"] * (w.split[s][1] if s in w.split and d < w.split[s][0] else 1) if w.trades(s, d) else np.nan for d in days] for s in S}, index=days)
    dollars = raw * pd.DataFrame({s: [w.bars[s][d]["volume"] for d in days] for s in S}, index=days)
    usual = dollars.fillna(0).rolling(60).median().shift(1)
    lp = np.log(P[S])
    parts = {"y": rel.rolling(210).sum().shift(21), "h": rel.rolling(126).sum(), "a": lp - lp.rolling(200).mean()}      # 231 days ending 21 days ago
    parts["y"] = rel.rolling(231).sum().shift(21)
    lead = {b: a for a, b in w.twin.items()}
    cache = {}

    def scores(d, known, team):
        k = (d, known, team)
        if k not in cache:
            i = days.index(d)
            ok = pd.Series([s in lists[known] and s not in lead and raw[s].iloc[i - 2:i + 1].ffill().iloc[-1] > 5 and usual[s].iloc[i] > 5e6 for s in S], S)
            seen = [x for x in w.news if days[i - 21] < x <= d and x in news_in[known]]
            n = pd.Series({s: sum(w.news[x].get(s, 0) + w.news[x].get(w.twin.get(s), 0) for x in seen) for s in S}, dtype=float)     # both share classes have one name
            r = lambda v: v[ok].rank(pct=True) - .5
            wide = (r(pd.Series(w.managers, dtype=float).reindex(S)) >= -.1).reindex(S, fill_value=False)
            if team == "managers":
                odd = pd.DataFrame(w.odd[phase(dt.datetime.fromisoformat(known.replace("Z", "+00:00")).astimezone(ET).date().isoformat())], index=votes.UNUSUAL).T.reindex(S)
                q = (odd[wide].rank(pct=True) - .5).sum(axis=1).reindex(S)
            else:
                strong = r(parts["y"].loc[d]) + r(parts["h"].loc[d]) + r(parts["a"].loc[d])
                q = r(n) + strong / 1e4 if team == "fame" else strong / 3 + r(n) / 2
            q = q.reindex(S).where(wide, -9)[ok].rank(pct=True)
            top = q.sort_values(ascending=False, kind="stable").index[:120]
            x = rel[top].iloc[i - 251:i + 1]
            c = np.sqrt(np.clip((1 - np.corrcoef(x.values.T)) / 2, 0, 1))
            np.fill_diagonal(c, 0)
            cache[k] = q, dict(zip(top, fcluster(linkage(squareform((c + c.T) / 2, checks=False), "ward"), 15, "maxclust"))), i
        return cache[k]
    base = lambda text: [w.old.get(s, s) for s in text.split()]
    same, off, mine, dates = [], [], defaultdict(list), defaultdict(list)
    for r in rows:
        v = votes.BY_KEY[r["version"]]
        q, g, i = scores(r["date"], r["known_at"], r["team"])
        n, picks = Counter(), []
        for s in [s for s in q.sort_values(ascending=False, kind="stable").index if s in mine[r["version"]] and q[s] >= v["keep"]] + \
                 [s for s in q.sort_values(ascending=False, kind="stable").index[:120] if q[s] >= .85]:
            if s in picks or (len(picks) >= v["stocks"] and q[s] >= .85 and s not in mine[r["version"]]):
                continue
            if n[g.get(s, s)] < v["group"]:
                n[g.get(s, s)] += 1
                picks.append(s)
        real = base(r["stocks"])
        same.append(len(set(picks) & set(real)) / max(len(set(picks) | set(real)), 1))
        check(len(real) <= v["stocks"] and len(set(real)) == len(real), f"{r['version']} {r['date']}: {len(real)} stocks")
        mine[r["version"]] = real
        dates[r["version"]].append(r["date"])
    check(np.mean(same) > .97 and np.mean(np.array(same) < .8) < .02, f"picks differ: {np.mean(same):.3f} the same on average, worst {min(same):.2f}")
    # the money split: calmer teams get more
    for sp in splits:
        i, want = days.index(sp["date"]), {}
        for k in votes.TEAMS:
            plan = {r["version"]: base(r["stocks"]) for r in rows if r["team"] == k and r["date"] <= sp["date"]}
            mean = sum(ret[p].iloc[i - 125:i + 1].mean(axis=1) for p in plan.values()) / len(plan)
            want[k] = 1 / (mean - spy.iloc[i - 125:i + 1]).std(ddof=0)
        off.append(max(abs(want[k] / sum(want.values()) - float(sp[k])) for k in want))
    check(max(off) < .02, f"the money split is off by {max(off):.3f}")
    n_ = len(days[days.index(rows[0]["date"]):]) - 1
    check(len(splits) in (n_ // 63 + 1, n_ // 63 + (n_ % 63 > 4)), f"{len(splits)} splits in {n_} days")
    # every check happened, once, and on time unless the news was late or nothing ran
    begin = rows[0]["date"]
    ahead = days[days.index(begin):]
    slow = 0
    for v in votes.VERSIONS:
        plan = [0] + list(range(v["first"], len(ahead), v["every"]))
        got = [ahead.index(d) for d in dates[v["key"]]]
        if plan[-1] not in got and plan[-1] > len(ahead) - 5:
            plan = plan[:len(got)]
        check(len(plan) == len(got), f"{v['key']}: checks on {got}, planned {plan}")
        for a, b in zip(plan, got):
            slow += b > a
            check(0 <= b - a <= 6, f"{v['key']}: planned on day {a}, done on day {b}")
    # the account, dollar by dollar
    def filled(at):
        t = dt.datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(ET)
        for d in days:
            end = common.closes_at(dt.date.fromisoformat(d)).astimezone(ET)
            if t < end - dt.timedelta(minutes=30):
                return d
    own = {v["key"]: {"SPY": 12000 / 72} for v in votes.VERSIONS}
    todo, money = defaultdict(list), defaultdict(list)
    for r in splits:
        money[filled(r["known_at"])].append(r)
    for r in rows:
        todo[filled(r["known_at"])].append(r)
    path, start = {}, min(d for d in todo if d)
    for i, d in enumerate(days):
        if d < start:
            continue
        if d > start:
            for p in own.values():
                for s in p:
                    p[s] *= 1 + ret[s].iloc[i]
        for r in todo.get(d, []):
            p, x = own[r["version"]], 1.0
            tot, real = sum(p.values()), base(r["stocks"])
            new = {s: tot * x / len(real) for s in real}
            new["SPY"] = tot * (1 - x)
            fresh = d == start
            cost = .0015 * (tot if fresh else sum(abs(new.get(s, 0) - p.get(s, 0)) for s in set(new) | set(p))) / tot
            own[r["version"]] = {s: a * (1 - cost) for s, a in new.items()}
        for r in money.get(d, []):
            had = {k: sum(sum(p.values()) for v, p in own.items() if v.startswith(k)) for k in votes.TEAMS}
            tot = sum(had.values())
            cost = .0015 * sum(abs(tot * float(r[k]) - had[k]) for k in had) / tot
            for v, p in own.items():
                k = v.split()[0]
                own[v] = {s: a * tot * float(r[k]) / had[k] * (1 - cost) for s, a in p.items()}
        path[d] = sum(sum(p.values()) for p in own.values())
    line = dict(page["lines"]["account"])
    check(set(line) == set(path), f"the line has {len(line)} days, should have {len(path)}")
    far = max(abs((1 + line[d] / 100) / (path[d] / 12000) - 1) for d in path if d in line and d != days[-1])
    check(far < .003, f"the account is off by up to {far:.3%}")
    votes_now = Counter(s for p in own.values() for s in p if s != "SPY")
    if not todo.get(None):
        check({w.old.get(h["ticker"], h["ticker"]): sum(h["votes"].values()) for h in page["held"]} == dict(votes_now), "the page's votes are wrong")
    check(abs(sum(h["share"] for h in page["held"]) + page["in_spy"] - 100) < .5, "the shares don't add up")
    renamed = sum(1 for r in rows for s in r["stocks"].split() if s in w.old)
    check(renamed > 0, "no company that changed its ticker was ever picked")
    check(not any(s in w.gone and w.gone[s] < r["date"] and days.index(r["date"]) - days.index(w.gone[s]) > 3 for r in rows for s in base(r["stocks"])), "bought a stock that stopped trading")
    return f"{len(rows)} checks ({slow} late), picks {np.mean(same):.1%} the same (worst {min(same):.0%}), {len(splits)} money splits right, account within {far:.3%} of the truth, made {line[days[-1]]}%"


if __name__ == "__main__":
    for seed in [int(x) for x in sys.argv[1:]] or [1]:
        with contextlib.redirect_stdout(io.StringIO()):               # the collectors' own chatter
            runs, said = simulate(seed)
        print(f"market {seed}: {runs} runs, {said}", flush=True)
        for b in BAD[:20]:
            print("  WRONG:", b)
        if BAD:
            sys.exit(1)
    print("The three-team account passed.")
