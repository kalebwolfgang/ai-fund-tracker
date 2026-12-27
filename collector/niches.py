"""The second pretend account: the 315 trends of the whole market, and no loners (added Dec 27, 2026).

  data/labels/trend_stocks.csv       the trends and their stocks, kept by collector/trend_list.py
  data/trends/niche_scores/{month}.csv   every trend's score for every day, and how many of the other trends in
                                     its area were ahead of SPY
  data/paper/niches.csv              every pretend buy and sell. Only ever added to

Same score, rules and $12,000 as the first account (collector/trends.py), which goes on untouched on its 100
topics. Two things are different:
  the list   the 315 trends, so the whole market and not mostly AI
  the rule   a LONER isn't bought: a trend that looks good while fewer than a quarter of the other trends in its
             area are ahead of SPY over 3 months. Kaleb's idea: cybersecurity is a trend because every part of it
             is up; one small niche going up alone may be luck, or one stock. In July 2025 to Dec 2026 a trend was
             4% behind SPY 3 months after a buy signal when it was a loner, and 7% ahead when most of its area
             was rising too. In the account itself the rule changed little (+74% against +75%), so it is on trial.
             It only stops buying. A trend that is already owned isn't sold for becoming a loner. An area with
             fewer than 2 other scored trends can't have loners.

A score shows both changes at once. To see what the rule alone does, replay the saved scores without it: `others`
and `others_up` are saved for every trend and day.

WHICH STOCKS COUNT. The ones with their own US ticker (the `us_ticker` column, never `ticker`) and a price on at
least 100 of the last 130 trading days. Not over-the-counter tickers that end in F, which hardly trade, and only
one share class of a company. A trend with fewer than 3 of them has no score: one stock would decide it.
The stocks are the ones funds own now, so a trend can change as funds buy and sell. Every score is saved the day it
was made and never worked out again. Plain Python, no AI, no real money.
"""
import os
from collections import defaultdict

import numpy as np

from collector import common, market, prices, trends
from collector.headlines import core_name

STOCKS = os.path.join(common.DATA, "labels", "trend_stocks.csv")
TRENDS = os.path.join(common.DATA, "labels", "trends.csv")
LEDGER = os.path.join(common.DATA, "paper", "niches.csv")
SCORES = os.path.join(common.DATA, "trends", "niche_scores")
HISTORY = os.path.join(market.ROOT, "history", "us_stocks_2y_more.csv.xz")
SCORE_COLUMNS = trends.SCORE_COLUMNS + ["others", "others_up"]
FEWEST, RECENT, NEED = 3, 130, 100    # stocks for a score; a stock needs a price on 100 of the last 130 days
LONER, FEW_OTHERS = 0.25, 2           # under this share of the others rising is a loner; fewer others than that, no label
SECOND_CLASS = {"BELFA"}              # another share class whose name is written differently


def owned(rows):
    """The trends the account owns or is about to buy."""
    out = set()
    for r in rows:
        (out.add if r["action"] == "buy" else out.discard)(r["topic"])
    return out


def topics(rows=()):
    """[{area, topic, description, main: [price symbols], count}] for every trend but Other, in the file's order."""
    # A stock the price source lost for a day still counts: scored() goes by the prices that are saved.
    wrong = {r["symbol"] for r in market._read(os.path.join(market.ROOT, "stocks_state.csv")) if r["status"] == "different company"}
    main, count, seen = defaultdict(list), defaultdict(int), set()
    for r in sorted(market._read(STOCKS), key=lambda r: ("/" in r["us_ticker"], r["us_ticker"], r["id"])):
        count[r["trend"]] += 1
        t, name = r["us_ticker"], (r["trend"], core_name(r["name"]))
        s = prices.yahoo_symbol(t) if t else None
        if not s or s in wrong or t in SECOND_CLASS or len(t) == 5 and t.endswith("F") or name in seen:
            continue
        seen.add(name)
        main[r["trend"]].append(s)
    return [{"area": r["area"], "topic": r["trend"], "description": r["description"], "main": main[r["trend"]], "count": count[r["trend"]]}
            for r in market._read(TRENDS) if r["trend"] != "Other"]


def scored(tops, px, ready, rows):
    """(the trends that get a score, the ones with too few priced stocks). One the account owns always gets one."""
    have, go, rest = owned(rows), [], []
    for t in tops:
        ok = [s for s in t["main"] if s in px and (~np.isnan(px[s][max(0, ready - RECENT + 1):ready + 1])).sum() >= NEED]
        t = dict(t, main=ok or t["main"], enough=len(ok) >= FEWEST)
        (go if t["enough"] or t["topic"] in have and t["main"] else rest).append(t)
    for t in go:
        t["others"] = [j for j, x in enumerate(go) if x["area"] == t["area"] and x["topic"] != t["topic"]]
    return go, rest


def family(tops, lead):
    """days x trends: how many of the other trends in the area are ahead of SPY over 3 months."""
    up = lead > 0
    return np.array([up[:, t["others"]].sum(axis=1) if t["others"] else np.zeros(len(lead), int) for t in tops]).T


def loner(others, up):
    return others >= FEW_OTHERS and up < LONER * others - 1e-9


def skip(tops, fam):
    """days x trends: True where a trend can't be bought."""
    return np.array([[not t["enough"] or loner(len(t["others"]), fam[i, j]) for j, t in enumerate(tops)] for i in range(len(fam))])


def finish(page, tops, rest, old):
    """Adds what only this account has to the page: how the rest of each trend's area is doing."""
    now, by = {r["topic"]: r for r in old}, {t["topic"]: t for t in tops}
    newest = max((r["date"] for r in old), default="")
    rising = lambda n: n in now and float(now[n]["lead_3mo"]) > 0 and now[n]["date"] == newest
    areas = defaultdict(list)
    for t in tops:
        areas[t["area"]].append(t["topic"])
    for x in page["board"]:
        t, r = by[x["topic"]], now.get(x["topic"])
        x["area_up"], x["area_all"] = sum(map(rising, areas[t["area"]])), len(areas[t["area"]])
        x["loner"] = bool(r) and loner(int(r["others"]), int(r["others_up"]))
        x["count"] = t["count"]
        if x["state"] == "On" and x["loner"]:
            x["state"] = "On, but a loner"
        elif x["state"] == "On" and not t["enough"]:
            x["state"] = "On, too few stocks"
    page["unscored"] = [{"area": t["area"], "topic": t["topic"], "help": t["description"], "count": t["count"], "stocks": t["main"]} for t in rest]
    page["loner_under"] = LONER * 100
    return page
