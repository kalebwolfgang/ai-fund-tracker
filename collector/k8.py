"""K8 = K7 + doubling down on the stocks its own lists agree on (Kaleb's blackjack idea). On pretend money since Dec 30, 2026, next to K7, so that the only difference between the two is this rule. Plain Python, no AI. Test and limits: research/k8/PLAN.md.

THE RULE. A stock gets 5% of the money on top of what K7 has in it when it is among Climb's best 30 AND among Research's best 30 or Votes' best 10. Of those stocks only the half that beat SPY most over the last 6 months, eight at most (on more lists first), never one that ran too far (4.5 times SPY over 3 years). The money comes evenly out of everything else.
WHEN. Looked at every 21 trading days by small extra accounts on different days (K8 Fresh: three, like K7 Fresh; K8 Continuation: seven, like the test). Each check sets its stocks back to 5%, sells what doesn't agree anymore, fills at the next close, 0.15% of all that is traded.
SAME AS K7 IN EVERYTHING ELSE: collector/k7.py plays all four accounts from the same K7 ledgers; only the extras have ledgers of their own:
  data/paper/k8.csv, k8_continued.csv      one row per small extra account and check, never changed afterwards. "agree": every stock that agreed, before the half was taken
  data/labels/k8_continue.csv              what the tested K8's extra accounts owned on Nov 11, 2026 (research/k8_live.py)
"""
import os
from collections import defaultdict

import numpy as np

from collector import common, market

P = lambda *a: os.path.join(common.DATA, *a)
LEDGER, LEDGER2, CONTINUE = P("paper", "k8.csv"), P("paper", "k8_continued.csv"), P("labels", "k8_continue.csv")
COLUMNS = ["date", "known_at", "version", "stocks", "agree"]
EXTRA, MOST = 0.05, 8
VERSIONS = [{"key": f"extra {o}", "first": o, "every": 21} for o in (7, 14, 21)]
RESEARCH = os.path.join(os.path.dirname(common.DATA), "research")


def pick(x, odd=()):          # odd: numbers of stocks that aren't bought because one of their numbers can't be trusted yet (collector/pickcheck.py)
    """(the stocks to double, all that agree) as numbers of stocks, from what K7 thinks of that day (k7.look)."""
    best = lambda k, n: [int(j) for j in np.argsort(-x["score"][k], kind="stable")[:n] if x["score"][k][j] > 0]
    climb, research, votes = set(best("climb", 30)), set(best("research", 30)), best("votes", 10)
    place = {int(j): i for i, j in enumerate(best("votes", len(x["score"]["votes"])))}
    lists = {j: 1 + (j in research) + (j in votes) for j in climb}
    agree = sorted((j for j in climb if lists[j] >= 2 and not x["far"][j]), key=lambda j: (-lists[j], place.get(j, 10**6), j))
    if not agree:
        return [], []
    middle = np.median([x["lead"][j] for j in agree])
    return [j for j in agree if x["lead"][j] >= middle and j not in odd][:MOST], agree


def continued():
    """([its seven small extra accounts], {version: [stocks]}) of K8 Continuation, as the test left them."""
    seed, checks = defaultdict(list), {}
    for r in market._read(CONTINUE):
        v = f"extra c{r['account']}"
        checks[v] = r["check"]
        seed[v].append(r["stock"])
    return [{"key": v, "first": 21, "every": 21, "begin": checks[v]} for v in seed], dict(seed)


def predicted():
    """The average lead over SPY after 3, 6 and 12 months on 52 days of the past (research/k8_live.py)."""
    rows = market._read(os.path.join(RESEARCH, "k8_fresh.csv"))
    lead = lambda who, w: round(float(np.mean([float(r[f"{who} {w}"]) - float(r[f"SPY {w}"]) for r in rows])), 1)
    return [{"days": n, "label": w, "fresh": lead("fresh", w), "continued": lead("kept", w)} for n, w in ((63, "3 months"), (126, "6 months"), (252, "12 months"))]
