"""The four accounts worked out a second time, from nothing but the saved prices and the written decisions (Kaleb, Dec 30, 2026: "I want to fix all of those"). Plain Python, no AI. Every week, after the Saturday data, and by hand: python -m collector.rebuild

Written on its own, not with the code of collector/k7.py: it counts SHARES of every stock (k7.py counts dollars that grow), makes its own prices from the raw closes, dividends and splits, and follows the rules as K7_FORMULA.md tells them. Two different ways to the same number: if one has a mistake, they part.

  1. MONEY      the value of each account and every stock it owns, against docs/data/k7.json and the other three. More than 0.1% apart = trouble.
  2. DECISIONS  the last checks are decided again with the files exactly as they were saved right after them (from GitHub's own history) and compared with the ledger. A different stock = trouble.
Trouble turns the run red and GitHub sends an email. What came out: data/status/rebuild.json.
"""
import csv
import datetime as dt
import glob
import json
import lzma
import os
import subprocess
import sys
import tempfile
from collections import defaultdict

from collector import common, k8, market, prices, votes

ROOT = os.path.dirname(common.DATA)
P = lambda *a: os.path.join(common.DATA, *a)
STATE = P("status", "rebuild.json")
ACCOUNTS = {"k7": ("k7.csv", None, False), "k7_continued": ("k7_continued.csv", None, True), "k8": ("k7.csv", "k8.csv", False), "k8_continued": ("k7_continued.csv", "k8_continued.csv", True)}
MONEY, FEE, PARTS = 12000.0, .0015, ("climb", "research", "recipe", "votes")
APART = .001


def levels(symbols):
    """{symbol: {day: what one dollar became}}, dividends put back in, splits taken out."""
    close, ev = defaultdict(dict), defaultdict(list)
    for p in sorted(glob.glob(P("market", "history", "us_stocks_2y*.csv.xz"))) + sorted(glob.glob(P("market", "stocks", "*.csv"))) + sorted(glob.glob(P("market", "etf", "*.csv"))):
        with (lzma.open(p, "rt", newline="", encoding="utf-8") if p.endswith("xz") else open(p, newline="", encoding="utf-8")) as f:
            for r in csv.DictReader(f):
                if r["symbol"] in symbols and r["close"]:
                    close[r["symbol"]][r["date"]] = float(r["close"])
    for r in market._read(P("market", "events.csv")):
        if r["symbol"] in symbols:
            ev[r["symbol"], r["date"]].append((r["kind"], float(r["value"])))
    out = {}
    for s, by in close.items():
        x, last, out[s] = 1.0, None, {}
        for d in sorted(by):
            if last:
                now = by[d]
                for kind, v in ev.get((s, d), ()):
                    if kind == "split" and abs(now * v / last - 1) < abs(now / last - 1):          # the saved closes still have the split in them
                        now *= v
                    elif kind == "dividend":
                        now += v
                x *= now / last
            out[s][d], last = x, by[d]
    return out


class Book:
    """One small account: shares of stocks and of SPY (money waiting for a stock)."""
    def __init__(self, part):
        self.part, self.own, self.safe, self.spy = part, {}, {}, 0.0


