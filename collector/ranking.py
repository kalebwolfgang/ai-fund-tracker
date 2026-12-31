"""Every stock K7 thinks about, from the strongest down, with one score (Kaleb, Dec 30, 2026, 9:35pm: "a ranking of each stock, with the strongest at the top and a total score, show a hard line for where we stop owning so i can see the ones on the fringe"). Plain Python, no AI. It only shows what K7 decides, it decides nothing.

THE SCORE. K7 has four lists (Climb and Research: 30 stocks each, Recipe and Votes: 10 each). On every list a place is worth:
  among the ones it would buy today      85 (the best) down to 70 (the last one)
  below that, but kept if owned          69 down to 40 (Climb and Research to place 90, Recipe and Votes to place 25)
  further down                           less than 40, fewer the further down
A stock's score is its best list, and 5 more for every other list that would buy it: 100 at most. So the two lines are exact, not a matter of taste: from 70 up at least one list would buy it, under 40 no list keeps it, and whoever owns it sells it at the next check.
A stock that ran too far (4.5 times SPY in 3 years) isn't bought by Climb, Recipe and Votes: 69 at most there. Forecast jumps and the bank and industry stocks where money waits have rules of their own and aren't ranked here.

  docs/data/ranks.json          the page
  data/paper/k7_ranks.csv       the four lists of every day as they were that evening, never changed afterwards. With them K7 can be played later with checks every day or every week without knowing anything it couldn't know (Kaleb: "after that i want to check in and see what more frequent trading would have done"; collector/how_often.py)
"""
import os

import numpy as np

from collector import common, market

PATH = os.path.join(common.DATA, "paper", "k7_ranks.csv")
COLUMNS = ["date", "known_at", "part", "best", "too_far", "not_bought", "heat", "waiting"]
SAVED = {"climb": 130, "research": 130, "recipe": 45, "votes": 45}          # enough to keep to place 90 or 25 and still find new ones past those that aren't allowed
BUY, STOP, TOP, MORE = 70, 40, 85, 5


def points(order, buys, n, keep):
    """{stock: points} on one list. order: all its stocks, best first; buys: the ones it would buy today."""
    at = {j: i for i, j in enumerate(buys)}
    out = {}
    for i, j in enumerate(order, 1):
        if j in at:
            out[j] = TOP - (TOP - BUY) * at[j] / max(n - 1, 1)
        elif i <= keep:
            out[j] = min(BUY - 1, STOP + (BUY - 1 - STOP) * (keep - i) / (keep - n))
        else:
            out[j] = (STOP - 1) * keep / i
    return out


def lists(x, big, no):
    """{part: (all its stocks best first, the ones it would buy today)}. no: {part: stocks it may not buy}"""
    out = {}
    for p, (n, keep) in big.items():
        q = x["score"][p]
        order = [int(i) for i in np.argsort(-q, kind="stable") if q[i] > 0]
        out[p] = order, [i for i in order if not no[p][i]][:n]
    return out


def page(x, w, big, odd, about, doubled, agreed):
    """What the website shows. big: {part: (how many it owns, to which place it keeps)}."""
    s, far, bad = w["symbols"], x["far"], np.array([t in odd for t in w["symbols"]])
    no = {p: (bad if p == "research" else far | bad) for p in big}
    found = lists(x, big, no)
    pts = {p: points(o, b, *big[p]) for p, (o, b) in found.items()}
    place = {p: {j: i for i, j in enumerate(o, 1)} for p, (o, _) in found.items()}
    rows = []
    for j in {j for o, _ in found.values() for j in o}:
        have = {p: pts[p][j] for p in pts if j in pts[p]}
        on = sum(v >= BUY for v in have.values())
        total = max(have.values()) + MORE * max(on - 1, 0)
        rows.append({"t": s[j], "n": about.get(s[j], {}).get("name", ""), "s": round(total, 1), "p": [place[p].get(j, 0) for p in big], "on": on, **({"far": 1} if far[j] else {}), **({"odd": 1} if bad[j] else {}), **({"x2": 2 if j in doubled else 1} if j in agreed else {})})
    rows.sort(key=lambda r: (-r["s"], min(q for q in r["p"] if q), r["t"]))
    return {"day": x["day"], "buy": BUY, "stop": STOP, "parts": list(big), "size": {p: list(v) for p, v in big.items()}, "rows": rows}


def save(x, w, big, odd, room):
    """Writes the lists of the day down, once."""
    if any(r["date"] == x["day"] for r in market._read(PATH)):
        return
    s, rows = w["symbols"], []
    for p in big:
        q = x["score"][p]
        best = [int(i) for i in np.argsort(-q, kind="stable")[:SAVED[p]] if q[i] > 0]
        rows.append({"date": x["day"], "known_at": common.COLLECTED_AT, "part": p, "best": " ".join(s[i] for i in best), "too_far": " ".join(s[i] for i in best if x["far"][i]) if p != "research" else "",
                     "not_bought": " ".join(s[i] for i in best if s[i] in odd), "heat": round(x["heat"][p], 2) if p in x["heat"] else "", "waiting": " ".join(room) if p in x["heat"] else ""})
    market._append(PATH, COLUMNS, rows)
