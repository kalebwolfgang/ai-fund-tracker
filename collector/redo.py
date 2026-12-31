"""The first orders of the four accounts decided once more, after a number behind them was put right (Kaleb, Dec 30, 2026, 9:12pm: "update today's 4 portfolios with what they should be"). By hand only, and only until the first market day after the start: python -m collector.redo "why"

Nothing is looked up that wasn't known then: the orders come from the same closes as before (Dec 29, 2026) and fill at the same close (Dec 30, 2026), the last one there is, so no account gains or loses a cent by it. That is why it is refused once a newer close is in. `known_at` stays the moment that sets the fill; that the rows were written later is in data/paper/k7_replaced.csv, which keeps every replaced row with the time and the reason.

Since 10:21pm that evening (Kaleb: "make sure we actually have the amounts the data says we are supposed to have ... from day 1, not waiting until next date to readjust") EVERY small account checks its list on that first evening, also the 28 + 7 of the Continuations, whose own dates are spread over a month. What they own and is still good enough stays (that is what makes them Continuations), the rest goes at once. Their own dates go on as before."""
import os
import sys

from collector import common, k7, k8, market, pickcheck, ranking, votes

FIRST, KNOWN, LAST = "2026-12-29", "2026-12-30T19:39:08Z", "2026-12-30"
KEPT = os.path.join(common.DATA, "paper", "k7_replaced.csv")
COLUMNS = ["account", "replaced", "why", "date", "known_at", "part", "version", "stocks", "safe", "heat", "agree"]
BOOKS = {"k7": (k7.LEDGER, k7.COLUMNS), "k7_continued": (k7.LEDGER2, k7.COLUMNS), "k8": (k8.LEDGER, k8.COLUMNS), "k8_continued": (k8.LEDGER2, k8.COLUMNS)}


def clear(path, columns, rows=()):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(",".join(columns) + "\n")
    market._append(path, columns, list(rows))


def main(why):
    load, now = k7.load, common.COLLECTED_AT
    (_, _, days, *_, ), _ = first = load([])
    if days[first[0][5]] != LAST:
        sys.exit(f"Refused: the newest close is {days[first[0][5]]}, not {LAST}. The accounts have moved on, a first order can't be changed anymore.")
    old = {k: market._read(p) for k, (p, _) in BOOKS.items()}
    market._append(KEPT, COLUMNS, [dict({c: r.get(c, "") for c in COLUMNS}, account=k, replaced=now, why=why) for k, rows in old.items() for r in rows])
    for p, columns in BOOKS.values():
        clear(p, columns)
    clear(pickcheck.SOURCES, pickcheck.SOURCE_COLUMNS, [r for r in market._read(pickcheck.SOURCES) if r["date"] < FIRST or r["list"] == "forecast jump"])

    clear(ranking.PATH, ranking.COLUMNS, [r for r in market._read(ranking.PATH) if r["date"] < FIRST])

    def until(day):
        def f(rows):
            out, raw = load(rows)
            return (*out[:5], out[2].index(day), *out[6:]), raw
        return f
    due = votes.due
    votes.due = lambda v, checks, start, day: day == FIRST and day not in checks or due(v, checks, start, day)
    k7.load, common.COLLECTED_AT = until(FIRST), KNOWN
    k7.build()
    k7.load, common.COLLECTED_AT, votes.due = load, now, due
    pages = k7.build()
    for k, (p, _) in BOOKS.items():
        new = {(r["date"], r["version"]): r for r in market._read(p)}
        for r in old[k]:
            a, b = r["stocks"].split(), new.get((r["date"], r["version"]), {"stocks": ""})["stocks"].split()
            if set(a) != set(b) and r["date"] >= FIRST:
                print(k, r["date"], r["version"], "| out", *[s for s in a if s not in b], "| in", *[s for s in b if s not in a])
        print(k, len(old[k]), "rows before,", len(new), "now")
    return pages


if __name__ == "__main__":
    main(sys.argv[1])