def play(ledger, extra, seeded, days, upto):
    """{stock: dollars} on the close of `upto`, and the value."""
    called = {**{r["ticker"]: r["name"] for r in market._read(P("labels", "k7_more.csv"))}, **{s: r["name"] for s, r in votes.listed().items()}}          # a company that changed its ticker goes by the new one, as on the site
    rows, more = votes.today_names(market._read(P("paper", ledger)), called), votes.today_names(market._read(P("paper", extra)), called) if extra else []
    jumps = market._read(P("paper", "k7_jumps.csv"))
    fills = defaultdict(list)
    for kind, rs in (("list", rows), ("double", more)):
        for r in rs:
            d = prices.first_close(r["known_at"], days)
            if d and d <= upto:
                fills[d, kind].append(r)
    first = min((prices.first_close(r["known_at"], days) or "9" for r in market._read(P("paper", "k7.csv"))), default="9")
    if first > upto:
        return None
    seed = market._read(P("labels", "k7_continue.csv")) if seeded else []
    seed8 = k8.continued()[1] if seeded and extra else {}
    begin = seed[0]["asof"] if seed else first
    names = {s for r in rows for s in (r["stocks"] + " " + r["safe"]).split()} | {s for r in more for s in r["stocks"].split()} | {r["ticker"] for r in jumps} | {r["stock"] for r in seed} | {s for v in seed8.values() for s in v} | {"SPY"}
    lv, last = levels(names), {}

    def px(s, d):
        got = lv.get(s, {}).get(d)
        if got:
            last[s] = got
        return got or last.get(s)
    books = {}
    if seed:
        n = defaultdict(set)
        for r in seed:
            n[r["part"]].add(r["account"])
        for r in seed:
            b = books.setdefault(f"{r['part']} c{r['account']}", Book(r["part"]))
            b.own[r["stock"]] = float(r["share"]) * MONEY / 4 / len(n[r["part"]]) / px(r["stock"], begin)
    else:
        n = defaultdict(set)
        for r in rows:
            n[r["part"]].add(r["version"])
        for p in PARTS:
            for o in (7, 14, 21):
                b = books[f"{p} {o}"] = Book(p)
                b.spy = MONEY / 4 / 3 / px("SPY", begin)
    stakes, jump = {}, {}
    day = [begin]
    usd = lambda h: sum(q * px(s, day[0]) for s, q in h.items())
    worth = lambda b: usd(b.own) + usd(b.safe) + b.spy * px("SPY", day[0])
    base = lambda: sum(worth(b) for b in books.values())
    all_ = lambda: base() + sum(q * px(s, day[0]) for s, (q, _) in jump.items())
    bets = lambda: sum(usd(h) for h in stakes.values())

    def shrink(f, jumps_too):
        for b in books.values():
            b.own, b.safe, b.spy = {s: q * f for s, q in b.own.items()}, {s: q * f for s, q in b.safe.items()}, b.spy * f
        if jumps_too:
            for s in jump:
                jump[s][0] *= f

    def doubles():
        for r in sorted(fills.get((day[0], "double"), ()), key=lambda r: r["date"]):
            old, each = stakes.get(r["version"], {}), k8.EXTRA / (len(seed8) or len(k8.VERSIONS)) * (all_() + bets())
            new = {s: each / px(s, day[0]) for s in r["stocks"].split() if s in lv}
            net = len(new) * each - usd(old)
            fee = FEE * (sum(abs(new.get(s, 0) - old.get(s, 0)) * px(s, day[0]) for s in set(new) | set(old)) + abs(net))
            shrink(1 - (net + fee) / all_(), True)
            stakes[r["version"]] = new
    if seed8:
        for v, ss in seed8.items():
            stakes[v] = {s: k8.EXTRA / len(seed8) * MONEY / px(s, begin) for s in ss}
        shrink(1 - bets() / all_(), True)
    gone, bought_on = set(), {}
    for t, d in enumerate(days):
        if not begin <= d <= upto:
            continue
        day[0] = d
        for s in names:
            px(s, d)
        for r in sorted(fills.get((d, "list"), ()), key=lambda r: r["date"]):
            b, picks, safe = books[r["version"]], r["stocks"].split(), r["safe"].split()
            total = worth(b)
            if b.part in ("recipe", "votes"):                  # winners keep what they have, new ones share the rest, none over a quarter
                ten = total * (.5 if safe else 1)
                had = usd(b.own)
                want = {s: min(b.own[s] * px(s, d) * ten / had, .25 * ten) for s in picks if s in b.own}
                new = [s for s in picks if s not in want] or [s for s in want if want[s] < .25 * ten * .999]
                over = ten - sum(want.values())
                for s in new:
                    want[s] = want.get(s, 0) + over / len(new)
                room = {s: (total - ten) / len(safe) for s in safe}
            else:
                want, room = {s: total / 30 for s in picks}, {}
            turn = sum(abs(want.get(s, 0) - b.own.get(s, 0) * px(s, d)) for s in set(want) | set(b.own)) + sum(abs(room.get(s, 0) - b.safe.get(s, 0) * px(s, d)) for s in set(room) | set(b.safe))
            keep = 1 - FEE * turn / total
            b.spy = max(total - sum(want.values()) - sum(room.values()), 0) * keep / px("SPY", d)
            b.own, b.safe = {s: v * keep / px(s, d) for s, v in want.items()}, {s: v * keep / px(s, d) for s, v in room.items()}
        if d < first:
            doubles()
            continue
        if seed and d == first:                                # the takeover: $12,000 again, a quarter for each part, the stakes keep their share
            had, everything = bets(), bets() + all_()
            left = 1 - had / everything
            for v in stakes:
                stakes[v] = {s: q * MONEY / everything for s, q in stakes[v].items()}
            for p in PARTS:
                mine = [b for b in books.values() if b.part == p]
                f = MONEY * left / 4 / sum(worth(b) for b in mine)
                for b in mine:
                    b.own, b.safe, b.spy = {s: q * f for s, q in b.own.items()}, {s: q * f for s, q in b.safe.items()}, b.spy * f
        for s in [s for s, (_, end) in jump.items() if t >= end]:
            q, _ = jump.pop(s)
            shrink(1 + q * px(s, d) * (1 - FEE) / base(), False)
        for i, r in enumerate(jumps):
            at = prices.first_close(r["known_at"], days)
            if i in gone or not at or d < at or d < r["buy_from"] or r["ticker"] not in lv:
                continue
            gone.add(i)
            from_ = next(k for k, x in enumerate(days) if x >= r["buy_from"])
            if r["ticker"] in jump or len(jump) >= 6 or t >= from_ + int(r["days"]) or t - from_ > 10 and r["buy_from"] > "2026-11-10":
                continue
            stake, all_now = .05 * all_(), base()
            shrink(1 - stake / all_now, False)
            jump[r["ticker"]] = [stake * (1 - FEE) / px(r["ticker"], d), from_ + int(r["days"])]
        since = t - days.index(first)
        if since and since % 63 == 0:
            part = {p: sum(worth(b) for b in books.values() if b.part == p) for p in PARTS}
            total = sum(part.values())
            keep = 1 - FEE * sum(abs(total / 4 - v) for v in part.values()) / total
            for b in books.values():
                f = total / 4 / part[b.part] * keep
                b.own, b.safe, b.spy = {s: q * f for s, q in b.own.items()}, {s: q * f for s, q in b.safe.items()}, b.spy * f
        doubles()
    out = defaultdict(float)
    for h in [b.own for b in books.values()] + [b.safe for b in books.values()] + list(stakes.values()) + [{s: q for s, (q, _) in jump.items()}]:
        for s, q in h.items():
            out[s] += q * px(s, day[0])
    return dict(out), all_() + bets()


