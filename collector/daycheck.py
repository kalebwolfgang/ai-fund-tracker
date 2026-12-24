"""Which trading day is a holdings file really from? Asked of the prices, not the label.

Every file carries each stock's price (value / shares). The same US stock has the same
closing price in every company's file for a day, so a file whose prices match another
day's files is mislabeled. (Dec 24, 2026: Invesco's 11 funds said Dec 24 and held Dec 23.)

A company's funds are checked together, against other companies only. Nothing changes
unless another day clearly fits and the claimed day clearly doesn't. Plain Python, no AI.
"""
import csv
import datetime as dt
import os
import re
import statistics
from collections import defaultdict

from collector import common

NEAR = 0.0006          # prices this close are the same price (rounding)
ENOUGH = 20            # stocks to compare before judging
FITS, CLEARLY = 0.7, 0.4   # the other day must fit this well, and beat the claimed day by this much
US = re.compile(r"[A-Z]{1,5}([.\-/][A-Z])?")     # US tickers only: foreign prices move with the exchange rate

_SAVED = {}


def _companies():
    with open(os.path.join(common.ROOT, "funds.csv"), encoding="utf-8") as f:
        return {r["ticker"]: r["company"] for r in csv.DictReader(f)}


def _prices(rows):
    out = {}
    for r in rows:
        t, p = (r.get("ticker") or "").strip(), common.to_number(r.get("price_usd"))
        t = re.sub(r" (US|UQ|UN|UW|UP|UR|UA)$", "", t)          # WisdomTree writes "NVDA US"
        if r.get("line_type") == "stock" and r.get("restricted") != "yes" and p and US.fullmatch(t):
            out[t] = p
    return out


def _saved(day):
    """{company: {ticker: price}} from every saved file for that day."""
    if day not in _SAVED:
        out = defaultdict(dict)
        for fund, company in _companies().items():
            path = common.holdings_path(fund, dt.date.fromisoformat(day))
            if os.path.exists(path):
                with open(path, newline="", encoding="utf-8") as f:
                    out[company].update(_prices(csv.DictReader(f)))
        _SAVED[day] = out
    return _SAVED[day]


def fit(company, mine, day):
    """(share of prices that match that day in other companies' files, how many compared)."""
    others = defaultdict(list)
    for c, prices in _saved(day).items():
        if c != company:
            for t in prices.keys() & mine.keys():
                others[t].append(prices[t])
    same = [abs(mine[t] / statistics.median(v) - 1) < NEAR for t, v in others.items()]
    return (sum(same) / len(same) if same else 0.0), len(same)


def real_day(company, claimed, rows=None, mine=None):
    """The trading day these holdings lines are from: `claimed`, unless the prices clearly
    say one of the three trading days before it, or the finished one after it."""
    _SAVED.pop(claimed.isoformat(), None)          # files may have been added since
    mine = _prices(rows) if mine is None else mine
    own, n_own = fit(company, mine, claimed.isoformat())
    days, d = [], claimed
    for _ in range(3):
        d = common.previous_trading_day(d)
        days.append(d)
    after = claimed + dt.timedelta(days=1)
    while not common.is_trading_day(after):
        after += dt.timedelta(days=1)
    if common.settled_day(after) == after:
        days.append(after)
    best, score = claimed, 0.0
    for d in days:
        s, n = fit(company, mine, d.isoformat())
        if n >= ENOUGH and s > score:
            best, score = d, s
    if n_own < ENOUGH:
        own = 0.0 if n_own == 0 else own           # nobody else has the claimed day yet
    return best if score >= FITS and score - own >= CLEARLY else claimed


def wrong_days(since):
    """[(company, day on the files, day the prices are from, funds)] for files from `since` on."""
    companies, found = _companies(), []
    days = sorted({n[:10] for f in companies for n in _names(f) if n[:10] >= since})
    for day in days:
        for company, prices in list(_saved(day).items()):
            d = dt.date.fromisoformat(day)
            really = real_day(company, d, mine=prices)
            if really != d:
                found.append((company, day, really.isoformat(),
                              sorted(f for f, c in companies.items() if c == company and day + ".csv" in _names(f))))
    return found


def _names(fund):
    folder = os.path.join(common.DATA, "holdings", fund)
    return os.listdir(folder) if os.path.isdir(folder) else []
