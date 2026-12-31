"""K7 on pretend money, the account on the website. Started Dec 29, 2026. Plain Python, no AI, no real money. The rules in words: WHERE_WE_ARE.md, as an equation: K7_FORMULA.md, tested in research/k7_today.py.

TWO ACCOUNTS, both $12,000 from the same close (Kaleb, Dec 30, 2026, 12:16am), to see whether a start from zero does what the past says:
  K7 FRESH          buys everything new
  K7 CONTINUATION   takes over what the tested K7 owned on Nov 11, 2026, the last day the test's data is complete (28 small accounts, seven start days a part), brought up to the start day with the live code and live prices. Taking over costs nothing.
Same rules, same data, same six forecast jumps.
AND TWO K8 ACCOUNTS (Kaleb, Dec 30, 2026, 12:11pm): the same two again, played from the same ledgers, plus doubling down on stocks the lists agree on (collector/k8.py). K8 less K7 is what that rule is worth.

FOUR PARTS, a quarter each: climb and research (30 stocks each, the same as collector/trio.py), recipe and votes (10 of the 100 biggest tech companies each). On top up to six FORECAST JUMPS, 5% of the money each, for 126 trading days.
THE RANKING on the website and the lists of every day: collector/ranking.py.
THREE START DAYS (Fresh). Every part is three small accounts that all buy on the first day and then check every 21 trading days, a week apart, so one lucky or unlucky day decides less. Decided from one day's closes, filled at the first close after the tracker had them, 0.15% of all that is traded.
SAFETY. Recipe and votes: half the money waits in 10 bank and 10 industry stocks while the part's ten best are on average more than 25 points ahead of SPY over 126 days. No new buy of a stock that did 4.5 times SPY over 3 years. Recipe and votes let winners grow, up to 25% of the ten.

WHAT IS DAILY: prices, SPY, QQQ, and new quarterly reports (collector/reports.py). WHAT IS SLOW and made by itself every Saturday (collector/slow.py): company_size.csv, company_fame.csv, k7_more.csv, k7_clues.csv, k7_safe.csv. k7_three_years.csv is a starting point from Nov 11, 2026 that never needs a refresh. If they get too old it stops deciding and says so.
SMALL DIFFERENCES TO THE TEST. Three start days in place of seven (Fresh). A forecast jump runs with its price in place of being set back to 5% every day. News and managers are as old as company_fame.csv.

  data/paper/k7.csv          one row per small account and check, never changed afterwards
  data/paper/k7_continued.csv   the same for K7 Continuation; its rows before Dec 29, 2026 were worked out afterwards, on the closes of those days
  data/paper/k7_jumps.csv    one row per forecast jump, for both
"""
import csv
import glob
import datetime as dt
import lzma
import os
from collections import defaultdict

import numpy as np

from collector import common, k8, market, pair, pickcheck, prices, ranking, trio, votes
from collector import reports as results
from collector.health import trading_days

P = lambda *a: os.path.join(common.DATA, *a)
MORE = P("labels", "k7_more.csv")                 # companies among the 1,000 biggest that no tracked fund owns: size, research spending, news, managers (collector/slow.py)
FILES = (votes.HISTORY[1], P("market", "history", "us_stocks_2y_k7.csv.xz"))
LEDGER, LEDGER2, JUMPS = P("paper", "k7.csv"), P("paper", "k7_continued.csv"), P("paper", "k7_jumps.csv")
CONTINUE = P("labels", "k7_continue.csv")
CLUES, YEARS3, SAFE = P("labels", "k7_clues.csv"), P("labels", "k7_three_years.csv"), P("labels", "k7_safe.csv")
COLUMNS = ["date", "known_at", "part", "version", "stocks", "safe", "heat"]
JUMP_COLUMNS = ["ticker", "report", "growth_before", "growth_meant", "known_at", "buy_from", "days"]
PARTS = {"climb": "Climb", "research": "Research", "recipe": "Recipe", "votes": "Votes"}
BIG = {"climb": (30, 90), "research": (30, 90), "recipe": (10, 25), "votes": (10, 25)}
TECH = ("recipe", "votes")
VERSIONS = [{"key": f"{p} {o}", "part": p, "first": o, "every": 21} for p in PARTS for o in (7, 14, 21)]
MONEY, COST, START = 12000.0, 0.0015, "2026-12-28"
HOT, FAR, CAP, EVEN = 25.0, 150.0, 0.25, 63
JUMP, MOST, HOLD, LATE = 0.05, 6, 126, 5           # a forecast jump: 5% of the money, six at most, 126 trading days, bought 5 days after the first close with the report
FRESH, OLD_DAYS, OLD_REPORTS = 84, 240, 150        # a report counts for 84 trading days in the recipe; a forecast jump until the next report
# K7's forecast jumps that were running when the account began: bought by the test on Nov 10, 2026. It takes them over for the rest of their time.
RUNNING = {"AMAT", "ALAB", "DELL", "MTSI", "MPWR", "KLAC"}
RUNNING_SINCE = "2026-11-10"


