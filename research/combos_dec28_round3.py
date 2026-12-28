"""Round 3 (Dec 28, 2026): trying to break round 2's surprise, that the strength team alone beat all three teams together.
THIS LIST WAS SAVED TO GITHUB BEFORE ANY OF IT WAS RUN. It was picked after seeing rounds 1 and 2, so good numbers here are partly hindsight.

1. Start-day luck: the same rules begun on other days gave results a point or more apart. "x4" runs every setting on four times as many days.
2. How much money strength should get: a smooth climb means a real effect, a lone peak means luck.
3. Strength without news, to see which part does the work.
4. 2019, a year no earlier test touched. Strength is rebuilt from prices, stocks are those trading $5M+ a day at $5+. Compare with random picks there.
5. FINRA's real short interest (kept in the private repo short-data; only overall results are written here). Counted from 9 trading days after
   the count's date, a bit later than FINRA publishes.
        cd research && python combos_dec28_round3.py [part parts]      results: combos_dec28_round3.csv
"""
import glob
import re

import combos_dec28 as one
import kit
from combos_dec28 import *

one.FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "combos_dec28_round3.csv")
SHORT = os.environ.get("SHORT_DATA", "/home/claude/short-data/data")
X4 = []
for block in range(4):                          # the 24 usual settings on 4 different sets of days
    while (len(kit.VERSIONS) % 12) != block * 3 % 12:
        kit.VERSIONS.append(dict(kit.VERSIONS[0]))
    for v in kit.VERSIONS[:24]:
        X4.append(len(kit.VERSIONS))
        kit.VERSIONS.append(dict(v))
X4_TEN = [i for i in X4 if kit.VERSIONS[i]["size"] == 10]
fr = pick(L[1] + r01("all together"))


def mix(teams, shares, versions=range(24)):
    """Fixed shares of the money, set back every 63 days at the usual cost."""
    c = np.stack([account([x], versions=versions) for x in teams])
    g, s = np.concatenate([np.ones((len(teams), 1)), c[:, 1:] / c[:, :-1]], 1), np.array(shares, float) / sum(shares)
    m, out = s.copy(), np.empty(c.shape[1])
    for t in range(c.shape[1]):
        m = m * g[:, t]
        if t % 63 == 0:
            m = s * m.sum() * (1 - COST * np.abs(s - m / m.sum()).sum())
        out[t] = m.sum()
    return out


def rebuilt_strength():
    """The strength score from prices alone, as collector/votes.py makes it, without news."""
    beat, lv = np.cumsum(kit._rel, 0), np.cumsum(np.log1p(np.clip(RET, -.9, 3)), 0)
    lag = lambda x, k: np.concatenate([np.full((k, M), np.nan), x[:-k]])
    return [lag(beat, 21) - lag(beat, 252), beat - lag(beat, 126), lv - pd.DataFrame(lv).rolling(200).mean().values]


def year_2019(kind, seed=0):
    usual = pd.DataFrame(np.nan_to_num(DOLLARS)).rolling(63, min_periods=60).median().values
    ok = (np.nan_to_num(CLOSE) >= 5) & (usual >= 5e6)
    fund = ~np.isin(np.arange(M), [j for s, j in ((s, j) for j, s in enumerate(STOCKS)) if np.isfinite(S["profit"][:, j]).any()])
    ok[:, fund] = False
    a, b = day("2019-02-01"), day("2020-01-31")
    rk = lambda x: np.nan_to_num(pd.DataFrame(np.where(ok, x, np.nan)).rank(axis=1, pct=True).values - .5)
    x = sum(rk(z) for z in rebuilt_strength()) if kind == "strength" else np.random.default_rng(400 + seed).normal(size=(1, M)).repeat(N, 0)
    kit.START, kit.END, keep = a, b, (kit.START, kit.END)
    p = account([rank(x, ok)])
    kit.START, kit.END = keep
    s = SPY_LEVEL[a:b + 1] / SPY_LEVEL[a]
    print(f"2019 {kind} {seed}: {p[-1] - 1:+.1%} against SPY {s[-1] - 1:+.1%}; stocks to choose from {int(ok[a:b].sum(1).mean())}", flush=True)
    return p


