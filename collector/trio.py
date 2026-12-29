"""A third pretend account (since Dec 28, 2026): the two teams of collector/pair.py with two helpers. The other two accounts (votes.py, pair.py) don't know it exists. Plain Python, no AI, no real money.

THE SAME: the climbing and the research team, half of $12,000 each, 30 stocks a team kept while in the best 90, checks every 21 trading days, evened out every 63, 0.15% of all that is traded.
NEW, in both teams:
  news       a quarter as much say as the team's own rank: how often big outlets' stories named the company over the last week, month, 3 months and year (average of the four ranks; no name to look for = the middle)
  managers   may not own the fifth of stocks that take the least place in the funds of managers who pick (13F, 20 to 400 stocks). Nothing known = allowed

WHY. In the test on 2012 to 2026 (research/README.md) the helpers took the two teams from 7.1 to 8.2 points a year ahead of SPY, score 2.4 to 3.3, and the worst 12 months from 31 points behind SPY to 13. They were found by looking at those same years, and in 2014 to 2017, which nobody had
looked at, news added nothing to the return. So the thing to watch is the calmer ride against the second account, not the extra points.

  data/paper/trio.csv              one row per small account and check, never changed afterwards
  data/labels/company_fame.csv     news and managers for each stock, made by research/fame_list.py about every three months. Manager reports older than 8 months: it stops deciding and says so
"""
import datetime as dt
import os

import numpy as np

from collector import common, market, pair, votes

LEDGER = os.path.join(common.DATA, "paper", "trio.csv")
FAME = os.path.join(common.DATA, "labels", "company_fame.csv")
NEWS = ("news_week", "news_month", "news_3_months", "news_year")
SAY, LEAST, START, OLD_DAYS = 0.25, 0.2, "2026-12-28", 240


def helped(q, w, fame):
    """The teams' places after the two helpers. q: {team: place 0 to 1, -1 = can't be bought}."""
    ok = np.max(list(q.values()), axis=0) > 0
    def ranked(column):
        x = np.array([float(fame[s][column]) if s in fame and fame[s][column] != "" else np.nan for s in w["symbols"]])
        return np.nan_to_num(votes.rank(x, ok & ~np.isnan(x)), nan=0.5)
    news, place = np.mean([ranked(c) for c in NEWS], axis=0), ranked("managers_place")
    return {k: np.where((v > 0) & (place > LEAST), v + SAY * news, -1.0) for k, v in q.items()}


def scores(w, t, raw):
    q, n = pair.scores(w, t, raw)
    return helped(q, w, {r["ticker"]: r for r in market._read(FAME)}), n


def problem(w, t, n):
    to = max((r["managers_to"] for r in market._read(FAME)), default="2000-01-01")
    if (dt.date.fromisoformat(w["days"][t]) - dt.date.fromisoformat(to)).days > OLD_DAYS:
        return "the list of news and managers is too old: run research/fame_list.py"
    return pair.problem(w, t, n)


def build():
    """docs/data/trio.json, in the shape of pair.json."""
    return pair.build(LEDGER, scores, START, problem)


if __name__ == "__main__":
    p = build()
    print({k: v for k, v in p.items() if k not in ("held", "lines")}, len(p["held"]), [(x["ticker"], x["teams"]) for x in p["held"]])
