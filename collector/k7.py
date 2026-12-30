"""K7 on pretend money, the account on the website. Started Dec 29, 2026. Plain Python, no AI, no real money. The rules in words: WHERE_WE_ARE.md, as an equation: K7_FORMULA.md, tested in research/k7_today.py.

FOUR PARTS, a quarter each: climb and research (30 stocks each, the same as collector/trio.py), recipe and votes (10 of the 100 biggest tech companies each). On top up to six FORECAST JUMPS, 5% of the money each, for 126 trading days.
THREE START DAYS. Every part is three small accounts that all buy on the first day and then check every 21 trading days, a week apart, so one lucky or unlucky day decides less. Decided from one day's closes, filled at the first close after the tracker had them, 0.15% of all that is traded.
SAFETY. Recipe and votes: half the money waits in 10 bank and 10 industry stocks while the part's ten best are on average more than 25 points ahead of SPY over 126 days. No new buy of a stock that did 4.5 times SPY over 3 years. Recipe and votes let winners grow, up to 25% of the ten.

WHAT IS DAILY: prices, SPY, QQQ. WHAT IS SLOW and made by hand from the research files, about every three months: company_size.csv, company_fame.csv, k7_clues.csv, k7_three_years.csv, k7_safe.csv (research/k7_clues.py) and the report numbers. If they get too old it stops deciding and says so.
SMALL DIFFERENCES TO THE TEST. Three start days in place of seven. A forecast jump runs with its price in place of being set back to 5% every day. News and managers are as old as company_fame.csv.

  data/paper/k7.csv          one row per small account and check, never changed afterwards
  data/paper/k7_jumps.csv    one row per forecast jump
"""
import csv
import glob
import datetime as dt
import lzma
import os
from collections import defaultdict

import numpy as np

from collector import common, market, pair, prices, trio, votes
from collector.health import trading_days

P = lambda *a: os.path.join(common.DATA, *a)
MORE = P("labels", "k7_more.csv")                 # companies among the 1,000 biggest that no tracked fund owns: size, research spending, news, managers (research/k7_clues.py)
FILES = (votes.HISTORY[1], P("market", "history", "us_stocks_2y_k7.csv.xz"))
LEDGER, JUMPS = P("paper", "k7.csv"), P("paper", "k7_jumps.csv")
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
FRESH, OLD_DAYS, OLD_REPORTS = 84, 240, 150        # a report counts for 84 trading days
# K7's forecast jumps that were running when the account began: bought by the test on Nov 10, 2026. It takes them over for the rest of their time.
RUNNING = {"AMAT", "ALAB", "DELL", "MTSI", "MPWR", "PLTR"}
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
    out = defaultdict(list)
    for folder, read in (("report_numbers_script", True), ("report_numbers", False)):
        for p in sorted(glob.glob(P("labels", folder, "*.csv"))):
            name = os.path.basename(p)[:-4]
            ticker = next((size[c.zfill(10)] for c in who.get(name, ()) if c.zfill(10) in size), None)
            if not ticker:
                continue
            past, before = [], np.nan
            for r in market._read(p):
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


def waiting_room(w, t):
    """The 10 best of the bank and of the industry rule that have a price."""
    out = []
    for rule in ("finance", "industry"):
        mine = [r["ticker"] for r in market._read(SAFE) if r["rule"] == rule and r["ticker"] in w["index"] and w["real"][t][w["index"][r["ticker"]]]]
        out += mine[:10]
    return out


def new_jumps(x, w, t, rep, known):
    """Companies whose newest report has the jump, not bought for it yet."""
    out = []
    if x["heat"]["recipe"] > HOT:
        return out
    for j in np.flatnonzero(x["tech"] & x["good"]):
        s = w["symbols"][j]
        r = x["reports"].get(s)
        if r and r["filed"] > RUNNING_SINCE and r["meant"] >= 15 and r["asks"] >= 10 and (s, r["filed"]) not in known:
            after = trading_days(r["first_close"], (dt.date.fromisoformat(r["first_close"]) + dt.timedelta(20)).isoformat())
            out.append({"ticker": s, "report": r["filed"], "growth_before": round(r["growth"], 1), "growth_meant": round(r["meant"], 1), "known_at": common.COLLECTED_AT, "buy_from": after[min(LATE, len(after) - 1)], "days": HOLD})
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