def shorts():
    x = pd.concat([pd.read_csv(f, usecols=["settlementDate", "symbolCode", "currentShortPositionQuantity", "previousShortPositionQuantity", "averageDailyVolumeQuantity", "marketClassCode"]) for f in sorted(glob.glob(SHORT + "/short_*.csv.xz"))])
    x = x[~x.marketClassCode.isin(["OTC", "OTCBB"])]
    col = {re.sub("[^A-Z0-9]", "", s): j for j, s in enumerate(STOCKS)}
    x["c"] = x.symbolCode.astype(str).str.upper().str.replace("[^A-Z0-9]", "", regex=True).map(col)
    x = x.dropna(subset=["c"])
    days, low, less = sorted(x.settlementDate.unique()), np.full((N, M), np.nan), np.full((N, M), np.nan)
    at = [np.searchsorted(DATES, d, "right") - 1 + 9 for d in days] + [N]
    for i, d in enumerate(days):
        g = x[x.settlementDate == d]
        c, n, p, v = g.c.astype(int).values, g.currentShortPositionQuantity.values, g.previousShortPositionQuantity.values, g.averageDailyVolumeQuantity.values
        if at[i] < N:
            row1, row2 = np.full(M, np.nan), np.full(M, np.nan)
            row1[c], row2[c] = -n / np.maximum(v, 1), -np.log((n + 1e4) / (p + 1e4))
            low[at[i]:at[i + 1]], less[at[i]:at[i + 1]] = row1, row2
    S["few shorted"], S["shorts leaving"] = low, less
    print("short interest known for", f"{(np.isfinite(low) & BUYABLE)[START:].sum() / BUYABLE[START:].sum():.0%} of buyable stock days", flush=True)


def short(f):
    def run():
        if "few shorted" not in S:
            shorts()
        return f()
    return run


IDEAS = {
    "three teams x4": lambda: account(L, versions=X4), "strength alone x4": lambda: account([L[0]], versions=X4), "strength alone x4, 10 stocks": lambda: account([L[0]], versions=X4_TEN),
    "fame + results x1, x4": lambda: account([L[0], fr, L[2]], versions=X4),
    **{f"strength gets {int(w * 100)}%, x4": (lambda w=w: mix(L, [w, (1 - w) / 2, (1 - w) / 2], X4)) for w in (1 / 3, .5, .65, .8)},
    "strength 50%, fame + results 25%, managers 25%, x4": lambda: mix([L[0], fr, L[2]], [2, 1, 1], X4),
    "strength 50%, managers 50%, x4": lambda: mix([L[0], L[2]], [1, 1], X4),
    "strength without news": lambda: account([pick(STRENGTH)], versions=X4),
    "strength without news + the other two": lambda: account([pick(STRENGTH), L[1], L[2]], versions=X4),
    "strength alone, any stock (not only the most managed)": lambda: account([rank(STRENGTH + NEWS / 2)], versions=X4),
    **{f"fame + something random x1 {s + 1}": (lambda s=s: account([L[0], pick(L[1] + np.clip(random_team(BUYABLE & WIDE, 350 + s), 0, 1)), L[2]])) for s in range(8)},
}
FINRA = {
    "FINRA 4th team: few shorted": lambda: account(L + [team("few shorted")]), "FINRA 4th team: shorts leaving": lambda: account(L + [team("shorts leaving")]),
    "FINRA skip worst fifth: heavily shorted": lambda: account(skip(L, ["few shorted"])), "FINRA skip worst fifth: shorts piling in": lambda: account(skip(L, ["shorts leaving"])),
    "FINRA strength alone, skip heavily shorted": lambda: account(skip([L[0]], ["few shorted"])), "FINRA strength alone, skip shorts piling in": lambda: account(skip([L[0]], ["shorts leaving"])),
    "FINRA 4th team: strong AND heavily shorted (squeeze)": lambda: account(L + [pick(np.clip(L[0], 0, 1) * (1 - r01("few shorted")))]),
}
IDEAS.update({k: short(f) for k, f in FINRA.items()} if glob.glob(SHORT + "/short_*.csv.xz") else {})
one.IDEAS = IDEAS

if __name__ == "__main__":
    if sys.argv[1:] == ["2019"]:
        year_2019("strength")
        for s in range(8):
            year_2019("random", s)
    else:
        one.main()
