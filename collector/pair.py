"""A second pretend account next to the one being tested (collector/votes.py, which it doesn't touch): two teams side by side. Started Dec 28, 2026. Plain Python, no AI, no real money.

TWO TEAMS, half the money each, among the 1,000 biggest US stocks that tracked funds own:
  climb      already climbing: how far it beat SPY over a year (skipping the last month) and over 6 months, and how far it is above its own 200-day average. No news in it.
  research   spends the most on research for what the whole company costs: research of the newest four quarters / (shares x price)
Each owns its 30 best in equal parts. A stock stays while it is among the team's best 90. Each team is three small accounts that all buy on the first day and then check every 21 trading days, a week apart.
Every 63 trading days the two halves are made equal again. Decided from one day's closes, filled at the first close after the tracker had them, at 0.15% of all that is traded. No stock to buy: the money sits in SPY.

WHY. Of all that was tried on 2012 to 2026 (research/README.md) this did best: 7.2 points a year ahead of SPY, ahead in 12 of 15 years, score 2.4. But those years were searched many times, so some of that is luck. What counts is what happens from here.
In the test the 1,000 biggest came from every US company; here only from those that tracked funds own and whose number of shares is known.

  data/paper/pair.csv              one row per small account and check, never changed afterwards
  data/labels/company_size.csv     shares and research spending from SEC reports, made by research/spend_list.py about every three months. Older than 8 months: it stops deciding and says so
"""
import csv
import datetime as dt
import os
from collections import defaultdict

import numpy as np

from collector import common, market, prices, votes
from collector.health import trading_days

LEDGER = os.path.join(common.DATA, "paper", "pair.csv")
SIZE = os.path.join(common.DATA, "labels", "company_size.csv")
COLUMNS = ["date", "known_at", "team", "version", "stocks"]
TEAMS = {"climb": "Already climbing", "research": "Cheap for the research it does"}
OFFSETS = (7, 14, 21)                 # trading days after the start of the second check, then every 21
VERSIONS = [{"key": f"{t} {o}", "team": t, "first": o, "every": 21} for t in TEAMS for o in OFFSETS]
MONEY, COST, STOCKS, KEEP, BIGGEST, EVEN = 12000.0, 0.0015, 30, 90, 1000, 63
START, OLD_DAYS = "2026-12-24", 240


def sizes(day, more=()):
    """ticker -> (shares, research spending or None), both in today's shares and dollars."""
    out, splits = {}, defaultdict(list)
    for r in market._read(os.path.join(market.ROOT, "events.csv")):
        if r["kind"] == "split":
            splits[r["symbol"]].append((r["date"], float(r["value"])))
    for r in [*market._read(SIZE), *more]:
        n = float(r["shares"])
        for d, x in splits.get(r["ticker"], ()):
            if r["counted"] < d <= day:
                n *= x
        out[r["ticker"]] = (n, float(r["research"]) if r["research"] else None)
    return out


def scores(w, t, raw, more=()):
    """{team: every stock's place at the close of day t, 0 to 1; -1 = can't be bought}"""
    day, size = w["days"][t], sizes(w["days"][t], more)
    n, worth, spend = len(w["symbols"]), None, None
    worth, spend = np.full(n, np.nan), np.full(n, np.nan)
    for j, s in enumerate(w["symbols"]):
        if w["real"][t][j] and s in size:
            seen = [d for d in raw.get(s, {}) if d <= day]
            if seen:
                worth[j] = size[s][0] * raw[s][max(seen)][0]
                spend[j] = size[s][1] / worth[j] if size[s][1] else np.nan
    ok = np.zeros(n, bool)
    ok[np.argsort(-np.nan_to_num(worth, nan=-1))[:BIGGEST]] = True
    ok &= ~np.isnan(worth)
    c, lv = w["beat"], w["log"]
    parts = (votes.back_sum(c, t - 21, votes.YEAR - 21), votes.back_sum(c, t, 126), lv[t] - lv[t - 199:t + 1].mean(axis=0))
    return {"climb": np.nan_to_num(votes.rank(sum(votes.rank(p, ok) for p in parts), ok), nan=-1.0), "research": np.nan_to_num(votes.rank(spend, ok), nan=-1.0)}, int(ok.sum())


def choose(q, held):
    """The held ones still among the best 90, then the best of the rest, 30 in all."""
    order = [int(i) for i in np.argsort(-q, kind="stable") if q[i] > 0]
    stay = [i for i in order[:KEEP] if i in held][:STOCKS]
    return stay + [i for i in order if i not in held][:STOCKS - len(stay)]


def problem(w, t, n):
    age = (dt.date.fromisoformat(w["days"][t]) - dt.date.fromisoformat(max((r["public"] for r in market._read(SIZE)), default="2000-01-01"))).days
    if age > OLD_DAYS:
        return "the list of shares and research spending is too old: run research/spend_list.py"
    return f"only {n} stocks have a known size" if n < 700 else None


