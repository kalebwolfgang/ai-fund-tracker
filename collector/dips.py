"""Three short trades on ONE STOCK, added Dec 24, 2026: two buy a down day in a stock managers like.

  dip_buyer   a manager-run fund added 10%+ to the stock (or opened it) in its last 3 files, the
              stock fell against its category that day, and it is one of the 500 most traded
  breather    a manager-run fund has 4%+ of itself in the stock, it had beaten its category over
              5 days, and it fell against its category that day
  tug_of_war  within the last 20 files: 2+ manager-run funds added 10%+ (or opened it), another
              one cut 5%+, and a rules-based fund added it new. One of those happened in the
              fund's last 3 files, so it is news. The same stock can't fire again for 21 trading days

"Against its category": the stock's return minus the middle (median) return of every US-listed
stock the funds hold in the same category. "Fell" is the lowest quarter of all those stocks that
day; "had beaten" is the highest quarter over 5 trading days. So a rising theme can't make a
stock look good. "Added" is by choice (collector/buildup.py): even spreading of new cash and
moves between swaps and shares don't count.

Only the newest day with prices for nearly every stock is judged, once, so the pretend buy is the
next close. Held 5 trading days and compared with SPY and QQQ (collector/combos.py keeps score).
The rules came from one week of data (Dec 16 to 23, 2026), so nothing from before they existed
is counted. Plain Python, no AI.
"""
import csv
import glob
import math
import os
import statistics
from collections import defaultdict

from collector import common, market

START = "2026-12-24"      # first holdings day that counts: the rules were set that evening
ADDED = 1.10              # shares grew this many times beyond the fund's even share
FILES = 3                 # ... in one of the fund's last 3 files
BIG = 4.0                 # % of a fund
QUARTER = 0.25
TRADED = 500
DAYS = 5
NEARLY_ALL = 0.8          # a day is ready when this share of the usual number of stocks has a price
MONTH = 20
CUT = 0.95
AGAIN = {"tug_of_war": 21}      # trading days before the same stock can fire again (others: 5)
RULES = [
    ("dip_buyer", "Dip buyer", "A manager added 10% or more, the stock fell against its category that day, and it is heavily traded"),
    ("breather", "Breather", "A manager has 4% or more in it, it had been beating its category for 5 days, then it had a down day"),
    ("tug_of_war", "Tug of war", "2 managers added 10% or more, another one cut it, and an index fund added it, all within a month"),
]