def f_(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


def ranks(x, ok):
    return votes.rank(np.asarray(x, float), ok)


def filled(x, ok):
    """Places among ok, unknown = the middle; all nan if nobody is known."""
    r = ranks(x, ok)
    return np.where(ok, np.nan_to_num(r, nan=0.5), np.nan) if np.isfinite(r[ok]).any() else None


def load(rows):
    """votes.load and the raw prices, with K7's extra companies in it."""
    out = votes.load(rows, {r["ticker"]: r["name"] for r in market._read(MORE)}, FILES)
    return out, votes._raw(set(out[1]["symbols"]), FILES)


# ---------------------------------------------------------------- reports
def reports():
    """ticker -> [{filed, first_close, beat (against its usual), speed, asks, growth, meant, read}], oldest first."""
    size = {r["cik"].zfill(10): r["ticker"] for r in market._read(pair.SIZE) + market._read(MORE)}
    who = {r["ticker"]: r["ciks"].split() for r in market._read(P("labels", "tech.csv"))}
    who.update({"META": ["1326801"], "AVGO": ["1730168", "1441634"]})
    out, live = defaultdict(list), defaultdict(list)
    for r in market._read(results.OUT):                       # read by itself every day since Dec 30, 2026
        live[r["name"]].append(r)
    away = lambda a, b: abs((dt.date.fromisoformat(a["filed"]) - dt.date.fromisoformat(b["filed"])).days)
    files = [(p, folder == "report_numbers_script") for folder in ("report_numbers_script", "report_numbers") for p in sorted(glob.glob(P("labels", folder, "*.csv")))]
    old = {os.path.basename(p)[:-4] for p, _ in files}
    files += [(n + ".csv", False) for n in sorted(live) if n not in old]          # tech companies that grew into the biggest 100 since (collector/slow.py adds them). For the forecast jumps only: in the recipe's report part, as in the test, only the companies read first (report_numbers_script) trade places
    for p, read in files:
        name = os.path.basename(p)[:-4]
        ticker = next((size[c.zfill(10)] for c in who.get(name, ()) if c.zfill(10) in size), None)
        if not ticker:
            continue
        past, before = [], np.nan
        rows = [r for r in (market._read(p) if name in old else ()) if not any(away(r, x) < 45 for x in live[name])] + live[name]
        for r in sorted(rows, key=lambda r: r["filed"]):
            beat, growth, meant = f_(r["beat"]), f_(r["growth"]), f_(r["promised_growth"])
            beat = beat if abs(beat) <= 30 else np.nan
            known = [b for b in past[-8:] if b == b]
            usual = float(np.median(known)) if len(known) >= 4 else np.nan
            out[ticker].append({"filed": r["filed"], "first_close": r.get("first_close") or r["filed"], "beat": beat - usual, "speed": growth - before, "asks": meant - growth, "growth": growth, "meant": meant, "read": read})
            past.append(beat)
            before = growth
    return {k: sorted(v, key=lambda r: r["filed"]) for k, v in out.items()}


def newest(rs, day):
    """The report that counts on `day`: known from the day after the first close with it, for 84 trading days."""
    rs = [r for r in rs if r["first_close"] < day]
    return rs[-1] if rs and len(trading_days(rs[-1]["first_close"], day)) - 1 <= FRESH else None


# ---------------------------------------------------------------- the lists
def look(w, t, raw, rep):
    """Everything K7 thinks of on the close of day t."""
    day, syms = w["days"][t], w["symbols"]
    n, c = len(syms), w["beat"]
    more = market._read(MORE)
    size, clue = pair.sizes(day, more), {r["ticker"]: r for r in market._read(CLUES)}
    fame = {r["ticker"]: r for r in more + market._read(trio.FAME)}
    plain, count = pair.scores(w, t, raw, more)
    third = trio.helped(plain, w, fame)
    on = np.maximum(plain["climb"], plain["research"]) > 0
    on |= plain["climb"] > 0
    worth = np.full(n, np.nan)
    for j in np.flatnonzero(on):
        seen = [d for d in raw.get(syms[j], {}) if d <= day]
        worth[j] = size[syms[j]][0] * raw[syms[j]][max(seen)][0]
    col = lambda k, src=clue: np.array([f_(src.get(s, {}).get(k, "")) for s in syms])
    tech = on & (col("tech") == 1)
    tech[np.argsort(-np.where(tech, worth, -1))[100:]] = False
    lead = votes.back_sum(c, t, 126) * 100
    above = w["log"][t] - np.log(np.exp(w["log"][t - 199:t + 1]).mean(axis=0))
    news = np.mean([np.nan_to_num(ranks(col(k, fame), on), nan=0.5) for k in trio.NEWS], axis=0)
    funds = ranks(ranks(col("funds_in"), on) + ranks(col("funds_buying"), on), on)
    now = {s: newest(rep.get(s, ()), day) for s in np.array(syms)[tech]}
    read = tech & np.array([any(r["read"] for r in rep.get(s, ())) for s in syms])
    three = [ranks([(now.get(s) or {}).get(k, np.nan) if ok else np.nan for s, ok in zip(syms, read)], read) for k in ("beat", "speed", "asks")]
    with np.errstate(all="ignore"):
        import warnings
        warnings.simplefilter("ignore", RuntimeWarning)
        mix = np.nan_to_num(ranks(np.nanmean(np.stack(three), 0), read), nan=0.5)
    blocks = {"trend": filled(above, tech), "news": filled(news, tech), "funds": filled(funds, tech)}
    known = [x for x in blocks.values() if x is not None]
    base = np.mean(known, axis=0)
    key, recipe = (base * len(known) + mix) / (len(known) + 1), base.copy()
    z = np.flatnonzero(read)
    recipe[z[np.argsort(-key[z], kind="stable")]] = np.sort(base[z])[::-1]
    first = lambda x, k, ok: {int(i) for i in np.argsort(-np.where(ok & np.isfinite(x), x, -9), kind="stable")[:k] if ok[i] and np.isfinite(x[i])}
    clear = {"trend": blocks["trend"], "climb": filled(plain["climb"], tech), "research": filled(np.where(plain["research"] > 0, plain["research"], np.nan), tech), "news": blocks["news"], **{k: filled(col(k), tech) for k in ("speeding", "profit", "talk")}}
    lists = {"Climb's 30": first(third["climb"], 30, third["climb"] > 0), "Research's 30": first(third["research"], 30, third["research"] > 0), "Recipe's 10": first(recipe, 10, tech),
             **{f"top 10 by {k}": first(x, 10, tech) for k, x in clear.items() if x is not None}}
    got = np.array([sum(j in x for x in lists.values()) for j in range(n)], float)
    vote = np.where(tech & (got > 0), got + 0.5 * np.nan_to_num(ranks(recipe, tech), nan=0.5), np.nan)
    score = {"climb": third["climb"], "research": third["research"], "recipe": np.nan_to_num(recipe, nan=-1.0), "votes": np.nan_to_num(vote, nan=-1.0)}
    heat = {p: float(np.mean(lead[np.argsort(-score[p], kind="stable")[:10]])) for p in TECH}
    # 3 years against SPY: the part before the research files end, and what came since
    old, to = defaultdict(list), ""
    for r in market._read(YEARS3):
        old[r["ticker"]].append((r["from"], float(r["lead"])))
        to = r["to"]
    i0 = max((i for i, d in enumerate(w["days"]) if d <= to), default=0)
    gone = round((t - i0) / 21)
    far3 = np.array([(sorted(old[s])[min(gone, len(old[s]) - 1)][1] + (c[t, j] - c[i0, j]) * 100) if s in old else (c[t, j] - c[max(0, t - 500), j]) * 100 for j, s in enumerate(syms)])
    return {"day": day, "score": score, "heat": heat, "far": far3 >= FAR, "far3": far3, "tech": tech, "on": on, "lists": lists, "votes": got, "good": (ranks(col("good_money"), on) > 0.5) & (col("took_over") != 1), "reports": now, "count": count, "blocks": dict(blocks, report=np.where(read, mix, np.nan)), "lead": lead}


def choose(q, held, no, n, keep):
    """The held ones still among the best `keep`, then the best that may be bought."""
    order = [int(i) for i in np.argsort(-q, kind="stable") if q[i] > 0]
    stay = [i for i in order[:keep] if i in held][:n]
    return stay + [i for i in order if i not in held and not no[i]][:n - len(stay)]


def waiting_room(w, t, odd=()):
    """The 10 best of the bank and of the industry rule that have a price."""
    out = []
    for rule in ("finance", "industry"):
        mine = [r["ticker"] for r in market._read(SAFE) if r["rule"] == rule and r["ticker"] in w["index"] and w["real"][t][w["index"][r["ticker"]]] and r["ticker"] not in odd]          # odd: not bought, see collector/pickcheck.py
        out += mine[:10]
    return out


def new_jumps(x, w, t, rep, known, hot=None, odd=None, sure=None):
    """Forecast jumps not bought yet. As in the test (research/margins.py, five_fixes.py; the live code let go of a jump that had to wait, put right Dec 30, 2026): a jump counts until the company's NEXT report, for 126 trading days at most. While the recipe is hot it waits. It is bought 5 trading days after the first close with the report, or 5 after the first day the recipe is no longer hot.
    hot(t) says if the recipe was hot on another day (left out: only today is known)."""
    out, days = [], w["days"]
    if x["heat"]["recipe"] > HOT:
        return out
    for j in np.flatnonzero(x["tech"] & x["good"]):
        s = w["symbols"][j]
        r = next((q for q in reversed(rep.get(s, ())) if q["first_close"] < days[t]), None)
        if not r or not (r["meant"] >= 15 and r["asks"] >= 10) or (s, r["filed"]) in known or r["filed"] <= RUNNING_SINCE:
            continue
        if odd is not None and s in odd or sure is not None and not sure.get((s, r["filed"]), True):
            pickcheck.note(days[t], "forecast jump", [s], {s: (odd or {}).get(s) or ["jump: the sales read in its press release aren't confirmed yet, by the table's own number for a year ago or by the official report"]})
            continue                             # only waits: it can still be bought once the number is confirmed
        first = next(k for k, d in enumerate(days) if d >= r["first_close"])
        if t - first > HOLD:
            continue
        cool = next((k for k in range(first, t) if hot and not hot(k)), t if hot else first)
        after = trading_days(days[cool], (dt.date.fromisoformat(days[cool]) + dt.timedelta(20)).isoformat())
        start = after[min(LATE, len(after) - 1)]
        if start < days[t] and pickcheck.waited(s, r["filed"]):
            start = days[t]                      # its numbers had to be confirmed first: the time runs from now, else it would count as too late
        out.append({"ticker": s, "report": r["filed"], "growth_before": round(r["growth"], 1), "growth_meant": round(r["meant"], 1), "known_at": common.COLLECTED_AT, "buy_from": start, "days": HOLD})
    return out


def problem(w, t, x):
    age = lambda d: (dt.date.fromisoformat(w["days"][t]) - dt.date.fromisoformat(d)).days
    if x["count"] < 700:
        return f"only {x['count']} stocks have a known size"
    for path, col, what in ((pair.SIZE, "public", "company sizes"), (CLUES, "as_of", "slow clues"), (trio.FAME, "managers_to", "manager reports")):
        if age(max((r[col] for r in market._read(path)), default="2000-01-01")) > OLD_DAYS:
            return f"the {what} are too old"
    if age(max((r["filed"] for r in x["reports"].values() if r), default="2000-01-01")) > OLD_REPORTS:
        return "the company reports are too old"
    return None


# ---------------------------------------------------------------- the two accounts
def continued():
    """([its 28 small accounts], {version: {stock: share}}, the day that was) of K7 Continuation, as the test left them (research/k7_continue.py)."""
    seed, checks, asof = defaultdict(dict), {}, ""
    for r in market._read(CONTINUE):
        v = f"{r['part']} c{r['account']}"
        seed[v][r["stock"]], checks[v], asof = float(r["share"]), r["check"], r["asof"]
    return [{"key": v, "part": v.split()[0], "first": 21, "every": 21, "begin": checks[v]} for v in seed], dict(seed), asof


def replay(rows, jumps, days, val, spy, upto, versions=VERSIONS, seed=None, asof=None, zero=None, extra=None):
    """Plays the ledger through real closes. Every buy is a LOT that stays open until that small account has sold the stock.
    With a seed (K7 Continuation) it begins on `asof` with what the test owned, and on day `zero`, the first day of K7 Fresh, its money is set to the same $12,000, a quarter for each part, everything it owns then counted from that close.
    extra (K8): {"rows": its ledger, "versions": its small extra accounts, "seed": {version: [stocks]}}: stakes on top, paid for evenly by everything else."""
    todo, waiting, jumps = defaultdict(list), [], [dict(r) for r in jumps]
    for r in rows:
        d = prices.first_close(r["known_at"], days)
        (todo[d] if d and d <= upto else waiting).append(r)
    empty = {"subs": {}, "path": [], "line": {}, "open": {}, "closed": [], "jumps": {}, "waiting": waiting, "bet": {}}
    more, bet = defaultdict(list), {}                             # bet: {small extra account: {stock: dollars}}
    for r in (extra or {}).get("rows", ()):
        d = prices.first_close(r["known_at"], days)
        if d and d <= upto:
            more[d].append(r)
        else:
            waiting.append(dict(r, part="double", safe="", heat=""))
    each_bet = k8.EXTRA / len(extra["versions"]) if extra else 0
    if not todo and not seed:
        return empty
    start, end = days.index(asof) if seed else days.index(min(todo)), days.index(upto) + 1
    zero = start if not seed else days.index(zero) if zero in days[:end] else end
    each = {p: MONEY / len(PARTS) / sum(v["part"] == p for v in versions) for p in PARTS}
    subs = {v["key"]: {"part": v["part"], "idle": 0.0 if seed else each[v["part"]], "in": {s_: x * each[v["part"]] for s_, x in seed[v["key"]].items()} if seed else {}, "safe": {}} for v in versions}
    run, lots, closed, path, line = {}, {}, [], [], {k: [] for k in PARTS}
    worth = lambda p: p["idle"] + sum(p["in"].values()) + sum(p["safe"].values())
    part = lambda k: sum(worth(p) for p in subs.values() if p["part"] == k)
    grow = lambda h, t: {s: x * (val[s][t] / val[s][t - 1] if s in val and val[s][t - 1] > 0 else 1) for s, x in h.items()}
    times = lambda p, f: p.update({"in": {s: x * f for s, x in p["in"].items()}, "safe": {s: x * f for s, x in p["safe"].items()}, "idle": p["idle"] * f})

    rest = lambda: sum(worth(p) for p in subs.values()) + sum(x["usd"] for x in run.values())          # everything but the extras

    def pay_with(usd):
        """Takes usd (or gives it back) evenly from everything but the extras."""
        f = 1 - usd / rest()
        for p in subs.values():
            times(p, f)
        for x in run.values():
            x["usd"] *= f

    def swap(key, part_, old, new, t):
        """Opens and closes lots when a holding changes from old to new (dollars)."""
        for s in set(old) - set(new):
            lots_ = lots.pop((key, s), None)
            if lots_:
                closed.append(dict(lots_, out=t, usd_out=old[s]))
        for s in set(new) - set(old):
            lots[key, s] = {"part": part_, "stock": s, "in": t, "usd": new[s]}

    def double(t):
        """K8's checks that fill today: every stock of the list to its 5% (shared by the small extra accounts), the others sold."""
        for r in sorted(more.get(days[t], ()), key=lambda r: r["date"]):
            old, total = bet.get(r["version"], {}), rest() + sum(sum(b.values()) for b in bet.values())
            new = {s: each_bet * total for s in r["stocks"].split() if s in val}
            net = sum(new.values()) - sum(old.values())
            traded = sum(abs(new.get(s, 0) - old.get(s, 0)) for s in set(new) | set(old)) + abs(net)
            swap(r["version"], "double", old, new, t)
            pay_with(net + COST * traded)
            bet[r["version"]] = new

    if extra and seed:
        bet = {v: {s: each_bet * MONEY for s in stocks} for v, stocks in extra["seed"].items()}
        pay_with(sum(sum(b.values()) for b in bet.values()))
    for t in range(start, end):
        before = {k: part(k) for k in PARTS}
        if t > start:
            bet = {v: grow(b, t) for v, b in bet.items()}
            for p in subs.values():
                p["idle"] *= spy[t] / spy[t - 1]
                p["in"], p["safe"] = grow(p["in"], t), grow(p["safe"], t)
            for s in run:
                run[s]["usd"] *= val[s][t] / val[s][t - 1] if s in val and val[s][t - 1] > 0 else 1
        for r in sorted(todo.get(days[t], ()), key=lambda r: r["date"]):
            p, picks, safe = subs[r["version"]], r["stocks"].split(), r["safe"].split()
            total = worth(p)
            if p["part"] in TECH:
                ten = total * (0.5 if safe else 1.0)
                f = ten / sum(p["in"].values()) if p["in"] else 0
                want = {s: min(p["in"][s] * f, CAP * ten) for s in picks if s in p["in"]}
                fresh = [s for s in picks if s not in want] or [s for s in want if want[s] < CAP * ten * 0.999]
                left = ten - sum(want.values())
                for s in fresh:
                    want[s] = want.get(s, 0) + left / len(fresh)
                room = {s: (total - ten) / len(safe) for s in safe}
            else:
                want, room = {s: total / BIG[p["part"]][0] for s in picks}, {}
            idle = max(total - sum(want.values()) - sum(room.values()), 0.0)
            traded = sum(abs(want.get(s, 0) - p["in"].get(s, 0)) for s in set(want) | set(p["in"])) + sum(abs(room.get(s, 0) - p["safe"].get(s, 0)) for s in set(room) | set(p["safe"]))
            cut = 1 - COST * traded / total
            want, room = {s: x * cut for s, x in want.items()}, {s: x * cut for s, x in room.items()}
            swap(r["version"], p["part"], p["in"], want, t)
            swap(r["version"] + " safe", "waiting", p["safe"], room, t)
            p.update({"in": want, "safe": room, "idle": idle * cut})
        if t < zero:
            double(t)
            continue
        if seed and t == zero:
            now_, had = {k: part(k) for k in PARTS}, sum(sum(b.values()) for b in bet.values())
            left = 1 - had / (had + rest())                       # the extras keep their share of the money
            bet = {v: {s: x * MONEY / (had + rest()) for s, x in b.items()} for v, b in bet.items()}
            for p in subs.values():
                times(p, MONEY * left / len(PARTS) / now_[p["part"]])
            closed.clear()
            lots.clear()
            for key, p in subs.items():
                for tail, where, kind in (("", "in", p["part"]), (" safe", "safe", "waiting")):
                    lots.update({(key + tail, s): {"part": kind, "stock": s, "in": t, "usd": x, "took": True} for s, x in p[where].items()})
            lots.update({(v, s): {"part": "double", "stock": s, "in": t, "usd": x, "took": True} for v, b in bet.items() for s, x in b.items()})
            before = {k: part(k) for k in PARTS}
        for k in PARTS:
            line[k].append((days[t], (line[k][-1][1] if line[k] else 1.0) * part(k) / before[k]))
        scale = lambda f: [times(p, f) for p in subs.values()]
        for s in [s for s in run if t >= run[s]["until"]]:
            j, base = run.pop(s), sum(worth(p) for p in subs.values())
            lot = lots.pop(("jump", s))
            closed.append(dict(lot, out=t, usd_out=j["usd"]))
            scale(1 + j["usd"] * (1 - COST) / base)
        for r in jumps:
            d = prices.first_close(r["known_at"], days)
            if not d or days[t] < d or days[t] < r["buy_from"] or r.get("done") or r["ticker"] not in val:
                continue
            if r["ticker"] in run or len(run) >= MOST:                                # six are held, or this company already: it is let go, as in the test
                r["done"] = True
                continue
            i = next((k for k, x in enumerate(days) if x >= r["buy_from"]), t)
            until = i + int(r["days"])
            if t - i > 10 and r["buy_from"] > RUNNING_SINCE or t >= until:           # came in too late to be bought
                r["done"] = True
                continue
            base = sum(worth(p) for p in subs.values())
            usd = JUMP * (base + sum(x["usd"] for x in run.values()))
            scale(1 - usd / base)
            run[r["ticker"]], r["done"] = {"usd": usd * (1 - COST), "until": until, "row": r}, True
            lots["jump", r["ticker"]] = {"part": "jump", "stock": r["ticker"], "in": t, "usd": usd}
        if t > zero and (t - zero) % EVEN == 0:
            now_ = {k: part(k) for k in PARTS}
            total = sum(now_.values())
            cut = 1 - COST * sum(abs(total / len(PARTS) - x) for x in now_.values()) / total
            for p in subs.values():
                times(p, total / len(PARTS) / now_[p["part"]] * cut)
        double(t)
        path.append((days[t], rest() + sum(sum(b.values()) for b in bet.values())))
    return {"subs": subs, "path": path, "line": line, "open": lots, "closed": closed, "jumps": run, "waiting": waiting, "bet": bet}


def test_curve():
    """The test on the past, one point a week: [[day, K7, SPY], ...] as growth of $1."""
    p = os.path.join(common.ROOT if hasattr(common, "ROOT") else os.path.dirname(common.DATA), "research", "k7_curves.csv.xz")
    with lzma.open(p, "rt", encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    return [[x["day"], round(float(x["K7"]), 3), round(float(x["SPY"]), 3)] for x in r[::5] + [r[-1]]]


def predicted():
    """What the past says: the average lead over SPY after 3, 6 and 12 months, of one that kept running and one started from zero, on 52 days (research/k7_fresh.py)."""
    rows = market._read(os.path.join(os.path.dirname(common.DATA), "research", "k7_fresh.csv"))
    lead = lambda who, w: round(float(np.mean([float(r[f"{who} {w}"]) - float(r[f"SPY {w}"]) for r in rows])), 1)
    return [{"days": n, "label": w, "fresh": lead("fresh", w), "continued": lead("kept", w)} for n, w in ((63, "3 months"), (126, "6 months"), (252, "12 months"))]


def write_sources(ledgers, day, raw):
    """data/paper/picks_sources.csv: where every number behind a new pick of `day` came from."""
    new = defaultdict(set)
    for k, rows in ledgers.items():
        if k == "jumps":
            for r in rows:
                if r["known_at"][:10] >= day:
                    new[r["ticker"]].add("forecast jump")
            continue
        by = defaultdict(list)
        for r in sorted(rows, key=lambda r: r["date"]):
            by[r["version"]].append(r)
        for v, rs in by.items():
            if rs[-1]["date"] == day:
                before = set(rs[-2]["stocks"].split()) if len(rs) > 1 else set()
                for s in rs[-1]["stocks"].split() + (rs[-1].get("safe") or "").split():
                    if s not in before:
                        new[s].add("double down" if k.endswith("8") else rs[-1].get("part", ""))
    have = {(r["date"], r["ticker"]) for r in market._read(pickcheck.SOURCES)}
    todo = {s: sorted(v) for s, v in new.items() if (day, s) not in have}
    if todo:
        market._append(pickcheck.SOURCES, pickcheck.SOURCE_COLUMNS, pickcheck.sources(day, todo, raw))


RANKS = None          # the ranking of the newest day, for the website; made by build()


def build():
    """Records the checks that are due for the accounts and plays them: docs/data/k7.json = K7 Fresh, k7_continued.json = K7 Continuation, k8.json = K8 Fresh, k8_continued.json = K8 Continuation."""
    mine = {"fresh": market._read(LEDGER), "continued": market._read(LEDGER2), "fresh8": market._read(k8.LEDGER), "continued8": market._read(k8.LEDGER2)}
    (_, w, days, spy, qqq, ready, _, _), raw = load(sum(mine.values(), []) + [{"date": START, "stocks": " ".join({r["stock"] for r in market._read(CONTINUE)})}])
    now_called = {**{r["ticker"]: r["name"] for r in market._read(MORE)}, **{s: r["name"] for s, r in votes.listed().items()}}
    mine = {k: votes.today_names(rows, now_called) for k, rows in mine.items()}          # a company that changed its ticker
    jumps, rep, day, seen = market._read(JUMPS), reports(), days[ready], {}
    versions2, seed, asof = continued()
    versions8, seed8 = k8.continued()
    looked = lambda t: seen[t] if t in seen else seen.setdefault(t, look(w, t, raw, rep))
    x = looked(ready)
    why = problem(w, ready, x)
    odd, sure = {}, {}                           # stocks with a number that can't be trusted yet: not bought until it is right (collector/pickcheck.py, since Dec 30, 2026)
    if not why:
        try:
            odd = pickcheck.odd(day, w["symbols"], raw)
            sure = pickcheck.confirmed(day)
        except Exception as e:
            why = f"the check of the numbers didn't work ({type(e).__name__} {e})"

    def decide(v, held, t, known_at, safe=()):
        x, p = looked(t), v["part"]
        no = x["far"] if p != "research" else np.zeros(len(x["far"]), bool)
        hot = p in TECH and x["heat"][p] > HOT
        mine_ = {w["index"][s] for s in held if s in w["index"]}
        if t == ready and odd:
            free = choose(x["score"][p], mine_, no, *BIG[p])
            no = no | np.array([s in odd for s in w["symbols"]])
            passed = [w["symbols"][i] for i in free if no[i] and i not in mine_]
            pickcheck.note(day, p, passed, odd)
        no_room = {s for s in odd if s not in safe} if t == ready else set()          # one already waiting there stays
        room = waiting_room(w, t, no_room) if hot else []
        if hot and no_room:
            pickcheck.note(day, "waiting room", [s for s in waiting_room(w, t) if s in no_room], odd)
        return {"date": days[t], "known_at": known_at, "part": p, "version": v["key"], "stocks": " ".join(w["symbols"][i] for i in choose(x["score"][p], mine_, no, *BIG[p])), "safe": " ".join(room), "heat": round(x["heat"][p], 1) if p in TECH else ""}

    def agree(v, held, t, known_at, safe=()):
        got, all_ = k8.pick(looked(t), {w["index"][s] for s in odd if s in w["index"] and s not in held} if t == ready else ())
        names = lambda js: " ".join(w["symbols"][j] for j in js)
        return {"date": days[t], "known_at": known_at, "version": v["key"], "stocks": names(got), "agree": names(all_)}

    def record(rows, versions, path, begins, t, known_at, seed=None, decide=decide, columns=COLUMNS):
        new = []
        for v in versions:
            done = sorted((r for r in rows if r["version"] == v["key"]), key=lambda r: r["date"])
            begin = v.get("begin") or begins or days[t]
            if votes.due(v, ([begin] if "begin" in v else []) + [r["date"] for r in done], begin, days[t]):
                new.append(decide(v, done[-1]["stocks"].split() if done else (seed or {}).get(v["key"], ()), t, known_at, (done[-1].get("safe") or "").split() if done else ()))
        market._append(path, columns, new)
        rows += new

    if not why and day >= max(max((r["date"] for r in mine["fresh"]), default=""), START):
        if versions2 and not mine["continued"]:                  # the checks between the test's last day and now, on the closes of those days
            for t in range(days.index(asof) + 1, ready):
                record(mine["continued"], versions2, LEDGER2, None, t, days[t] + "T23:00:00Z", seed)
        record(mine["fresh"], VERSIONS, LEDGER, min((r["date"] for r in mine["fresh"]), default=None), ready, common.COLLECTED_AT)
        record(mine["continued"], versions2, LEDGER2, None, ready, common.COLLECTED_AT, seed)
        if not mine["continued8"]:
            for t in range(days.index(asof) + 1, ready):
                record(mine["continued8"], versions8, k8.LEDGER2, None, t, days[t] + "T23:00:00Z", None, agree, k8.COLUMNS)
        record(mine["fresh8"], k8.VERSIONS, k8.LEDGER, min((r["date"] for r in mine["fresh8"]), default=None), ready, common.COLLECTED_AT, None, agree, k8.COLUMNS)
        record(mine["continued8"], versions8, k8.LEDGER2, None, ready, common.COLLECTED_AT, None, agree, k8.COLUMNS)
        fresh = [] if jumps else [{"ticker": s, "report": next((r["filed"] for r in reversed(rep.get(s, ())) if r["filed"] <= RUNNING_SINCE), ""), "growth_before": "", "growth_meant": "", "known_at": common.COLLECTED_AT, "buy_from": RUNNING_SINCE, "days": HOLD} for s in sorted(RUNNING)]
        for r in fresh:
            q = next((q for q in reversed(rep.get(r["ticker"], ())) if q["filed"] == r["report"]), None)
            if q:
                r["growth_before"], r["growth_meant"] = round(q["growth"], 1), round(q["meant"], 1)
        fresh += new_jumps(x, w, ready, rep, {(r["ticker"], r["report"]) for r in jumps + fresh}, lambda k: looked(k)["heat"]["recipe"] > HOT, odd, sure)
        market._append(JUMPS, JUMP_COLUMNS, fresh)
        jumps += fresh
        try:
            write_sources({**mine, "jumps": jumps}, day, raw)
        except Exception as e:                   # only the notes: the pages have to be built
            print(f"::warning::where the numbers came from couldn't be written down: {type(e).__name__} {e}")
        try:
            ranking.save(x, w, BIG, odd, waiting_room(w, ready))
        except Exception as e:                   # only the notes for the check at the end of March
            print(f"::warning::the lists of the day couldn't be written down: {type(e).__name__} {e}")
    val = {s: w["val"][:, j] for s, j in w["index"].items()}
    about = {**{r["ticker"]: {"name": r["name"], "id": "K7:" + r["ticker"]} for r in market._read(MORE)}, **votes.listed()}
    zero = min((d for d in (prices.first_close(r["known_at"], days) for r in mine["fresh"]) if d and d <= day), default=None)
    e8 = {"fresh": {"rows": mine["fresh8"], "versions": k8.VERSIONS}, "continued": {"rows": mine["continued8"], "versions": versions8, "seed": seed8}}
    kinds = [("fresh", None), ("continued", None), ("fresh", e8["fresh"]), ("continued", e8["continued"])]
    play = lambda k, e: replay(mine[k], jumps, days, val, spy, day, *((VERSIONS, None, None, None) if k == "fresh" else (versions2, seed, asof, zero)), e)
    all_ = [(k, e, play(k, e)) for k, e in kinds]
    fame, clue, size = market._read(trio.FAME), market._read(CLUES), market._read(pair.SIZE)
    more = {"heat": {k: round(float(v), 2) for k, v in x["heat"].items()}, "problem": why,
            "fresh": {"prices": day, "reports": max((r["filed"] for r in x["reports"].values() if r), default=""), "news": fame[0]["news_to"], "managers": fame[0]["managers_to"], "sizes": max(r["public"] for r in size), "clues": clue[0]["as_of"]}}
    about8 = {"double": k8.EXTRA * 100, "agree": [w["symbols"][j] for j in k8.pick(x)[1]], "agreed_on": day}
    said = {False: predicted(), True: k8.predicted()}
    global RANKS
    RANKS = ranking.page(x, w, BIG, odd, about, *map(set, k8.pick(x, {w["index"][s] for s in odd if s in w["index"]})))
    return tuple(dict(page(a, mine[k], jumps, w, days, spy, qqq, ready, val, about, VERSIONS if k == "fresh" else versions2, seed if k == "continued" else {}, e), **more, predicted=said[bool(e)], **(about8 if e else {})) for k, e, a in all_)


def page(a, rows, jumps, w, days, spy, qqq, ready, val, about, versions, seed, extra=None):
    """One account as the website reads it."""
    day, r2 = days[ready], lambda v: round(float(v), 2)
    name = lambda s: {"t": s, "n": about.get(s, {}).get("name", ""), "id": about.get(s, {}).get("id", "")}
    total, start = (a["path"][-1][1], a["path"][0][0]) if a["path"] else (MONEY, None)
    ret = lambda arr, i, k: (arr[k] / arr[i] - 1) * 100
    lines = {"k7": [[d, r2((v / MONEY - 1) * 100)] for d, v in a["path"]]}
    if start:
        i0 = days.index(start)
        for k, arr in (("spy", spy), ("qqq", qqq)):
            lines[k] = [[days[i], r2(ret(arr, i0, i))] for i in range(i0, ready + 1)]
        lines.update({k: [[d, r2((v - 1) * 100)] for d, v in a["line"][k]] for k in PARTS})
    # one move = one stock bought by one part on one day (and sold on one day), however many of the small accounts did it
    moves = defaultdict(lambda: {"usd": 0.0, "k": 0, "took": False})
    for l in list(a["open"].values()) + a["closed"] if start else []:
        m = moves[l["stock"], l["part"], l["in"], l.get("out")]
        m["usd"] += l["usd"]
        m["k"] += 1
        m["took"] |= l.get("took", False)
    done = []
    for (s, p, i, o), m in moves.items():
        e = o if o is not None else ready
        done.append(dict(name(s), part=p, bought=days[i], sold=days[o] if o is not None else None, usd=r2(m["usd"]), of=m["k"], took=m["took"], ret=r2(ret(val[s], i, e) if s in val else 0.0), spy=r2(ret(spy, i, e)), qqq=r2(ret(qqq, i, e))))
    done.sort(key=lambda m: (m["sold"] or m["bought"], m["bought"], m["usd"]), reverse=True)
    # what it owns, one line a stock
    money, cost = defaultdict(lambda: defaultdict(float)), defaultdict(list)
    for p in a["subs"].values():
        for s, v in p["in"].items():
            money[s][p["part"]] += v
        for s, v in p["safe"].items():
            money[s]["waiting"] += v
    for s, j in a["jumps"].items():
        money[s]["jump"] += j["usd"]
    for b in a["bet"].values():
        for s, v in b.items():
            money[s]["double"] += v
    for l in a["open"].values():
        cost[l["stock"]].append((l["usd"], l["in"]))
    held, orders = [], defaultdict(lambda: defaultdict(float))
    for s, by in money.items() if start else []:
        c = cost[s]
        q = sum(u for u, _ in c) or 1
        av = lambda arr: sum(u * ret(arr, i, ready) for u, i in c) / q
        held.append(dict(name(s), usd=r2(sum(by.values())), share=r2(sum(by.values()) / total * 100), parts={k: r2(v / total * 100) for k, v in by.items()}, since=days[min(i for _, i in c)], ret=r2(av(val[s])) if s in val else 0.0, spy=r2(av(spy)), qqq=r2(av(qqq)), day=r2(ret(val[s], ready - 1, ready)) if s in val else 0.0))
    held.sort(key=lambda h: -h["usd"])
    was = lambda r: (sorted((q for q in rows if q["version"] == r["version"] and q["date"] < r["date"]), key=lambda q: q["date"]) or [{"stocks": " ".join(seed.get(r["version"], ()))}])[-1]["stocks"].split()
    if not start:                                               # nothing filled yet: what it will own at the next close, in % of the money
        n_j = len([r for r in jumps if r["buy_from"] <= day][:MOST])
        left, each = (1 - JUMP * n_j) * 100, {p: sum(v["part"] == p for v in versions) * len(PARTS) for p in PARTS}
        due = {r["version"]: r for r in a["waiting"]}
        bets = {v["key"]: due[v["key"]]["stocks"].split() if v["key"] in due else [*a["bet"].get(v["key"], {})] for v in extra["versions"]} if extra else {}
        doubled, rest_ = defaultdict(float), 1 - sum(len(b) for b in bets.values()) * k8.EXTRA / max(len(bets), 1)
        for b in bets.values():
            for s in b:
                doubled[s] += k8.EXTRA * 100 / len(bets)
        for key, p in a["subs"].items() if seed else []:
            r, t_ = due.get(key), p["idle"] + sum(p["in"].values()) + sum(p["safe"].values())
            now_ = {s: v / t_ for s, v in p["in"].items()}
            if r:
                picks, n = r["stocks"].split(), BIG[p["part"]][0]
                stay = {s: now_[s] if p["part"] in TECH else 1 / n for s in picks if s in now_}
                fresh = [s for s in picks if s not in stay]
                now_ = {**stay, **{s: (1 - sum(stay.values())) / len(fresh) for s in fresh}} if fresh else stay
            for s, v in now_.items():
                orders[s][p["part"]] += v * left / each[p["part"]]
            for s, v in ({} if r else p["safe"]).items():
                orders[s]["waiting"] += v / t_ * left / each[p["part"]]
        for r in [r for r in a["waiting"] if r["part"] != "double"] if not seed else []:
            for s in r["stocks"].split():
                orders[s][r["part"]] += left / each[r["part"]] * (0.5 if r["safe"] else 1) / BIG[r["part"]][0]
            for s in r["safe"].split():
                orders[s]["waiting"] += left / each[r["part"]] * 0.5 / len(r["safe"].split())
        for r in jumps[:n_j]:
            orders[r["ticker"]]["jump"] += JUMP * 100
        for s, by in orders.items():
            for k in by:
                by[k] *= rest_
        for s, v in doubled.items():
            orders[s]["double"] += v
    else:
        for r in a["waiting"]:
            old = set(was(r)) if r["part"] != "double" else set(a["bet"].get(r["version"], {}))
            for s in set(r["stocks"].split()) ^ old:
                orders[s]["sell " + r["part"] if s in old else r["part"]] += 1
    orders = sorted((dict(name(s), share=r2(sum(by.values())), parts=sorted(by)) for s, by in orders.items()), key=lambda o: (-o["share"], o["t"]))
    begin = min((r["date"] for r in rows), default=None)
    if extra:
        rows, versions, begin = rows + extra["rows"], versions + extra["versions"], begin or min((r["date"] for r in extra["rows"]), default=None)
    checks = [votes.next_check(v, ([v["begin"]] if "begin" in v else []) + [r["date"] for r in rows if r["version"] == v["key"]], v.get("begin") or begin, day) for v in versions] if rows else []
    soon = lambda j: days[j["until"]] if j["until"] < len(days) else trading_days(day, (dt.date.fromisoformat(day) + dt.timedelta(260)).isoformat())[j["until"] - ready]
    return {"through": day, "start": start, "money": MONEY, "value": r2(total), "parts": PARTS, "hot": HOT, "lines": lines, "held": held, "moves": done, "orders": orders, "next": min(checks) if checks else None,
            "jumps": [{"t": s, "until": soon(j), "before": f_(j["row"]["growth_before"]), "meant": f_(j["row"]["growth_meant"])} for s, j in a["jumps"].items()] if start else []}


def check():
    """The live code against the test on the last day the research files know: how many of the picks are the same?"""
    want = {r["part"]: r for r in market._read(P("labels", "k7_test_lists.csv"))}
    (_, w, days, *_), raw = load([])
    t, new = days.index(want["climb"]["day"]), {"FB": "META", "SQ": "XYZ"}
    x = look(w, t, raw, reports())
    for p, r in want.items():
        b, n = [new.get(s, s) for s in r["stocks"].split()], BIG[p][0]
        a = [w["symbols"][i] for i in np.argsort(-x["score"][p], kind="stable")[:len(b)]]
        print(f"{p:9} same of the best {n}: {len(set(a[:n]) & set(b[:n]))}, of the best {len(b)}: {len(set(a) & set(b))} | heat live {x['heat'].get(p, 0):.1f} test {r['heat'] or '-'} | only live {[s for s in a[:n] if s not in b[:n]]} only test {[s for s in b[:n] if s not in a[:n]]}")
    print("too far:", [w["symbols"][i] for i in np.flatnonzero(x["far"] & x["tech"])])


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["check"]:
        check()
    else:
        for p in build():
            print({k: v for k, v in p.items() if k not in ("held", "lines", "moves", "orders")}, len(p["orders"]), [(o["t"], o["share"], o["parts"]) for o in p["orders"][:30]])
