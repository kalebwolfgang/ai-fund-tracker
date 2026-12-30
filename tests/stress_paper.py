"""Stress test for the paper-trading baskets. Run with:  python tests/stress_paper.py 1 2 3   (each number is a different market, about 3 minutes each)

Makes up a market where every right answer is known, then runs the tracker's real code on it
(download, save, pick, record, score) four times a day for 45 trading days, Dec 24, 2026 to Mar 2, 2027,
while things break: runs that stop partway, sites that time out, missing QQQ prices, splits,
dividends, impossible prices, halted and bought-out stocks, skipped days, late runs, half days and
holidays. At the end every pick, every buy date and every score is worked out a second time by
separate code and compared. Nothing here touches the real data folder.
"""
import csv
import datetime as dt
import os
import random
import shutil
import statistics
import sys
import tempfile
from collections import defaultdict
from zoneinfo import ZoneInfo

import requests
from freezegun import freeze_time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collector import baskets, common, dips, market, papercheck, paused, prices      # noqa: E402

ET = ZoneInfo("America/New_York")
paused.OFF.clear()          # paused for real, but it must still work the day it is switched back on
BAD, ALL = [], []


def check(ok, what):
    if not ok:
        BAD.append(what)


class World:
    """True daily prices. Days are real New York trading days."""

    def __init__(self, seed, stocks=1300, first=dt.date(2026, 11, 16), last=dt.date(2027, 3, 12), push=lambda s, i: 0):
        self.rnd = rnd = random.Random(seed)
        d, self.days = first, []
        while d <= last:
            if common.is_trading_day(d):
                self.days.append(d.isoformat())
            d += dt.timedelta(1)
        self.stocks = [f"S{chr(65 + n // 676 % 26)}{chr(65 + n // 26 % 26)}{chr(65 + n % 26)}" for n in range(stocks)]
        self.etfs = [f"F{chr(65 + n // 26)}{chr(65 + n % 26)}" for n in range(60)]
        self.split, self.div, self.gone, self.halt, self.junk, self.lost = {}, {}, {}, set(), set(), set()
        self.long_blank = {x for x in self.days if rnd.random() < 0.4}
        self.no_summary = {x for x in self.days if rnd.random() < 0.15}
        self.bars = {}
        for s in ["SPY", "QQQ", "^VIX"] + self.etfs + self.stocks:
            p, by = rnd.uniform(15, 400), {}
            for i, x in enumerate(self.days):
                wide = 0.012 if s in ("SPY", "QQQ") else 0.028
                o = p * (1 + rnd.gauss(0, wide * 0.8))                # it opens away from the last close
                p = o * (1 + rnd.gauss(0.0005, wide * 0.6) + push(s, i))
                by[x] = {"open": o, "high": max(o, p) * (1 + abs(rnd.gauss(0, 0.008))), "low": min(o, p) * (1 - abs(rnd.gauss(0, 0.008))),
                         "close": p, "volume": rnd.randint(10 ** 5, 10 ** 7)}
            self.bars[s] = by
        live = [x for x in self.days if x >= "2026-12-24"]
        for s in rnd.sample(self.stocks, 40):
            self.split[s] = (rnd.choice(live[1:-10]), rnd.choice([2, 3, 4, 1.5, 10, 0.1, 0.05]))
        for s in rnd.sample(self.stocks + self.etfs, 200):
            self.div[s] = (rnd.choice(live), 0.01)
        for s in rnd.sample([s for s in self.stocks if s not in self.split], 25):
            self.gone[s] = rnd.choice(live[3:-14])                    # last day it traded
        for s in rnd.sample(self.stocks, 30):
            self.halt.add((s, rnd.choice(live)))
        for s in rnd.sample(self.stocks, 60):
            self.junk.add((s, rnd.choice(live)))
        for s in rnd.sample(self.stocks, 30):
            self.lost.add((s, rnd.choice(live)))                      # the source says "not found" that day

    def blank(self, x, now):
        """From 8pm the source blanks the day that just ended: until the night, or for 24 hours."""
        end = dt.datetime.combine(dt.date.fromisoformat(x), dt.time(20), ET)
        return end <= now < end + dt.timedelta(hours=24 if x in self.long_blank else 7)

    def trades(self, s, d):
        return d <= self.gone.get(s, "9") and (s, d) not in self.halt

    def total(self, s, a, b):
        """True return from close a to close b with dividends, counting a stopped stock at its last price."""
        def last(d):
            return max(x for x in self.days if x <= d and self.trades(s, x))
        r = self.bars[s][last(b)]["close"] / self.bars[s][last(a)]["close"]
        if s in self.div and last(a) < self.div[s][0] <= last(b) and self.trades(s, self.div[s][0]):
            x = self.days.index(self.div[s][0])
            r *= 1 + 0.01 * self.bars[s][self.days[x - 1]]["close"] / self.bars[s][self.days[x]]["close"]
        return r - 1

    def yahoo(self, s, now):
        """What the price source would answer at this moment, the way Yahoo does it."""
        today = now.date().isoformat()
        if self.gone.get(s, "9") < today and self.rnd.random() < 0.7 or (s, today) in self.lost:
            return 404, None
        when, k = self.split.get(s, ("9", 1))
        # The made-up prices are the split-adjusted ones; before the split the source shows them unadjusted.
        scale = k if today < when else 1
        rows = [x for x in self.days if x <= today and self.trades(s, x)][-22:]
        q = defaultdict(list)
        ts = []
        for x in rows:
            y = dt.date.fromisoformat(x)
            ts.append(int(dt.datetime(y.year, y.month, y.day, 9, 30, tzinfo=ET).timestamp()))
            b = dict(self.bars[s][x])
            if (s, x) in self.junk:
                b["high"], b["low"] = self.rnd.choice([(None, None), (0, 0), (b["low"] * 0.5, b["high"] * 2)])
            if self.blank(x, now):
                b["close"] = None                                     # as seen Dec 22 to 24, 2026
            elif x == today and now.hour < 16:
                b["close"] *= 1.1                                     # an unfinished day must never be saved
            for f, v in b.items():
                q[f].append(v if f == "volume" or v is None else v * scale)
        ev = {}
        if s in self.div and self.div[s][0] in rows:
            x = self.days.index(self.div[s][0])
            ev["dividends"] = {"0": {"date": ts[rows.index(self.div[s][0])], "amount": 0.01 * self.bars[s][self.days[x - 1]]["close"] * scale}}
        if when in rows:
            ev["splits"] = {"0": {"date": ts[rows.index(when)], "numerator": k, "denominator": 1}}
        off = int(now.utcoffset().total_seconds())
        meta = {"gmtoffset": off, "currency": "USD", "exchangeTimezoneName": "America/New_York"}
        begun = [x for x in rows if x < today or (now.hour, now.minute) >= (9, 30)]
        if begun and begun[-1] not in self.no_summary:
            y, b = dt.date.fromisoformat(begun[-1]), self.bars[s][begun[-1]]
            wrong = 1.01 if self.rnd.random() < 0.01 else 1           # now and then the early number is corrected later
            meta.update(regularMarketTime=int(common.closes_at(y).timestamp()), regularMarketPrice=b["close"] * scale * wrong,
                        regularMarketDayHigh=b["high"] * scale, regularMarketDayLow=b["low"] * scale, regularMarketVolume=b["volume"])
        return 200, {"chart": {"result": [{"meta": meta, "timestamp": ts, "events": ev,
                                           "indicators": {"quote": [dict(q)]}}]}}