def replay(rows, days, val, spy, upto):
    """Plays the ledger through real closes: ({version: what it owns}, [(day, worth)], waiting, {team: [(day, value of $1)]})."""
    todo, waiting = defaultdict(list), []
    for r in rows:
        d = prices.first_close(r["known_at"], days)
        (todo[d] if d and d <= upto else waiting).append(r)
    if not todo:
        return {}, [], waiting, {}
    start, end = days.index(min(todo)), days.index(upto) + 1
    own = {v["key"]: {"team": v["team"], "cash": MONEY / len(VERSIONS), "in": {}} for v in VERSIONS}
    worth = lambda p: p["cash"] + sum(p["in"].values())
    path, line, team = [], {k: [] for k in TEAMS}, lambda k: sum(worth(p) for p in own.values() if p["team"] == k)
    for t in range(start, end):
        before = {k: team(k) for k in TEAMS}
        if t > start:
            for p in own.values():
                p["cash"] *= spy[t] / spy[t - 1]
                p["in"] = {s: x * (val[s][t] / val[s][t - 1] if s in val and val[s][t - 1] > 0 else 1) for s, x in p["in"].items()}
        for r in sorted(todo.get(days[t], ()), key=lambda r: r["date"]):
            p, picks = own[r["version"]], r["stocks"].split()
            total = worth(p)
            want = {s: total / STOCKS for s in picks}
            idle = total - sum(want.values())
            traded = sum(abs(want.get(s, 0) - p["in"].get(s, 0)) for s in set(want) | set(p["in"]))
            cut = 1 - COST * traded / total
            p["in"], p["cash"] = {s: x * cut for s, x in want.items()}, idle * cut
        for k in TEAMS:
            line[k].append((days[t], (line[k][-1][1] if line[k] else 1.0) * team(k) / before[k]))
        if t > start and (t - start) % EVEN == 0:
            now_, total = {k: team(k) for k in TEAMS}, sum(team(k) for k in TEAMS)
            cut = 1 - COST * sum(abs(total / len(TEAMS) - x) for x in now_.values()) / total
            for p in own.values():
                f = total / len(TEAMS) / now_[p["team"]] * cut
                p["cash"] *= f
                p["in"] = {s: x * f for s, x in p["in"].items()}
        path.append((days[t], sum(worth(p) for p in own.values())))
    return own, path, waiting, line


def build(ledger=LEDGER, score=None, first=START, check=None):
    """Records the checks that are due, then plays the account. Returns docs/data/pair.json. The third account (collector/trio.py) uses it with its own ledger, scores and check."""
    score, check = score or scores, check or problem
    rows, w, days, spy, qqq, ready, drops, _ = votes.load(market._read(ledger))
    raw = votes._raw(set(w["symbols"]))
    q, n = score(w, ready, raw)
    why, day = check(w, ready, n), days[ready]
    begin, last = min((r["date"] for r in rows), default=None), max((r["date"] for r in rows), default="")
    if not why and day >= max(last, first):
        new = []
        for v in VERSIONS:
            mine = sorted((r for r in rows if r["version"] == v["key"]), key=lambda r: r["date"])
            if votes.due(v, [r["date"] for r in mine], begin or day, day):
                held = {w["index"][s] for s in (mine[-1]["stocks"].split() if mine else []) if s in w["index"]}
                new.append({"date": day, "known_at": common.COLLECTED_AT, "team": v["team"], "version": v["key"], "stocks": " ".join(w["symbols"][i] for i in choose(q[v["team"]], held))})
        market._append(ledger, COLUMNS, new)
        rows += new
    val = {s: w["val"][:, j] for s, j in w["index"].items()}
    own, path, waiting, line = replay(rows, days, val, spy, day)
    about, r2 = votes.listed(), lambda x: round(float(x), 2)
    total, start = (path[-1][1], path[0][0]) if path else (MONEY, None)
    lines = {"account": [[d, r2((x / MONEY - 1) * 100)] for d, x in path]}
    if start:
        i0 = days.index(start)
        for k, a in (("spy", spy), ("qqq", qqq)):
            lines[k] = [[days[i], r2((a[i] / a[i0] - 1) * 100)] for i in range(i0, ready + 1)]
        lines.update({k: [[d, r2((x - 1) * 100)] for d, x in line[k]] for k in TEAMS})
    money = defaultdict(lambda: defaultdict(float))
    if own:
        for p in own.values():
            for s, x in p["in"].items():
                money[s][p["team"]] += x / total * 100
    else:
        for r in waiting:
            for s in r["stocks"].split():
                money[s][r["team"]] += 100 / len(VERSIONS) / STOCKS
    held = [{"ticker": s, "name": about.get(s, {}).get("name", ""), "id": about.get(s, {}).get("id", ""), "share": r2(sum(x.values())), "teams": sorted(x)} for s, x in sorted(money.items(), key=lambda z: (-sum(z[1].values()), z[0]))]
    return {"through": day, "start": start, "money": MONEY, "value": r2(total), "teams": TEAMS, "lines": lines, "held": held, "waiting": len(waiting), "scored": n, "problem": why}


if __name__ == "__main__":
    p = build()
    print({k: v for k, v in p.items() if k not in ("held", "lines")}, len(p["held"]), [(x["ticker"], x["teams"]) for x in p["held"]])
