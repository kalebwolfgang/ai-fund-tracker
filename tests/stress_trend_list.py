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


def twins():
    """Two companies with one ticker, and leftovers that aren't stocks."""
    tmp = tempfile.mkdtemp()
    keep = (tl.FOLDER, common.DATA, common.COLLECTED_AT)
    tl.FOLDER, common.DATA, common.COLLECTED_AT = os.path.join(tmp, "labels"), tmp, "2027-01-04T12:00:00Z"
    os.makedirs(tl.FOLDER)
    os.makedirs(os.path.join(tmp, "market"))
    try:
        write("trends.csv", ["trend", "area", "description", "added"], [["Power", "A", "", ""], ["Drugs", "A", "", ""]])
        write("topics.csv", ["area", "topic", "description", "main", "related", "foreign"], [["A", "Power", "", "BW GEV NANO", "", "6501 JP"]])
        homes = [["OLD", "AAA", "Alpha Motors Inc", "Drugs", "", "d"], ["LEFT", "RTS", "Alpha Payout Right", "Drugs", "", "d"]]
        head = ["id", "ticker", "name", "trend", "also", "date"]
        write("trend_homes.csv", head, homes)
        write(os.path.join("..", "securities.csv"), ["lookup", "security_id", "name", "ticker", "exch_code"], [
            ["", "MTRN", "MATERION CORP", "MTRN", "US"], ["", "GEV", "GE VERNOVA INC", "GEV", "UN"], ["", "NBTX", "NANOBIOTIX", "NANO", "FP"],
            ["", "HIT", "HITACHI LTD", "6501", "JT"], ["", "OLD", "ALPHA MOTORS INC", "AAA", "US"], ["", "TWIN", "ZETA FOODS PLC", "AAA", "LN"],
            ["", "SAME", "ALPHA MOTORS-CL B", "AAA", "GR"], ["", "WRONG", "GE VERNOVA INC", "WRG", "US"]])
        write(os.path.join("..", "market", "stocks_state.csv"), ["symbol", "last", "status"], [["WRG", "", "different company"], ["GEV", "", "ok"]])
        own = lambda *x: [{"id": i, "ticker": t, "name": n, "holders": [{"fund": "F", "company": "F Inc"}]} for i, t, n in x]
        start = own(("OLD", "AAA", "Alpha Motors Inc"), ("LEFT", "RTS", "Alpha Payout Right"))
        page = tl.audit(start, [], {"F": 1}, {})
        lst = start + own(("MTRN", "BW", "Brush Engineered Materials"), ("GEV", "GEV", "GE Vernova"), ("NBTX", "NANO", "Nanobiotix"),
                          ("HIT", "6501 JP", "Hitachi"), ("TWIN", "AAA", "Zeta Foods"), ("SAME", "AAA GR", "Alpha Motors Class B"))
        write("trend_homes.csv", head, [homes[0], homes[1][:3] + [tl.SKIP] + homes[1][4:]])
        page = tl.audit(lst, start, {"F": 1}, {}, page)
        now = {i: r["trend"] for i, r in tl.current(tl._read(tl.LOG)).items()}
        want = {"OLD": "Drugs", "MTRN": tl.WAITING, "GEV": "Power", "NBTX": tl.WAITING, "HIT": "Power", "TWIN": tl.WAITING, "SAME": tl.WAITING}
        check(now == want, f"twins: {[(i, now.get(i), want.get(i)) for i in set(now) | set(want) if now.get(i) != want.get(i)]}")
        check([r["id"] for r in tl._read(tl.LOG) if r["action"] == "taken off"] == ["LEFT"], "a leftover wasn't taken off")
        lst = [x for x in lst if x["id"] != "OLD"]           # the last fund sells one company while its twin stays: a sale, not a new name
        size = len(tl._read(tl.LOG))
        page = tl.audit(lst, lst + start, {"F": 1}, {}, page)
        check([(r["action"], r["id"]) for r in tl._read(tl.LOG)[size:]] == [("sold out", "OLD")], "a sale next to a twin went wrong")
        lst = [x for x in lst if x["id"] != "TWIN"] + own(("OLD2", "AAA", "Kappa Metals"))
        write(os.path.join("..", "securities.csv"), ["lookup", "security_id", "name", "ticker", "exch_code"],
              [["", "TWIN", "ZETA FOODS PLC", "AAA", "LN"], ["", "OLD2", "KAPPA METALS", "AAA", "US"]])
        size = len(tl._read(tl.LOG))
        tl.audit(lst, lst, {"F": 1}, {}, page)
        check(sorted((r["action"], r["id"]) for r in tl._read(tl.LOG)[size:]) == [("added", "OLD2"), ("sold out", "TWIN")], "two companies with one ticker were called one that got a new ID")
    finally:
        tl.FOLDER, common.DATA, common.COLLECTED_AT = keep
        shutil.rmtree(tmp)


