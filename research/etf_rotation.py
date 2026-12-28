"""Round 5 (Dec 28, 2026): moving money between broad and industry ETFs instead of picking stocks (Kaleb's suggestion). SAVED TO GITHUB BEFORE ANY RUN.

120 ETFs that already existed in January 2018 (../data/outside/etf_prices.csv.xz), dividends in. Decided at one close, bought at the next, 0.05% of what is traded
(big ETFs are cheaper to trade than single stocks). Checked every 21 days on 21 different start days, averaged, so luck with dates is out.
Only US stock ETFs count unless it says "all": no bonds, gold, countries. An ETF can't be bought next to one it moves in step with (over 0.92), or it would be the same bet twice.
Ways to choose, each with the best 3, 5 and 10:  "6 months" and "year" against SPY; "points" = Kaleb's moving average points (above its 50, 100, 200 day average against SPY,
ahead over 6 months and over 3 months), ties by 6 months; "steady" = 6 months for each bit of bumpiness; "managers" = what active managers add to the stocks they own isn't tested here.
        cd research && python etf_rotation.py
"""
import os

import numpy as np
import pandas as pd

from kit import BASE, DATES, END, MID, NEW_, OLD, SPY, START, day, show, yearly

HERE = os.path.dirname(os.path.abspath(__file__))
x = pd.read_csv(os.path.join(HERE, "..", "data", "outside", "etf_prices.csv.xz"))
C = x.pivot(index="day", columns="etf", values="close").reindex(DATES).ffill(limit=3)
D = x.pivot(index="day", columns="etf", values="dividend").reindex(DATES).fillna(0).astype(float)
R = ((C + D) / C.shift(1) - 1).fillna(0)
OTHER = set("TLT IEF LQD HYG GLD SLV DBC USO UUP EEM EFA EWJ EWG EWU EWY EWT EWZ INDA MCHI KWEB FXI ASHR EWW MORT".split())
E = [e for e in C if e != "SPY"]
US = [e for e in E if e not in OTHER]
rel = np.log1p(R).sub(np.log1p(SPY), axis=0)
L = rel.cumsum()


def scores(kind):
    if kind == "6 months":
        return L - L.shift(126)
    if kind == "year":
        return L.shift(21) - L.shift(252)
    if kind == "steady":
        return (L - L.shift(126)) / rel.rolling(126).std()
    p = sum((L > L.rolling(k).mean()).astype(float) for k in (50, 100, 200)) + (L > L.shift(126)) + (L > L.shift(63))
    return p + (L - L.shift(126)).rank(axis=1, pct=True) * .5


def run(kind, n, names, off, step=21, seed=None, keep=False):
    s = scores(kind)[names].values if seed is None else np.random.default_rng(seed).normal(size=(len(DATES) // step + 2, len(names)))
    r, w, cash, out = R[names].values, np.zeros(len(names)), 1., [1.]
    for t in range(START, END):
        w = w * (1 + r[t + 1])
        cash *= 1 + SPY[t + 1]
        if (t - START) % step == off:
            q = s[t] if seed is None else s[(t - START) // step]
            c = np.corrcoef(r[t - 125:t + 1].T)
            pick = []
            for j in np.argsort(-np.nan_to_num(q, nan=-9e9)):
                if len(pick) < n and np.isfinite(q[j]) and all(c[j, i] < .92 for i in pick):
                    pick.append(j)
            tot = w.sum() + cash
            new = np.zeros(len(w))
            new[pick] = tot / n
            tot *= 1 - .0005 * (np.abs(new - w).sum() + abs(cash)) / tot
            w, cash = new * tot / max(new.sum(), 1e-9), 0.
        out.append(w.sum() + cash)
    return np.array(out)


if __name__ == "__main__":
    for label, names in (("US stock ETFs", US), ("all 119", E)):
        for kind in ("6 months", "year", "points", "steady"):
            for n in (3, 5, 10):
                show(f"{label}: {kind}, best {n}", np.mean([run(kind, n, names, o) for o in range(0, 21, 3)], 0))
        show(f"{label}: random 5, average of 10", np.mean([run("", 5, names, o, seed=o) for o in range(10)], 0))