# ---------------------------------------------------------------- the account
def replay(rows, jumps, days, val, spy, upto):
    """Plays the ledger through real closes. Every buy is a LOT that stays open until that small account has sold the stock."""
    todo, waiting = defaultdict(list), []
    for r in rows:
        d = prices.first_close(r["known_at"], days)
        (todo[d] if d and d <= upto else waiting).append(r)
    empty = {"subs": {}, "path": [], "line": {}, "open": {}, "closed": [], "jumps": {}, "waiting": waiting}
    if not todo:
        return empty
    start, end = days.index(min(todo)), days.index(upto) + 1
    subs = {v["key"]: {"part": v["part"], "idle": MONEY / len(VERSIONS), "in": {}, "safe": {}} for v in VERSIONS}
    run, lots, closed, path, line = {}, {}, [], [], {k: [] for k in PARTS}
    worth = lambda p: p["idle"] + sum(p["in"].values()) + sum(p["safe"].values())
    part = lambda k: sum(worth(p) for p in subs.values() if p["part"] == k)
    grow = lambda h, t: {s: x * (val[s][t] / val[s][t - 1] if s in val and val[s][t - 1] > 0 else 1) for s, x in h.items()}

    def swap(key, part_, old, new, t):
        """Opens and closes lots when a holding changes from old to new (dollars)."""
        for s in set(old) - set(new):
            lots_ = lots.pop((key, s), None)
            if lots_:
                closed.append(dict(lots_, out=t, usd_out=old[s]))
        for s in set(new) - set(old):
            lots[key, s] = {"part": part_, "stock": s, "in": t, "usd": new[s]}

    for t in range(start, end):
        before = {k: part(k) for k in PARTS}
        if t > start:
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
        for k in PARTS:
            line[k].append((days[t], (line[k][-1][1] if line[k] else 1.0) * part(k) / before[k]))

        def scale(f):
            for p in subs.values():
                p.update({"in": {s: x * f for s, x in p["in"].items()}, "safe": {s: x * f for s, x in p["safe"].items()}, "idle": p["idle"] * f})
        for s in [s for s in run if t >= run[s]["until"]]:
            j, base = run.pop(s), sum(worth(p) for p in subs.values())
            lot = lots.pop(("jump", s))
            closed.append(dict(lot, out=t, usd_out=j["usd"]))
            scale(1 + j["usd"] * (1 - COST) / base)
        for r in jumps:
            d = prices.first_close(r["known_at"], days)
            if not d or days[t] < d or days[t] < r["buy_from"] or r.get("done") or r["ticker"] in run or len(run) >= MOST or r["ticker"] not in val:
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
        if t > start and (t - start) % EVEN == 0:
            now_ = {k: part(k) for k in PARTS}
            total = sum(now_.values())
            cut = 1 - COST * sum(abs(total / len(PARTS) - x) for x in now_.values()) / total
            for p in subs.values():
                g = total / len(PARTS) / now_[p["part"]] * cut
                p.update({"in": {s: x * g for s, x in p["in"].items()}, "safe": {s: x * g for s, x in p["safe"].items()}, "idle": p["idle"] * g})
        path.append((days[t], sum(worth(p) for p in subs.values()) + sum(x["usd"] for x in run.values())))
    return {"subs": subs, "path": path, "line": line, "open": lots, "closed": closed, "jumps": run, "waiting": waiting}