def money():
    """[trouble], {account: what came out}"""
    bad, said = [], {}
    spy = levels({"SPY"})["SPY"]
    for name, (ledger, extra, seeded) in ACCOUNTS.items():
        with open(os.path.join(ROOT, "docs", "data", name + ".json"), encoding="utf-8") as f:
            site = json.load(f)
        got = play(ledger, extra, seeded, sorted(spy), site["through"])
        if got is None or not site["start"]:
            said[name] = "nothing bought yet"
            if (got is None) != (not site["start"]):
                bad.append(f"{name}: the site and the rebuild don't agree whether anything was bought")
            continue
        own, value = got
        there = {h["t"]: h["usd"] for h in site["held"]}
        off = {s: round(own.get(s, 0) - there.get(s, 0), 2) for s in set(own) | set(there) if abs(own.get(s, 0) - there.get(s, 0)) > max(.02, 2 * APART * max(own.get(s, 0), there.get(s, 0)))}
        said[name] = {"day": site["through"], "site": site["value"], "rebuilt": round(value, 2), "stocks": len(own), "stocks_apart": off}
        if abs(value / site["value"] - 1) > APART or off:
            bad.append(f"{name}: ${site['value']:,.2f} on the site, ${value:,.2f} rebuilt; apart: {dict(list(off.items())[:8])}")
    return bad, said


