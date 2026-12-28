"""Round 4 (Dec 28, 2026), the first on honest data (honest.py: gone companies included). Kaleb's idea: score each niche with moving averages against
SPY, and once a niche has enough points, let the other data say which of its stocks are worth it. Plus other ways to use strength.
THIS LIST WAS SAVED TO GITHUB BEFORE ANY OF IT WAS RUN.

PROMISING means: 7+ points a year ahead of SPY over all years, ahead of the live account in BOTH halves on the same honest data, and better than the
same thing with a random gate or random numbers in its place. Every number is the average of 3 draws of borrowed news.

NICHES. Stocks that moved together over the last 18 months, sorted again every 63 days into about one niche per 14 stocks, from past prices only, so no label made in
2026 is used. A second set uses the site's own 315 trends; a gone company joins the trend it moved with most.
POINTS, 0 to 5, one each: the niche's line against SPY is above its 50, 100 and 200 day average; it beat SPY over 6 months; over 60% of its stocks are above their own 50 day average.
        cd research && python niches_dec28.py [part parts]       results: niches_dec28.csv
"""
import csv
import functools
import os
import sys

import honest
from honest import *
HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, "niches_dec28.csv")


import company_results
import other_signals

DRAWS = 3
_need = ("all together", "insiders net", "not bet against")
S = {k: pad(x) for k, x in {**company_results.signals(), **other_signals.signals()}.items() if k in _need}
company_results.signals.cache_clear(); company_results.reports.cache_clear(); other_signals.signals.cache_clear()
pick = lambda s: rank(np.where(honest.kit.WIDE, s, -9))
r01 = lambda x: np.nan_to_num(pd.DataFrame(np.where(BUYABLE, x, np.nan)).rank(axis=1, pct=True).values, nan=.5)
c01 = lambda x: np.clip(x, 0, 1)
LV = np.cumsum(np.log1p(np.clip(RET, -.95, 3)), 0)
REL = np.cumsum(np.clip(honest.kit._rel, -.5, .7), 0)
ma = lambda x, k: pd.DataFrame(x).rolling(k, min_periods=k * 3 // 4).mean().values


def points(members, a, b, out, gl, gid):
    """Fills in the points of every niche's stocks for days a to b."""
    lo = max(a - 260, 1)
    lines = np.stack([np.cumsum(np.clip(honest.kit._rel[lo:b, m], -.3, .3).mean(1)) for m in members], 1)
    up50 = LV[lo:b] > ma(LV[lo:b], 50)
    p = sum((lines > ma(lines, k)).astype(int) for k in (50, 100, 200))
    p = p + (lines - np.r_[np.full((126, lines.shape[1]), np.inf), lines[:-126]] > 0)
    for i, m in enumerate(members):
        pp = p[a - lo:, i] + (up50[a - lo:, m].mean(1) > .6)
        out[a:b, m] = pp[:, None]
        gl[a:b, m] = (lines[a - lo:, i] - np.r_[np.zeros(126), lines[:-126, i]][a - lo:])[:, None]
        gid[a:b, m] = i


@functools.lru_cache(2)
def niches(kind):
    P, G, I = np.full((N, M), -1, np.int8), np.full((N, M), np.nan, np.float32), np.full((N, M), -1, np.int32)
    if kind == "trends":
        t = pd.read_csv(os.path.join(HERE, "..", "data", "labels", "trend_stocks.csv"), keep_default_na=False)
        t = dict(zip(t.us_ticker.str.replace("/", "-"), t.trend))
        lab = np.array([t.get(s, "") if t.get(s, "") != "Other" else "" for s in STOCKS], object)
        names = sorted(set(lab) - {""})
        r3 = np.add.reduceat(np.clip(honest.kit._rel[START - 260:], -.3, .3), np.arange(0, N - START + 260, 3), axis=0)
        L_ = np.stack([r3[:, lab == n].mean(1) for n in names], 1)
        for j in np.where(GONE)[0]:             # the trend it moved with while it traded
            i = np.where(np.add.reduceat(np.isfinite(CLOSE[START - 260:, j]).astype(int), np.arange(0, N - START + 260, 3)) > 0)[0]
            if len(i) > 60:
                x, y = r3[i, j] - r3[i, j].mean(), L_[i] - L_[i].mean(0)
                c = x @ y / (np.sqrt((x ** 2).sum() * (y ** 2).sum(0)) + 1e-9)
                if c.max() > .3:
                    lab[j] = names[int(c.argmax())]
    for a in range(START, N, 63):
        b, ok = min(a + 63, N), np.where(BUYABLE[a])[0]
        if kind == "trends":
            mem = [ok[lab[ok] == n] for n in names]
        else:
            x = np.add.reduceat(np.clip(honest.kit._rel[a - 378:a + 1, ok], -.15, .15), np.arange(0, 379, 3), axis=0)
            z = (x - x.mean(0)) / (x.std(0) + 1e-9)
            d = np.sqrt((1 - np.clip(z.T @ z / len(z), -1, 1)) / 2)
            np.fill_diagonal(d, 0)
            g = fcluster(linkage(squareform(d, checks=False), "ward"), max(len(ok) // 14, 20), "maxclust")
            mem = [ok[g == i] for i in np.unique(g)]
        points([m for m in mem if len(m) >= 3], a, b, P, G, I)
    return P, G, I


def random_points(seed):
    """Niches with points dealt at random, changing as slowly as real ones."""
    P, _, I = niches("moves")
    g, out = np.random.default_rng(seed), np.full((N, M), -1, np.int8)
    for a in range(START, N, 63):
        b = min(a + 63, N)
        n = I[a].max() + 1
        deal = g.permutation(n)
        first = np.array([np.argmax(I[a] == i) for i in range(n)])
        ok = I[a] >= 0
        out[a:b, ok] = P[a:b][:, first[deal[I[a][ok]]]]
    return out


L = lambda: live_teams()
strength, fame, managers = (lambda: c01(L()[0])), (lambda: c01(L()[1])), (lambda: c01(L()[2]))
results, insiders, unbet = (lambda: r01(S["all together"])), (lambda: r01(S["insiders net"])), (lambda: r01(S["not bet against"]))
gate = lambda P, x, need=4: [pick(np.where(P >= need, x, x - 2))]                # stocks of niches with enough points first, the rest far behind
hot = lambda: niches("moves")[0]
site = lambda: niches("trends")[0]
vol = lambda: pd.DataFrame(np.clip(honest.kit._rel, -.5, .7)).rolling(252, min_periods=200).std().values
half = lambda: REL - np.r_[np.full((126, M), np.nan), REL[:-126]]
year = lambda: np.r_[np.full((252, M), np.nan), REL[231:-21] - REL[:-252]]
high = lambda: LV - pd.DataFrame(LV).rolling(252, min_periods=200).max().values
everything = lambda: (strength() + fame() + managers() + results() + insiders() + unbet()) / 6


def brake(p):
    """Everything in SPY while SPY is under its 200 day average (seen the day before), 0.3% for each move."""
    lv = np.log(SPY_LEVEL)
    on = np.r_[True, (lv >= ma(lv[:, None], 200)[:, 0])[:-1]][START:END + 1][:-1]
    r = np.where(on, np.diff(np.log(p)), np.diff(np.log(BASE))) - .003 * np.r_[0, np.abs(np.diff(on.astype(int)))]
    return np.r_[1, np.exp(np.cumsum(r))]


IDEAS = {
    "NOW: three teams": lambda: account(L()),
    "strength alone": lambda: account([L()[0]]),
    # Kaleb's idea: hot niches first, then the other data picks the stock
    "hot niche, picked by strength": lambda: account(gate(hot(), strength())),
    "hot niche, picked by managers": lambda: account(gate(hot(), managers())),
    "hot niche, picked by fame": lambda: account(gate(hot(), fame())),
    "hot niche, picked by company results": lambda: account(gate(hot(), results())),
    "hot niche, picked by managers + results + fame": lambda: account(gate(hot(), managers() + results() + fame())),
    "hot niche, picked by everything": lambda: account(gate(hot(), everything())),
    "hot niche, picked by who lags in it": lambda: account(gate(hot(), 1 - strength())),
    "niche must have all 5 points, picked by strength": lambda: account(gate(hot(), strength(), 5)),
    "niche must have all 5 points, picked by everything": lambda: account(gate(hot(), everything(), 5)),
    "site's 315 trends, 4+ points, picked by strength": lambda: account(gate(site(), strength())),
    "site's 315 trends, 4+ points, picked by everything": lambda: account(gate(site(), everything())),
    "strength + niche points, half each": lambda: account([pick(strength() + c01(hot() / 5.))]),
    "strongest niches, any stock in them": lambda: account([pick(r01(niches("moves")[1]) + 1e-3 * strength())]),
    "leaders of their own niche": lambda: account([pick(r01(half() - niches("moves")[1]) + r01(year()))]),
    # other ways to use strength
    "steady climbers: strength for each bit of bumpiness": lambda: account([pick(r01(half() / vol()) + r01(year() / vol()))]),
    "near their one-year high": lambda: account([pick(r01(high()) + 1e-3 * strength())]),
    "strength + company results": lambda: account([pick(strength() + .5 * results())]),
    "strength + managers in one score": lambda: account([pick(strength() + .5 * managers())]),
    "strength + managers + fame in one score": lambda: account([pick(strength() + .3 * managers() + .3 * fame())]),
    "two teams: strength, and hot niche picked by everything": lambda: account([L()[0]] + gate(hot(), everything())),
    "two teams: strength and managers": lambda: account([L()[0], L()[2]]),
    "strength alone, in SPY while SPY is under its 200 day average": lambda: brake(account([L()[0]])),
    "three teams, in SPY while SPY is under its 200 day average": lambda: brake(account(L())),
}
for s in range(6):
    IDEAS[f"random hot niches, picked by strength {s + 1}"] = lambda s=s: account(gate(random_points(s), strength()))
    IDEAS[f"random hot niches, picked by everything {s + 1}"] = lambda s=s: account(gate(random_points(20 + s), everything()))
    IDEAS[f"strength + random numbers {s + 1}"] = lambda s=s: account([pick(strength() + .5 * c01(random_team(BUYABLE & honest.kit.WIDE, 500 + s)))])


def main():
    done = set()
    if os.path.exists(FILE):
        with open(FILE, encoding="utf-8") as f:
            done = {r["idea"] for r in csv.DictReader(f)}
    part, parts = (int(x) for x in (sys.argv[1:] or ["0", "1"]))
    for i, (k, f) in enumerate(IDEAS.items()):
        if k in done or i % parts != part:
            continue
        ps = []
        for d in range(1 if k.startswith("random") or "random numbers" in k else DRAWS):
            borrow(d)
            ps.append(f())
        os.makedirs("/tmp/curves4", exist_ok=True)
        np.save("/tmp/curves4/" + "".join(c if c.isalnum() else "_" for c in k), np.array(ps))
        m = lambda g: round(float(np.mean([g(p) for p in ps])), 2)
        ys = [by_year(p) for p in ps]
        row = [k, m(lambda p: yearly(p, OLD)), m(lambda p: yearly(p, (MID[0], END))), m(yearly), m(lambda p: (p / np.maximum.accumulate(p) - 1).min() * 100)] + [round(float(np.mean([y[a][0] - y[a][1] for y in ys])), 1) for a in ys[0]]
        new = not os.path.exists(FILE)
        with open(FILE, "a", encoding="utf-8", newline="") as g:
            w = csv.writer(g, lineterminator="\n")
            if new:
                w.writerow(["idea", "ahead_2020_23", "ahead_2024_26", "ahead_all", "worst_drop"] + [f"ahead_{a}" for a in ys[0]])
            w.writerow(row)
        print(row, flush=True)


if __name__ == "__main__":
    main()
