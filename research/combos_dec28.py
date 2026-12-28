"""Round 1 of combos with the new data (Dec 28, 2026). Can anything beat the live three-team account?

THE LIST BELOW WAS SAVED TO GITHUB BEFORE ANY OF IT WAS RUN. The bar is the usual one: ahead of the present account in BOTH 2020-23
and 2024-26, and clearly better than random picks put in the same place. With this many ideas a few will look good by luck, so the
random runs are judged by their best one too.

    cd research && python combos_dec28.py            runs everything not run yet; results go in combos_dec28.csv, one line each
"""
import csv
import os
import sys

import company_results
import other_signals
from kit import *

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "combos_dec28.csv")
S = {**company_results.signals(), **other_signals.signals()}
L = live_teams()
pick = lambda s: rank(np.where(WIDE, s, -9))
r01 = lambda k: np.nan_to_num(pd.DataFrame(np.where(BUYABLE, S[k], np.nan)).rank(axis=1, pct=True).values, nan=.5)      # 0 to 1, unknown = middle


def team(k):
    """A signal as a team of its own, among the same stocks as the live teams; strength breaks ties."""
    return pick(centered(S[k], BUYABLE & WIDE & np.isfinite(S[k])) + 3e-4 * np.nan_to_num(STRENGTH))


def skip(teams, ks, worst=.2):
    """The live teams, but never a stock in the worst fifth on any of these."""
    bad = np.zeros((N, M), bool)
    for k in ks:
        bad |= np.nan_to_num(pd.DataFrame(np.where(BUYABLE & WIDE, S[k], np.nan)).rank(axis=1, pct=True, method="max").values, nan=1.) <= worst
    return [pick(np.where(bad, -5, x)) for x in teams]


def evidence():
    return (r01("all together") + r01("insiders net") + r01("not bet against")) / 3


def average():
    return sum(np.clip(x, 0, 1) for x in L) / 3


def agree():
    """Second best of the three teams' opinions: high only when at least two teams like the stock."""
    return pick(np.sort(np.stack(L), 0)[1])


def learned():
    """Weights learned only from the past: every 63 days, how well each signal's rank lined up with the next 21 days' return so far.
    Starts from equal weights and moves away from them slowly."""
    F = [np.clip(x, 0, 1) - .5 for x in L] + [r01(k) - .5 for k in ("sales speeding up", "profit", "margins", "fewer shares", "profitable", "insiders net", "Congress buying", "not bet against")]
    lr = np.cumsum(np.log1p(np.clip(RET, -.9, 3)), 0)
    A, B, w0 = np.zeros((len(F), len(F))), np.zeros(len(F)), np.r_[np.full(3, .02), np.full(len(F) - 3, .005)]
    out, w, seen = np.full((N, M), -9., np.float32), w0, START - 21
    for t in range(START, N):
        if (t - START) % 63 == 0:
            while seen + 22 <= t:               # only windows that have ended
                if BUYABLE[seen].any():
                    j = BUYABLE[seen] & WIDE[seen]
                    x = np.stack([f[seen][j] for f in F], 1)
                    y = pd.Series(lr[seen + 22 - 1][j] - lr[seen + 1 - 1][j]).rank(pct=True).values - .5
                    A += x.T @ x / j.sum()
                    B += x.T @ y / j.sum()
                seen += 21
            lam = 2.
            w = np.linalg.solve(A + lam * np.eye(len(F)), B + lam * w0)
        out[t] = sum(a * f[t] for a, f in zip(w, F))
    learned.w = dict(zip(["strength", "fame", "managers", "sales speeding up", "profit", "margins", "fewer shares", "profitable", "insiders net", "Congress", "not bet against"], w.round(4)))
    return pick(out)