def names():
    """What is shown for a foreign stock whose ticker is a US company's too, and stocks whose old trend was split."""
    tmp = tempfile.mkdtemp()
    keep = (tl.FOLDER, common.DATA, common.COLLECTED_AT)
    tl.FOLDER, common.DATA, common.COLLECTED_AT = os.path.join(tmp, "labels"), tmp, "2027-01-04T12:00:00Z"
    os.makedirs(tl.FOLDER)
    try:
        write("trends.csv", ["trend", "area", "description", "added"], [["Roads", "A", "", ""], ["Metals", "A", "", ""]])
        write("topics.csv", ["area", "topic", "description", "main", "related", "foreign"], [["A", "Split", "", "OLDT", "", ""], ["A", "Roads", "", "ROAD", "", ""]])
        write(os.path.join("..", "securities.csv"), ["lookup", "security_id", "name", "ticker", "exch_code"], [
            ["", "VINCI", "VINCI SA", "DG", "FP"], ["", "DG", "DOLLAR GENERAL", "DG", "US"], ["", "MTRN", "MATERION CORP", "MTRN", "US"],
            ["", "NOVO", "NOVARTIS", "NOVN", "SW"], ["", "NOVO", "NOVARTIS", "NVSEF", "US"], ["", "NOVO", "NOVARTIS", "NVS", "US"],
            ["", "BRKB", "BERKSHIRE", "BRK/B", "US"], ["", "OLDT", "OLD TOPIC INC", "OLDT", "US"], ["", "ROAD", "ROAD INC", "ROAD", "US"]])
        homes = [["VINCI", "DG", "VINCI SA", "Roads", "", "d", "", ""], ["DG", "DG", "Dollar General", "Metals", "", "d", "", ""], ["MTRN", "BW", "Brush Engineered", "Metals", "", "d", "", "Materion"],
                 ["NOVO", "NOVN SW", "Novartis", "Metals", "", "d", "", ""], ["BRKB", "BRK.B", "Berkshire", "Metals", "", "d", "", ""], ["NONE", "ZZZ", "No Listing", "Metals", "", "d", "", ""], ["MIN", "MIN", "Mineral Resources", "Metals", "", "d", "", ""]]
        write("price_symbols.csv", ["id", "symbol"], [["MIN", "MIN.AX"]])
        head = ["id", "ticker", "name", "trend", "also", "date", "checked", "real_name"]
        write("trend_homes.csv", head, homes)
        lst = [{"id": h[0], "ticker": h[1], "name": h[2], "holders": [{"fund": "F", "company": "F Inc"}]} for h in homes]
        lst += [{"id": i, "ticker": i, "name": n, "holders": [{"fund": "F", "company": "F Inc"}]} for i, n in (("OLDT", "Old Topic"), ("ROAD", "Road"))]
        page = tl.audit(lst, [], {"F": 1}, {})
        got = {r["id"]: (r["ticker"], r["us_ticker"], r["name"], r["trend"]) for r in tl._read("trend_stocks.csv")}
        want = {"VINCI": ("DG FP", "", "VINCI SA", "Roads"), "DG": ("DG", "DG", "Dollar General", "Metals"), "MTRN": ("MTRN", "MTRN", "Materion", "Metals"),
                "NOVO": ("NOVN SW", "NVS", "Novartis", "Metals"), "BRKB": ("BRK.B", "BRK/B", "Berkshire", "Metals"), "NONE": ("ZZZ", "", "No Listing", "Metals"), "MIN": ("MIN AU", "", "Mineral Resources", "Metals"),
                "OLDT": ("OLDT", "OLDT", "Old Topic", tl.WAITING), "ROAD": ("ROAD", "ROAD", "Road", "Roads")}
        check(got == want, f"names: {[(i, got.get(i), want.get(i)) for i in set(got) | set(want) if got.get(i) != want.get(i)]}")
        check(sorted(x[1] for t in page["trends"] for x in t["stocks"]) == sorted(w[0] for w in want.values()), "the page shows other tickers than the list")
        check([w["id"] for w in page["waiting"]] == ["OLDT"], "a stock whose old trend was split isn't waiting")
        with open(os.path.join(tl.FOLDER, tl.LOG), "a", newline="") as f:       # many moves at once are in the log, not in the news
            csv.writer(f).writerow(["2027-01-05", "", "moved", "DG", "DG", "Dollar General", "Roads", 1, "From Metals: " + tl.BULK])
        homes[1][3], homes[0][3] = "Roads", "Metals"
        write("trend_homes.csv", head, homes)
        page = tl.audit(lst, lst, {"F": 1}, {}, page)
        check([(r["id"], r["ticker"], r["trend"]) for r in page["log"]] == [("VINCI", "DG FP", "Metals")], f"the news of moves is wrong: {page['log']}")
    finally:
        tl.FOLDER, common.DATA, common.COLLECTED_AT = keep
        shutil.rmtree(tmp)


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
    with open(os.path.join(tmp, "securities.csv"), "w") as f:
        f.write("lookup,security_id,name,ticker,exch_code\n,ID390,COMPANY 390,S390,US\n,ID391,COMPANY 391,S391,UQ\n")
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
    twins()
    names()
    wrong = len(BAD)
    for x in BAD:
        print("  PROBLEM", x)
    BAD.clear()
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
