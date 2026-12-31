"""What more frequent checks would have done, from the lists written down every evening (Kaleb, Dec 30, 2026, 9:35pm: "after that i want to check in and see what more frequent trading would have done"). By hand, for the review on Mar 30, 2027: python -m collector.how_often

Takes data/paper/k7_ranks.csv (collector/ranking.py) and nothing else for the picks, so it can't know more than K7 did that evening. The same start day, money, prices, costs and brake as K7 Fresh; the forecast jumps are the ones K7 bought. Only the days between two checks change: every day, every 3, every 5 (a week) and every 21 as now. Taxes aren't counted. Decides nothing and changes no file."""
from collections import defaultdict

from collector import k7, market, prices, ranking

EVERY = (1, 3, 5, 21)


def ledger(by_day, every, begin):
    """(the small accounts, their checks) of a K7 Fresh that looks every so many days. by_day: {day: {part: its row}}, begin: the first evening."""
    days = [d for d in sorted(by_day) if d >= begin]
    offs = sorted({max(1, round(every * k / 3)) for k in (1, 2, 3)})
    versions = [{"key": f"{p} {o}", "part": p, "first": o, "every": every} for p in k7.PARTS for o in offs]
    rows = []
    for v in versions:
        p, held = v["part"], []
        n, keep = k7.BIG[p]
        for i, d in enumerate(days):
            if i and (i - v["first"]) % every or i and i < v["first"]:
                continue
            r = by_day[d][p]
            best, no = r["best"].split(), set(r["too_far"].split()) | set(r["not_bought"].split())
            stay = [s for s in best[:keep] if s in held][:n]
            held = stay + [s for s in best if s not in held and s not in no][:n - len(stay)]
            hot = p in k7.TECH and r["heat"] and float(r["heat"]) > k7.HOT
            rows.append({"date": d, "known_at": r["known_at"], "part": p, "version": v["key"], "stocks": " ".join(held), "safe": r["waiting"] if hot else "", "heat": r["heat"]})
    return versions, rows


def main():
    by_day = defaultdict(dict)
    for r in market._read(ranking.PATH):
        by_day[r["date"]][r["part"]] = r
    (_, w, days, spy, qqq, ready, _, _), _ = k7.load([{"date": d, "stocks": r["best"]} for d, x in by_day.items() for r in x.values()] + market._read(k7.LEDGER))
    val, jumps, upto = {s: w["val"][:, j] for s, j in w["index"].items()}, market._read(k7.JUMPS), days[ready]
    print("lists of", len(by_day), "evenings, from", min(by_day), "to", max(by_day), "| prices to", upto)
    out = {}
    for every in EVERY:
        versions, rows = ledger(by_day, every, min(by_day))
        a = k7.replay(rows, jumps, days, val, spy, upto, versions)
        if not a["path"]:
            print(f"every {every} days: nothing bought yet")
            continue
        d0, money = a["path"][0][0], a["path"][-1][1]
        s = spy[days.index(upto)] / spy[days.index(d0)]
        out[every] = (money / k7.MONEY - 1) * 100
        print(f"checks every {every:2} trading days: {out[every]:+6.2f}% since {d0} | SPY {100 * (s - 1):+6.2f}% | {len(rows)} checks | sold {len(a['closed'])} times")
    return out


if __name__ == "__main__":
    main()