class Answer:
    def __init__(self, code, js):
        self.status_code, self.js = code, js

    def json(self):
        return self.js

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code), response=self)


class Clock:
    """Stands in for the time module: every request costs 0.45 seconds, so a run really runs out of time."""
    t = 0.0

    def time(self):
        return self.t

    def sleep(self, s):
        self.t += 0.45


class Builds:
    """Just enough of collector/buildup.py: who holds what."""

    def __init__(self, w):
        rnd = random.Random(1)
        self.managers = [f"M{n:02d}" for n in range(24)]
        self.funds = {f: {"company": f"Company {n % 14}", "theme": f"T{n % 4}"} for n, f in enumerate(self.managers)}
        self.area_of = {"ID" + s: f"T{n % 9}" for n, s in enumerate(w.stocks)}
        self.hold = {f: {"ID" + s: rnd.uniform(0.2, 3) for s in rnd.sample(w.stocks[:700], 90)} for f in self.managers}
        self.dates = {f: w.days for f in self.managers}

    def held(self, f, d):
        return self.hold[f]


def simulate(seed, run_seconds=None):
    w = World(seed)
    b = Builds(w)
    rnd = random.Random(seed + 100)
    tmp = tempfile.mkdtemp()
    os.makedirs(os.path.join(tmp, "data", "paper"))
    keep = (common.ROOT, common.DATA, market.ROOT, baskets.LEDGER, market.requests.get, market.time, market.stock_list, prices.exchanges, common.COLLECTED_AT)
    common.ROOT, common.DATA = tmp, os.path.join(tmp, "data")
    market.ROOT, baskets.LEDGER = os.path.join(tmp, "data", "market"), os.path.join(tmp, "data", "paper", "baskets.csv")
    with open(os.path.join(tmp, "funds.csv"), "w") as f:
        f.write("ticker\n" + "\n".join(w.etfs))
    funds = {e: {"theme": f"T{n % 6}", "company": "x"} for n, e in enumerate(w.etfs)}
    symbol = {"ID" + s: s for s in w.stocks}
    market.stock_list = lambda: {s: ("ID" + s, {}) for s in w.stocks}
    baskets.PAGE_ROWS = 10 ** 6
    market.GAUGES = {"SPY": "", "QQQ": "", "^VIX": ""}
    clock = market.time = Clock()
    trouble = {"p": 0.02, "no": set()}

    def get(url, **_):
        s = url.split("/chart/")[1].split("?")[0]
        if s in trouble["no"] or rnd.random() < trouble["p"]:
            if rnd.random() < 0.5:
                raise requests.Timeout()
            return Answer(502, None)
        return Answer(*w.yahoo(s, dt.datetime.now(ET)))
    market.requests.get = get
    page, seen_rows, runs = None, [], 0
    live = [x for x in w.days if "2026-12-24" <= x <= "2027-03-02"]
    skipped = set(rnd.sample(live[5:-10], 3))                      # whole days when nothing ran
    try:
        start, end = dt.date(2026, 12, 23), dt.date(2027, 3, 3)
        for n in range((end - start).days):
            day = start + dt.timedelta(n)
            if day.isoformat() in skipped:
                continue
            # When GitHub really runs it: its own schedule hours late, the Chrome add-on's file at 8.
            times = [t for t in [(3, 30), (8, 1), (14, 5), (20, 1)] if rnd.random() > 0.15]
            if rnd.random() < 0.2 and times:
                times[-1] = rnd.choice([(12, 29), (12, 31), (14, 0), (15, 29), (15, 31), (15, 59), (16, 30), (17, 59), (18, 30)])
            for h, m in times:
                at = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=ET)
                with freeze_time(at.astimezone(dt.timezone.utc)):
                    runs += 1
                    trouble["no"] = {"QQQ"} if rnd.random() < 0.1 else {"SPY"} if rnd.random() < 0.05 else set()
                    trouble["p"] = rnd.choice([0, 0.01, 0.03, 0.3 if rnd.random() < 0.1 else 0])
                    common.COLLECTED_AT = at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                    clock.t = 0.0
                    notes = market.Notes()
                    market.funds_and_gauges(notes)
                    clock.t = 0.0
                    market.stocks(notes, run_seconds or rnd.choice([market.STOCK_SECONDS, 300]))      # some runs get cut short
                    notes.save()
                    # what the funds' own files say: prices as they were that day, before any split news
                    slim = {}
                    for f in b.managers[:3]:
                        slim[f] = {}
                        for x in [x for x in w.days if x < day.isoformat()][-12:]:
                            slim[f][x] = {"ID" + s: {"shares": 1, "value": w.bars[s][x]["close"] * (w.split[s][1] if s in w.split and x < w.split[s][0] else 1)}
                                          for s in w.stocks if w.trades(s, x)}
                    px, traded = dips.load_prices(slim, {"ID" + s: {"US"} for s in w.stocks}, symbol)
                    page = baskets.build(px, traded, b, funds, {}, symbol)
                    rows = list(csv.DictReader(open(baskets.LEDGER, newline="")))
                    check(rows[:len(seen_rows)] == seen_rows, f"{at}: an old ledger row changed")
                    seen_rows = rows
        verify(w, b, page, seen_rows, live, skipped)
    finally:
        (common.ROOT, common.DATA, market.ROOT, baskets.LEDGER, market.requests.get, market.time, market.stock_list, prices.exchanges, common.COLLECTED_AT) = keep
        shutil.rmtree(tmp)
    return runs, seen_rows, page