AGAIN = '''
import json, sys
sys.path.insert(0, ".")
from collector import k7, k8, market
at = sys.argv[1]
want = {}
for name, path in (("k7", k7.LEDGER), ("k7_continued", k7.LEDGER2), ("k8", k8.LEDGER), ("k8_continued", k8.LEDGER2)):
    rows = market._read(path)
    want[name] = {r["version"]: r["stocks"] for r in rows if r["known_at"] == at}
    with open(path, newline="", encoding="utf-8") as f:
        head = f.readline()
    keep = [r for r in rows if r["known_at"] != at]
    import csv
    with open(path, "w", newline="", encoding="utf-8") as f:
        f.write(head)
        csv.DictWriter(f, head.strip().split(",")).writerows(keep)
k7.build()
got = {}
for name, path in (("k7", k7.LEDGER), ("k7_continued", k7.LEDGER2), ("k8", k8.LEDGER), ("k8_continued", k8.LEDGER2)):
    got[name] = {r["version"]: r["stocks"] for r in market._read(path) if r["version"] in want[name] and r["date"] == max(q["date"] for q in market._read(path) if q["version"] == r["version"])}
print("RESULT" + json.dumps({n: {v: [sorted(set(a.split()) - set(got[n].get(v, "").split())), sorted(set(got[n].get(v, "").split()) - set(a.split()))] for v, a in want[n].items()} for n in want}))
'''


def decisions():
    """[trouble], what came out: the newest decisions made again in a copy of the project as it was saved with them."""
    at = max((r["known_at"] for f in ("k7.csv", "k7_continued.csv", "k8.csv", "k8_continued.csv") for r in market._read(P("paper", f)) if not r["known_at"].endswith("T23:00:00Z")), default="")
    git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    saved = git("log", "--format=%H", "-S", at, "--", "data/paper").splitlines()
    if not saved:
        return [], "the saved history doesn't go back to it"
    changed = []
    for name in ("k7.csv", "k7_continued.csv", "k8.csv", "k8_continued.csv", "k7_jumps.csv"):          # what was decided then has to stand in today's ledger, word for word
        then = [x for x in git("show", f"{saved[-1]}:data/paper/{name}").splitlines() if x.strip()]
        with open(P("paper", name), encoding="utf-8") as f:
            now = {x.strip() for x in f}
        changed += [f"{name}: a written decision was changed or is gone: {x[:120]}" for x in then if x.strip() not in now]
    with tempfile.TemporaryDirectory() as box:
        copy = os.path.join(box, "then")
        git("worktree", "add", "-f", "--detach", copy, saved[-1])
        try:
            r = subprocess.run([sys.executable, "-c", AGAIN, at], cwd=copy, capture_output=True, text=True, timeout=1500)
        finally:
            git("worktree", "remove", "--force", copy)
    line = next((x for x in r.stdout.splitlines() if x.startswith("RESULT")), None)
    if not line:
        return [f"the decisions of {at} couldn't be made again: {r.stderr.strip().splitlines()[-1:]}"], ""
    got = json.loads(line[6:])
    n = sum(len(v) for v in got.values())
    bad = changed + [f"{a} {v}: ledger has {x[0]}, made again {x[1]}" for a, by in got.items() for v, x in by.items() if x[0] or x[1]]
    return bad, f"{n - len(bad) + len(changed)} of {n} lists decided at {at} came out the same"


def main():
    bad, said = money()
    try:
        more, how = decisions()
    except Exception as e:
        more, how = [f"the decisions couldn't be made again: {type(e).__name__} {e}"], ""
    bad += more
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump({"ran": common.COLLECTED_AT, "money": said, "decisions": how, "trouble": bad}, f, indent=1)
    print(json.dumps(said, indent=1), how, sep="\n")
    for b in bad:
        print("::error::REBUILD:", b)
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