def load_prices(slim, listed, symbol):
    """(day -> stock -> US dollar price, stock -> middle dollars traded a day), US-listed stocks only
    (a "." in the symbol means its main market is abroad, like EOS.AX).
    The market close when it is saved, else the middle price in the funds' own files."""
    home = lambda k: "US" in listed.get(k, ()) and symbol.get(k) and "." not in symbol[k]
    seen = defaultdict(lambda: defaultdict(list))
    for days in slim.values():
        for d, held in days.items():
            for k, x in held.items():
                if x.get("shares") and x.get("value") and x.get("main", True) and home(k):     # not another listing's price
                    seen[d][k].append(x["value"] / x["shares"])
    # Prices from before a split are put on today's scale, so a 2-for-1 split doesn't look like a 50% fall.
    scales, splits = market.old_scales(), defaultdict(list)
    for r in market._read(os.path.join(market.ROOT, "events.csv")):
        if r["kind"] == "split" and float(r["value"]) > 0:
            splits[r["symbol"]].append((r["date"], float(r["value"])))
    px = defaultdict(dict)
    for d, by in seen.items():
        px[d] = {k: statistics.median(v) / math.prod([x for when, x in splits.get(symbol[k], ()) if d < when]) for k, v in by.items()}
    held = {k for by in seen.values() for k in by}
    traded, closes = defaultdict(list), defaultdict(set)
    for p in sorted(glob.glob(os.path.join(common.DATA, "market", "stocks", "*.csv")))[-2:]:
        with open(p, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["currency"] == "USD" and r["id"] in held and r["close"] and float(r["close"]) > 0:
                    px[r["date"]][r["id"]] = float(r["close"]) / market.scale(scales, r["symbol"], r["date"])
                    closes[r["date"]].add(r["id"])
                    if r["volume"]:
                        traded[r["id"]].append(float(r["close"]) * float(r["volume"]))
    # News of a split comes with the market close. Until that is in, a fund's own price for the newest
    # days that moved by more than 35% is left out.
    days = sorted(px)[-6:]
    for a, b in zip(days, days[1:]):
        for k in [k for k in px[b] if k not in closes.get(b, ()) and px[a].get(k) and not 0.65 < px[b][k] / px[a][k] < 1.55]:
            del px[b][k]
    return px, {k: statistics.median(v[-21:]) for k, v in traded.items()}


def against(px, theme, a, b):
    """stock -> its return from day a to day b, minus the middle one in its category."""
    r = {k: p / px[a][k] - 1 for k, p in px[b].items() if px[a].get(k)}
    r = {k: v for k, v in r.items() if abs(v) < 1}
    by = defaultdict(list)
    for k, v in r.items():
        by[theme.get(k) or "Other"].append(v)
    mid = {t: statistics.median(v) for t, v in by.items()}
    return {k: v - mid[theme.get(k) or "Other"] for k, v in r.items()}


def _cut(values, share):
    v = sorted(values)
    return v[min(len(v) - 1, max(0, int(len(v) * share)))]


def ready_day(px, days):
    """The newest day with a price for nearly every stock, or None."""
    if len(days) < 2:
        return None
    usual = max(len(px.get(d, {})) for d in days[-10:])
    return next((d for d in reversed(days) if len(px.get(d, {})) >= NEARLY_ALL * usual), None)


def tug_of_war(builds, d, home):
    """[(rule, theme, companies, detail, stock ID)]: managers disagree about a stock an index just added."""
    add, cut, index, news = defaultdict(set), defaultdict(set), defaultdict(set), set()
    for f in builds.managers:
        ds = [x for x in builds.dates[f] if x <= d][-MONTH:]
        for x in ds:
            r = builds.window(f, x, 1)
            for side, moves in (("bought", add), ("sold", cut)):
                for k, b in (r[side] if r else {}).items():
                    if (b["new"] or b["times"] >= ADDED) if side == "bought" else b["left"] <= CUT:
                        moves[k].add(f)
                        if x in ds[-FILES:]:
                            news.add(k)
    managers = set(builds.managers)
    for f, days in builds.every_stock.items():
        if f in managers:
            continue
        ds = [x for x in sorted(days) if x <= d][-MONTH - 1:]
        for a, b in zip(ds, ds[1:]):
            for k in days[b] - days[a]:
                index[k].add(f)
                if b in ds[-FILES:]:
                    news.add(k)
    out = []
    for k in sorted(news):
        buyers, sellers = add[k] - cut[k], cut[k] - add[k]
        if k in home and len(buyers) >= 2 and sellers and index[k]:
            who = {builds.funds[f]["company"] for f in buyers}
            out.append(("tug_of_war", builds.area_of.get(k) or "Other", who,
                        f"{', '.join(sorted(buyers))} added; {', '.join(sorted(sellers))} cut; index funds adding it: {', '.join(sorted(index[k]))}", k))
    return out


def fires(px, traded, builds, d, days):
    """[(rule, theme, companies, detail, stock ID)] for day d. `days` are the trading days with prices."""
    i = days.index(d)
    if i < DAYS:
        return []
    today, week = against(px, builds.area_of, days[i - 1], d), against(px, builds.area_of, days[i - DAYS], d)
    if not today or not week:
        return []
    fell, beat = _cut(today.values(), QUARTER), _cut(week.values(), 1 - QUARTER)
    top = set(sorted(traded, key=lambda k: -traded[k])[:TRADED])
    added, big = defaultdict(dict), defaultdict(dict)
    for f in builds.managers:
        ds = [x for x in builds.dates[f] if x <= d]
        for x in ds[-FILES:]:
            r = builds.window(f, x, 1)
            for k, b in (r["bought"] if r else {}).items():
                if b["new"] or b["times"] >= ADDED:
                    added[k][f] = "opened it" if b["new"] else f"added {(b['times'] - 1) * 100:.0f}%"
        for k, w in (builds.held(f, ds[-1]) if ds else {}).items():
            if w >= BIG:
                big[k][f] = w
    out = []
    note = lambda k: f"{today[k] * 100:+.1f} points against its category that day"
    for k in sorted(today):
        if today[k] > fell:
            continue
        t = builds.area_of.get(k) or "Other"
        who = lambda fs: {builds.funds[f]["company"] for f in fs}
        if k in added and k in top:
            out.append(("dip_buyer", t, who(added[k]), ", ".join(f"{f} {w}" for f, w in sorted(added[k].items())) + "; " + note(k), k))
        if k in big and week.get(k, beat - 1) >= beat:
            f = max(big[k], key=big[k].get)
            out.append(("breather", t, who(big[k]), f"{big[k][f]:.1f}% of {f}; {week[k] * 100:+.1f} points over 5 days, then " + note(k), k))
    return out + tug_of_war(builds, d, today)
