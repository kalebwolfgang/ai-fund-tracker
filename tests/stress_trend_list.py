"""Stress test for the daily list of owned stocks by trend. Run:  python tests/stress_trend_list.py 1 2 3

Made-up funds buy and sell made-up stocks for 80 days while things break: runs that repeat, files that lose most of
their lines, a stock that gets a new ID, a fund dropped from the tracker, a day when half the list vanishes, and homes
changed by hand. After every run the list must be exactly what the funds own, and the log must replay to the same thing.
"""
import csv
import os
import random
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collector import common, trend_list as tl      # noqa: E402

BAD = []


def check(ok, what):
    if not ok:
        BAD.append(what)


def write(name, head, rows):
    with open(os.path.join(tl.FOLDER, name), "w", newline="") as f:
        csv.writer(f).writerows([head] + rows)


def simulate(seed):
    rnd = random.Random(seed)
    tmp = tempfile.mkdtemp()
    keep = (tl.FOLDER, common.DATA, common.COLLECTED_AT)
    tl.FOLDER, common.DATA = os.path.join(tmp, "labels"), tmp
    os.makedirs(tl.FOLDER)
    funds = {f"F{n}": {} for n in range(12)}
    trends = [f"T{n}" for n in range(9)] + ["Other"]
    stocks = {f"ID{n}": (f"S{n}", f"Company {n}") for n in range(400)}
    home = {i: rnd.choice(trends) for i in list(stocks)[:300]}
    write("trends.csv", ["trend", "area", "description", "added"], [[t, "A", "", "x (first 100)"] for t in trends])
    write("topics.csv", ["area", "topic", "description", "main", "related", "foreign"], [["A", "T1", "", "S390 S391", "S392", ""]])
    homes = lambda: write("trend_homes.csv", ["id", "ticker", "name", "trend", "also", "date"], [[i, stocks[i][0], stocks[i][1], t, "", "d"] for i, t in home.items()] + [["CASH", "ILS", "Shekel", tl.SKIP, "", "d"]])
    homes()
    own = {f: set(rnd.sample(sorted(stocks), 60)) | {"CASH"} for f in funds}
    stocks["CASH"] = ("ILS", "Shekel")
    before, page, days, dates = [], None, 80, {f: [] for f in funds}
    counts = dict(added=0, sold=0, renamed=0, moved=0)
    before_log, late = "", False
    try:
        for n in range(days):
            day = f"2027-{1 + n // 28:02d}-{1 + n % 28:02d}"
            common.COLLECTED_AT = day + "T12:00:00Z"
            broken = rnd.choice(sorted(funds)) if n and rnd.random() < 0.12 else None
            wipe = n and rnd.random() < 0.05
            for f in funds:
                if n:
                    for i in rnd.sample(sorted(own[f] - {"CASH"}), rnd.choice([0, 0, 1, 3])):
                        own[f].discard(i)
                    own[f] |= set(rnd.sample(sorted(set(stocks) - {"CASH"}), rnd.choice([0, 0, 1, 3])))
            if n and rnd.random() < 0.15:                    # a new ID for the same stock
                i = rnd.choice(sorted(set().union(*own.values()) - {"CASH"}))
                j = i + "x"
                if j not in stocks:
                    stocks[j] = stocks[i]
                    for f in funds:
                        if i in own[f]:
                            own[f] = own[f] - {i} | {j}
                    del stocks[i]
                    home.pop(i, None)
                    counts["renamed"] += 1
            if n and rnd.random() < 0.1:                     # someone moves a stock by hand
                i = rnd.choice(sorted(home))
                home[i] = rnd.choice(trends)
                homes()
            if n == 50:
                del funds["F3"], own["F3"]
            shown = {f: set(own[f]) for f in funds}
            if broken in shown:
                shown[broken] = set(rnd.sample(sorted(shown[broken]), max(1, len(shown[broken]) // 4)))
            if wipe:
                shown = {f: set(rnd.sample(sorted(x), len(x) // 5 * 3)) for f, x in shown.items()}
            for f in funds:
                dates[f].append(day)
                os.makedirs(os.path.dirname(os.path.join(tmp, "holdings", f, day + ".csv")), exist_ok=True)
                with open(os.path.join(tmp, "holdings", f, day + ".csv"), "w") as o:
                    o.write("x\n" * (len(shown[f]) + 1))
            by = {}
            for f in funds:
                for i in shown[f]:
                    by.setdefault(i, []).append({"fund": f, "company": f + " Inc"})
            lst = [{"id": i, "ticker": stocks[i][0], "name": stocks[i][1], "holders": h} for i, h in sorted(by.items())]
            for again in range(rnd.choice([1, 1, 2])):        # the same data twice must change nothing
                page = tl.audit(lst, before, funds, dates, page)
                text = open(os.path.join(tl.FOLDER, tl.LOG)).read()
                check(text.startswith(before_log), f"{day}: an old row changed")
                check(not again or text == before_log, f"{day}: a repeat run wrote something")
                before_log = text
                before = lst
            now = tl.current(tl._read(tl.LOG))
            owned = set(by) - {"CASH"}
            check(owned <= set(now), f"{day}: owned but not on the list: {sorted(owned - set(now))[:5]}")
            extra = set(now) - owned
            check(not extra or broken or wipe or late, f"{day}: on the list but not owned: {sorted(extra)[:5]}")
            check("CASH" not in now, "cash was filed as a stock")
            late = bool(extra)
            want = lambda i: home.get(i) or None
            wrong = [i for i in owned if want(i) and now[i]["trend"] != want(i)]
            check(not wrong, f"{day}: in the wrong trend: {wrong[:5]}")
            check(sum(len(t["stocks"]) for t in page["trends"]) == len(now) == page["stocks"], f"{day}: the page's counts are off")
            listed = [r["id"] for r in tl._read("trend_stocks.csv")]
            check(sorted(listed) == sorted(now), f"{day}: trend_stocks.csv differs from the log")
        log, state = tl._read(tl.LOG), set()
        for r in log:                                        # nothing is added twice or sold twice
            a, i = r["action"], r["id"]
            if a in ("start", "added", "renamed"):
                check(i not in state, f"{i} was added twice")
                state.add(i)
            elif a in ("sold out", "renamed from"):
                check(i in state, f"{i} left twice")
                state.discard(i)
            counts["added"] += a == "added"
            counts["sold"] += a == "sold out"
            counts["moved"] += a == "moved"
        check(sum(r["action"] == "renamed" for r in log) <= counts["renamed"], "a sale was called a rename")
        check(any(t["trend"] == tl.WAITING and t["stocks"] for t in page["trends"]) and page["waiting"], "nothing is waiting for a trend")
        check(any(r["trend"] == "T1" and r["ticker"] == "S390" for r in log) or not any(r["ticker"] == "S390" for r in log), "a stock on the first list wasn't found")
        check(min(counts.values()) > 0, f"not enough happened: {counts}")
    finally:
        tl.FOLDER, common.DATA, common.COLLECTED_AT = keep
        shutil.rmtree(tmp)
    return counts


if __name__ == "__main__":
    import contextlib
    import io
    wrong = 0
    for seed in [int(x) for x in sys.argv[1:]] or [1, 2, 3]:
        with contextlib.redirect_stdout(io.StringIO()):
            c = simulate(seed)
        print(f"world {seed}: {c}")
        for x in BAD[:10]:
            print("  PROBLEM", x)
        wrong += len(BAD)
        BAD.clear()
    print("ALL GOOD" if not wrong else f"{wrong} PROBLEMS")
    sys.exit(bool(wrong))