def test_curve():
    """The test on the past, one point a week: [[day, K7, SPY], ...] as growth of $1."""
    p = os.path.join(common.ROOT if hasattr(common, "ROOT") else os.path.dirname(common.DATA), "research", "k7_curves.csv.xz")
    with lzma.open(p, "rt", encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    return [[x["day"], round(float(x["K7"]), 3), round(float(x["SPY"]), 3)] for x in r[::5] + [r[-1]]]


def build(example=None):
    """Records the checks that are due, plays the account, and returns docs/data/k7.json. example = (rows, jumps): only plays those, records nothing (for checks)."""
    (rows, w, days, spy, qqq, ready, _, _), raw = load(example[0] if example else market._read(LEDGER))
    jumps, rep = example[1] if example else market._read(JUMPS), reports()
    x = look(w, ready, raw, rep)
    why, day, r2 = problem(w, ready, x), days[ready], lambda v: round(float(v), 2)
    begin, last = min((r["date"] for r in rows), default=None), max((r["date"] for r in rows), default="")
    if not example and not why and day >= max(last, START):
        new, room = [], waiting_room(w, ready)
        for v in VERSIONS:
            mine = sorted((r for r in rows if r["version"] == v["key"]), key=lambda r: r["date"])
            if not votes.due(v, [r["date"] for r in mine], begin or day, day):
                continue
            p, held = v["part"], {w["index"][s] for s in (mine[-1]["stocks"].split() if mine else []) if s in w["index"]}
            no = x["far"] if p != "research" else np.zeros(len(x["far"]), bool)
            hot = p in TECH and x["heat"][p] > HOT
            new.append({"date": day, "known_at": common.COLLECTED_AT, "part": p, "version": v["key"], "stocks": " ".join(w["symbols"][i] for i in choose(x["score"][p], held, no, *BIG[p])), "safe": " ".join(room) if hot else "", "heat": round(x["heat"][p], 1) if p in TECH else ""})
        market._append(LEDGER, COLUMNS, new)
        rows += new
        fresh = [] if rows and jumps else [{"ticker": s, "report": next((r["filed"] for r in reversed(rep.get(s, ())) if r["filed"] <= RUNNING_SINCE), ""), "growth_before": "", "growth_meant": "", "known_at": common.COLLECTED_AT, "buy_from": RUNNING_SINCE, "days": HOLD} for s in sorted(RUNNING)]
        for r in fresh:
            q = next((q for q in reversed(rep.get(r["ticker"], ())) if q["filed"] == r["report"]), None)
            if q:
                r["growth_before"], r["growth_meant"] = round(q["growth"], 1), round(q["meant"], 1)
        fresh += new_jumps(x, w, ready, rep, {(r["ticker"], r["report"]) for r in jumps + fresh})
        market._append(JUMPS, JUMP_COLUMNS, fresh)
        jumps += fresh
    val = {s: w["val"][:, j] for s, j in w["index"].items()}
    a = replay(rows, jumps, days, val, spy, day)
    about, ix = {**{r["ticker"]: {"name": r["name"], "id": "K7:" + r["ticker"]} for r in market._read(MORE)}, **votes.listed()}, w["index"]
    name = lambda s: {"t": s, "n": about.get(s, {}).get("name", ""), "id": about.get(s, {}).get("id", "")}
    total, start = (a["path"][-1][1], a["path"][0][0]) if a["path"] else (MONEY, None)
    ret = lambda arr, i, k: (arr[k] / arr[i] - 1) * 100
    lines = {"k7": [[d, r2((v / MONEY - 1) * 100)] for d, v in a["path"]]}
    if start:
        i0 = days.index(start)
        for k, arr in (("spy", spy), ("qqq", qqq)):
            lines[k] = [[days[i], r2(ret(arr, i0, i))] for i in range(i0, ready + 1)]
        lines.update({k: [[d, r2((v - 1) * 100)] for d, v in a["line"][k]] for k in PARTS})
    # one move = one stock bought by one part on one day (and sold on one day), however many of the three small accounts did it
    moves = defaultdict(lambda: {"usd": 0.0, "k": 0})
    for l in list(a["open"].values()) + a["closed"]:
        m = moves[l["stock"], l["part"], l["in"], l.get("out")]
        m["usd"] += l["usd"]
        m["k"] += 1
    done = []
    for (s, p, i, o), m in moves.items():
        e = o if o is not None else ready
        v = ret(val[s], i, e) if s in val else 0.0
        done.append(dict(name(s), part=p, bought=days[i], sold=days[o] if o is not None else None, usd=r2(m["usd"]), of=m["k"], ret=r2(v), spy=r2(ret(spy, i, e)), qqq=r2(ret(qqq, i, e)), price=r2(list(raw[s].values())[-1][0]) if s in raw and raw[s] else None))
    done.sort(key=lambda m: (m["sold"] or m["bought"], m["bought"], m["usd"]), reverse=True)
    # what it owns, one line a stock
    money, cost, since = defaultdict(lambda: defaultdict(float)), defaultdict(list), {}
    for key, p in a["subs"].items():
        for s, v in p["in"].items():
            money[s][p["part"]] += v
        for s, v in p["safe"].items():
            money[s]["waiting"] += v
    for s, j in a["jumps"].items():
        money[s]["jump"] += j["usd"]
    for l in a["open"].values():
        cost[l["stock"]].append((l["usd"], l["in"]))
    held = []
    for s, by in money.items():
        c = cost[s]
        q = sum(u for u, _ in c) or 1
        av = lambda arr: sum(u * ret(arr, i, ready) for u, i in c) / q
        held.append(dict(name(s), usd=r2(sum(by.values())), share=r2(sum(by.values()) / total * 100), parts={k: r2(v / total * 100) for k, v in by.items()}, since=days[min(i for _, i in c)], ret=r2(av(val[s])) if s in val else 0.0, spy=r2(av(spy)), qqq=r2(av(qqq)), day=r2(ret(val[s], ready - 1, ready)) if s in val else 0.0))
    held.sort(key=lambda h: -h["usd"])
    # orders decided but not filled yet
    orders = defaultdict(lambda: defaultdict(float))
    if not a["path"] and a["waiting"]:
        n_j = len([r for r in jumps if r["buy_from"] <= day][:MOST])
        for r in a["waiting"]:
            for s in r["stocks"].split():
                orders[s][r["part"]] += (1 - JUMP * n_j) * 100 / len(VERSIONS) * (0.5 if r["safe"] else 1) / BIG[r["part"]][0]
            for s in r["safe"].split():
                orders[s]["waiting"] += (1 - JUMP * n_j) * 100 / len(VERSIONS) * 0.5 / len(r["safe"].split())
        for r in jumps[:n_j]:
            orders[r["ticker"]]["jump"] += JUMP * 100
    else:
        for r in a["waiting"]:
            mine = sorted((q for q in rows if q["version"] == r["version"] and q["date"] < r["date"]), key=lambda q: q["date"])
            was = set(mine[-1]["stocks"].split()) if mine else set()
            for s in set(r["stocks"].split()) ^ was:
                orders[s]["sell " + r["part"] if s in was else r["part"]] += 1
    orders = sorted((dict(name(s), share=r2(sum(v for v in by.values())), parts=sorted(by)) for s, by in orders.items()), key=lambda o: (-o["share"], o["t"]))
    top = lambda p, n: [dict(name(w["symbols"][i]), ban=bool(x["far"][i]), votes=int(x["votes"][i]), **{k: (r2(b[i] * 100) if np.isfinite(b[i]) else None) for k, b in x["blocks"].items() if b is not None}) for i in np.argsort(-x["score"][p], kind="stable")[:n]]
    checks = defaultdict(list)
    if start or rows:
        for v in VERSIONS:
            checks[votes.next_check(v, [r["date"] for r in rows if r["version"] == v["key"]], min(r["date"] for r in rows), day)].append(v["key"])
    newest_report = max((r["filed"] for r in x["reports"].values() if r), default="")
    fame, clue, size = market._read(trio.FAME), market._read(CLUES), market._read(pair.SIZE)
    return {"through": day, "start": start, "money": MONEY, "value": r2(total), "problem": why, "parts": PARTS, "heat": {k: r2(v) for k, v in x["heat"].items()}, "hot": HOT,
            "lines": lines, "held": held, "moves": done, "orders": orders, "next": min(checks) if checks else None,
            "jumps": [{"t": s, "until": (days[j["until"]] if j["until"] < len(days) else trading_days(day, (dt.date.fromisoformat(day) + dt.timedelta(260)).isoformat())[j["until"] - ready]), "before": f_(j["row"]["growth_before"]), "meant": f_(j["row"]["growth_meant"])} for s, j in a["jumps"].items()],
            "lists": {"recipe": top("recipe", 25), "votes": top("votes", 25)},
            "fresh": {"prices": day, "reports": newest_report, "news": fame[0]["news_to"], "managers": fame[0]["managers_to"], "sizes": max(r["public"] for r in size), "clues": clue[0]["as_of"]}}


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
        p = build()
        print({k: v for k, v in p.items() if k not in ("held", "lines", "moves", "orders", "lists")}, len(p["orders"]), [(o["t"], o["share"], o["parts"]) for o in p["orders"][:30]])
