"""Does every account own what the rules say, to the dollar, on its first day? (Kaleb, Dec 30, 2026, 10:21pm.) Worked out on its own from the lists written down that evening (data/paper/k7_ranks.csv) and the rules as K7_FORMULA.md tells them, not from the ledgers of picks. By hand: python -m collector.amounts

Fresh: every amount. Continuation: that every stock is one its list keeps or buys, that nothing is missing, and every amount that doesn't depend on how a winner grew before."""
import json
import os
from collections import defaultdict

from collector import common, k7, k8, market, ranking

FEE, MONEY = .0015, 12000.0


def main(day="2026-12-29"):
    L = {r["part"]: r for r in market._read(ranking.PATH) if r["date"] == day}
    page = lambda n: json.load(open(os.path.join(os.path.dirname(common.DATA), "docs", "data", n + ".json"), encoding="utf-8"))
    best = {p: r["best"].split() for p, r in L.items()}
    no = {p: set(r["too_far"].split()) | set(r["not_bought"].split()) for p, r in L.items()}
    buy = {p: [s for s in best[p] if s not in no[p]][:k7.BIG[p][0]] for p in best}
    hot = {p: float(L[p]["heat"]) > k7.HOT for p in k7.TECH}
    room = L["recipe"]["waiting"].split()
    jumps = [r["ticker"] for r in market._read(k7.JUMPS)]
    left, bad = MONEY, 0
    want = defaultdict(float)
    for p in best:
        part = MONEY / 4 * (1 - FEE)
        for s in buy[p]:
            want[s] += part * (.5 if hot.get(p) else 1) / len(buy[p])
        for s in room if hot.get(p) else ():
            want[s] += part * .5 / len(room)
    for t in jumps:                                                # 5% each, one after the other, out of everything else but the jumps before it
        total = sum(want.values())
        rest = sum(v for s, v in want.items() if not s.startswith("jump "))
        f = 1 - .05 * total / rest
        want = defaultdict(float, {s: v if s.startswith("jump ") else v * f for s, v in want.items()})
        want["jump " + t] = .05 * total * (1 - FEE)
    fresh = defaultdict(float)
    for s, v in want.items():
        fresh[s.replace("jump ", "")] += v
    have = {h["t"]: h["usd"] for h in page("k7")["held"]}
    apart = {s: (round(have.get(s, 0), 2), round(fresh.get(s, 0), 2)) for s in set(have) | set(fresh) if abs(have.get(s, 0) - fresh.get(s, 0)) > .25}
    print(f"K7 Fresh: {len(have)} stocks owned, {len(fresh)} by the rules, {sum(have.values()):.2f} against {sum(fresh.values()):.2f} dollars, apart: {apart or 'none'}")
    bad += len(apart)
    extra = [r for r in market._read(k8.LEDGER) if r["date"] == day][0]["stocks"].split()
    total = sum(fresh.values())
    f = 1 - (len(extra) * .05 * total * (1 + 2 * FEE)) / total      # bought with 5% each, paid for by everything else; both sides cost
    eight = {s: v * f + (.05 * total if s in extra else 0) for s, v in fresh.items()}
    for s in extra:
        eight.setdefault(s, .05 * total)
    have = {h["t"]: h["usd"] for h in page("k8")["held"]}
    apart = {s: (round(have.get(s, 0), 2), round(eight.get(s, 0), 2)) for s in set(have) | set(eight) if abs(have.get(s, 0) - eight.get(s, 0)) > .5}
    print(f"K8 Fresh: {len(have)} stocks owned, {len(eight)} by the rules, {sum(have.values()):.2f} against {sum(eight.values()):.2f} dollars, apart: {apart or 'none'}")
    bad += len(apart)
    n = 0
    for r in [r for r in market._read(k7.LEDGER2) if r["date"] == day]:
        p, got = r["part"], r["stocks"].split()
        size, keep = k7.BIG[p]
        before = max((q for q in market._read(k7.LEDGER2) if q["version"] == r["version"] and q["date"] < day), key=lambda q: q["date"])["stocks"].split()
        stay = [s for s in best[p][:keep] if s in before][:size]
        right = stay + [s for s in best[p] if s not in before and s not in no[p]][:size - len(stay)]
        n += 1
        if set(got) != set(right) or bool(r["safe"]) != hot.get(p, False):
            bad += 1
            print("K7 Continuation", r["version"], "has", sorted(set(got) - set(right)), "should have", sorted(set(right) - set(got)))
    print(f"K7 Continuation: {n} of {4 * len({q['account'] for q in market._read(k7.CONTINUE)})} small accounts checked on the first evening, all with the right stocks" if not bad else "TROUBLE")
    for name in ("k7_continued", "k8_continued"):
        held, by = page(name)["held"], defaultdict(float)
        for h in held:
            for p, v in h["parts"].items():
                by[p] += v
        known = set(room) | set(jumps) | set().union(*(best[p][:k7.BIG[p][1]] for p in best)) | set().union(*buy.values())
        out = [h["t"] for h in held if h["t"] not in known]
        bad += len(out)
        print(f"{name}: {len(held)} stocks, {sum(h['usd'] for h in held):.2f} dollars, not on any list: {out or 'none'} | share of the money by part: " + ", ".join(f"{p} {v:.1f}%" for p, v in by.items()))
    print("ALL AS THE RULES SAY" if not bad else f"{bad} THINGS APART")
    return bad


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