def true_picks(w, b, d):
    """quiet_buying worked out from the true prices, written separately from the live code."""
    i = w.days.index(d)
    span, before = w.days[i - 4:i + 1], w.days[i - 5]
    owners = defaultdict(set)
    for f in b.managers:
        for k in b.hold[f]:
            owners[k[2:]].add(b.funds[f]["company"])
    rows = []
    for s, who in owners.items():
        if len(who) < 2 or any(not w.trades(s, x) or (s, x) in w.junk for x in span) or not w.trades(s, before):
            continue
        near = sum((w.bars[s][x]["close"] - w.bars[s][x]["low"]) / (w.bars[s][x]["high"] - w.bars[s][x]["low"]) for x in span) / 5
        rows.append((s, w.bars[s][d]["close"] / w.bars[s][before]["close"], near))
    n = len(rows)
    weak = {s for s, _, _ in sorted(rows, key=lambda r: r[1])[:int(n * 0.3)]}
    high = {s for s, _, _ in sorted(rows, key=lambda r: r[2])[-(n - round(n * 0.6) + 1):]}
    return weak & high


def verify(w, b, page, rows, live, skipped):
    keys = [(r["rule"], r["date"]) for r in rows]
    check(len(keys) == len(set(keys)), "the same rule and day was recorded twice")
    trades = {}
    for r in (r for r in rows if r["symbols"]):
        at = dt.datetime.fromisoformat(r["known_at"].replace("Z", "+00:00")).astimezone(ET)
        check(at >= common.closes_at(dt.date.fromisoformat(r["date"])), f"{r['rule']} {r['date']}: recorded before that day was over")
        # the first close at least 30 minutes after the data was in
        buy = next((x for x in w.days if common.closes_at(dt.date.fromisoformat(x)) - at > dt.timedelta(minutes=30)), None)
        trades[(r["rule"], r["date"])] = (r, buy)
    qb = {d: r for (rule, d), (r, _) in trades.items() if rule == "quiet_buying"}
    asked = {r["date"] for r in rows if r["rule"] == "quiet_buying"}
    ran = [d for d in live if d not in skipped]
    check(len(asked & set(ran)) >= len(ran) * 0.8, f"quiet_buying judged only {len(asked & set(ran))} of {len(ran)} days")
    same = [len(true_picks(w, b, d) & set(r["symbols"].split("|"))) / max(len(true_picks(w, b, d)), int(r["count"])) for d, r in qb.items()]
    check(min(same) >= 0.75 and statistics.mean(same) >= 0.93, f"picks differ from the true ones: lowest {min(same):.2f}, average {statistics.mean(same):.2f}")
    alarms = papercheck.problems(live[-2], page)
    check(not [a for a in alarms if "PRICES" not in a and "TRENDS" not in a and "ACCOUNT" not in a and not a.startswith(("K7", "K8"))], f"false alarm: {alarms[:3]}")
    scored = 0
    for t in page["trades"]:
        r, buy = trades[(t["rule"], t["date"])]
        if t["status"] != "done":
            continue
        end = w.days[w.days.index(buy) + 5]
        check((t["buy"], t["sell"]) == (buy, end), f"{t['rule']} {t['date']}: bought {t['buy']} sold {t['sell']}, should be {buy} {end}")
        # a stock that was halted or gone on the buy day couldn't be bought
        true = 100 * statistics.mean(w.total(s, buy, end) for s in t["symbols"] if w.trades(s, buy))
        lead = true - 100 * w.total("SPY", buy, end)
        check(abs(t["ret"] - true) < 0.35, f"{t['rule']} {t['date']}: scored {t['ret']}, truth {true:.2f}")
        check(abs(t["spy"] - lead) < 0.35, f"{t['rule']} {t['date']}: against SPY {t['spy']}, truth {lead:.2f}")
        scored += 1
    old = [t for t in page["trades"] if t["status"] != "done" and trades[(t["rule"], t["date"])][1] and trades[(t["rule"], t["date"])][1] < live[-18]]
    check(not old, f"never finished: {[(t['rule'], t['date'], t['status']) for t in old][:5]}")
    check(scored > 150, f"only {scored} trades scored")
    print(f"    quiet_buying judged {len(asked & set(ran))} of {len(ran)} days, bought {len(qb)} times, picks matching the truth {statistics.mean(same):.1%}, trades scored and checked {scored}")


if __name__ == "__main__":
    import contextlib
    import io
    for seed in [int(x) for x in sys.argv[1:]] or [1]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            n, rows, page = simulate(seed)
        while BAD:
            ALL.append(f"market {seed}: {BAD.pop(0)}")
        print(f"market {seed}: {n} runs, {len(rows)} baskets" + "\n" + out.getvalue().strip().splitlines()[-1])
    for x in ALL[:40]:
        print("PROBLEM", x)
    print("ALL GOOD" if not ALL else f"{len(ALL)} PROBLEMS")
    sys.exit(bool(ALL))