TEN = [i for i, v in enumerate(VERSIONS) if v["size"] == 10]
winners = lambda: pick(np.clip(L[0], 0, 1) * r01("all together"))
IDEAS = {
    # A. a fourth team
    **{f"4th team: {k}": (lambda k=k: account(L + [team(k)])) for k in ("sales speeding up", "profit", "profitable", "all together", "insiders buying", "insiders net", "Congress buying", "not bet against")},
    # B. the same three teams, but some stocks are off limits
    "skip worst fifth: results": lambda: account(skip(L, ["all together"])),
    "skip worst fifth: bet against": lambda: account(skip(L, ["not bet against"])),
    "skip worst fifth: insiders selling": lambda: account(skip(L, ["insiders net"])),
    "skip worst fifth: results or bet against": lambda: account(skip(L, ["all together", "not bet against"])),
    "skip worst fifth: shrinking profit": lambda: account(skip(L, ["profit"])),
    # C. the new evidence mixed into the teams
    "strength + results": lambda: account([pick(L[0] + r01("all together") / 2), L[1], L[2]]),
    "managers + insiders": lambda: account([L[0], L[1], pick(L[2] + r01("insiders net") / 2)]),
    "fame + results": lambda: account([L[0], pick(L[1] + r01("all together") / 2), L[2]]),
    "all teams + all new evidence": lambda: account([pick(x + evidence() / 2) for x in L]),
    # D. built differently
    "one score: average of the 3 teams": lambda: account([pick(average())]),
    "one score: 3 teams + all new evidence": lambda: account([pick(average() * 3 + evidence() * 3)]),
    "only stocks two teams agree on": lambda: account([agree()]),
    "4th team: stocks two teams agree on": lambda: account(L + [agree()]),
    "growing winners instead of strength": lambda: account([winners(), L[1], L[2]]),
    "4th team: growing winners": lambda: account(L + [winners()]),
    "5 teams: + results + insiders": lambda: account(L + [team("all together"), team("insiders net")]),
    "6 teams: + results + insiders + not bet against": lambda: account(L + [team("all together"), team("insiders net"), team("not bet against")]),
    "weights learned from the past, one team": lambda: account([learned()]),
    "4th team: weights learned from the past": lambda: account(L + [learned()]),
    "only the 10-stock versions": lambda: account(L, versions=TEN),
    "only the 10-stock versions, skip results or bet against": lambda: account(skip(L, ["all together", "not bet against"]), versions=TEN),
}
# E. chance: meaningless picks in the same places
for s in range(12):
    IDEAS[f"random 4th team {s + 1}"] = lambda s=s: account(L + [random_team(BUYABLE & WIDE, 100 + s)])
for s in range(8):
    IDEAS[f"random skip {s + 1}"] = lambda s=s: account([pick(np.where((lambda q: (q >= 0) & (q <= .2))(random_team(BUYABLE & WIDE, 200 + s)), -5, x)) for x in L])


def main():
    done = set()
    if os.path.exists(FILE):
        with open(FILE, encoding="utf-8") as f:
            done = {r["idea"] for r in csv.DictReader(f)}
    part, parts = (int(x) for x in (sys.argv[1:] or ["0", "1"]))
    jobs = [("NOW: three teams", now)] + list(IDEAS.items())
    for i, (k, f) in enumerate(jobs):          # IDEAS and FILE can be swapped by a later round
        if k in done or i % parts != part:
            continue
        p = f()
        os.makedirs("/tmp/curves", exist_ok=True)
        np.save("/tmp/curves/" + "".join(c if c.isalnum() else "_" for c in k), p)
        y = by_year(p)
        row = [k, round(yearly(p, OLD), 2), round(yearly(p, (MID[0], END)), 2), round(yearly(p), 2), round((p / np.maximum.accumulate(p) - 1).min() * 100, 1)] + [round(a - b, 1) for a, b in y.values()]
        new = not os.path.exists(FILE)
        with open(FILE, "a", encoding="utf-8", newline="") as g:
            w = csv.writer(g, lineterminator="\n")
            if new:
                w.writerow(["idea", "ahead_2020_23", "ahead_2024_26", "ahead_all", "worst_drop"] + [f"ahead_{a}" for a in y])
            w.writerow(row)
        print(row, flush=True)


if __name__ == "__main__":
    main()
