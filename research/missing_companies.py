"""How much do missing companies flatter the tests? (Dec 28, 2026)

OUTDATED THE SAME NIGHT: its answer (3 to 5 points a year) was too high, because a company that only changed its number counts as dead here.
honest.py has the better answer: hardly at all. Kept as a record.

data/prices.npz.xz holds only stocks that still trade today: companies that failed or were bought are not in it, although the notes said
they were. Of the stocks 20+ active funds held in early 2020, 35% are missing (Silicon Valley Bank, First Republic, Twitter, Xilinx...).
The SEC fund reports (../data/sec_funds) do have their prices, once a month. So here the same simple rules run twice on those monthly
prices: with EVERY company, and with only the ones in our price table. The gap is the flattery.

RULES. Month-end prices: exact closes for stocks in our table, funds' own reports for the missing ones (splits taken out). No dividends (SPY is without them too). Each month, among the 60% of stocks
with the most active managers (3 months late), buy the top n, equal money, 0.15% of what is traded. A company whose price stops is held at
its last price as cash, so a failure that no fund priced on the way down still looks better here than it was.
    cd research && python missing_companies.py
"""
import os
import pickle

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SEC = os.path.join(HERE, "..", "data", "sec_funds", "")


def table():
    p = pd.read_csv(SEC + "prices.csv.xz")
    with open(os.path.join(HERE, "data", "cusip_to_stock.pkl"), "rb") as f:
        c = pickle.load(f)
    p = p[p.k.str.len() == 9]
    sp = pd.read_csv(SEC + "splits.csv.xz")
    p["m"] = pd.PeriodIndex(p.d, freq="M")
    p = p[p.d == p.m.dt.end_time.dt.strftime("%Y-%m-%d")]
    # bring old prices to today's share count, number by number (each CUSIP has its own splits)
    p["f"] = 1.
    for k, g in sp.groupby("k"):
        i = p.k == k
        for r in g.itertuples():
            p.loc[i & (p.d <= r.d0), "f"] *= r.x
    p["p"] /= p.f
    p["s"] = p.k.map(c).fillna(p.k)             # one name for a company whose CUSIP changed
    q = p.sort_values("n").drop_duplicates(["s", "m"], keep="last").pivot(index="m", columns="s", values="p").sort_index()
    v = pd.read_csv(SEC + "moves.csv.xz")
    v = v[v.kind == "active"]
    v["s"], v["m"] = v.k.map(c).fillna(v.k), pd.PeriodIndex(v.mon, freq="M")
    h = v.groupby(["m", "s"]).holders.sum().unstack().reindex(columns=q.columns)
    global PARTS
    PARTS = {k: v.groupby(["m", "s"])[k].sum().unstack().reindex(columns=q.columns) for k in ("n_new", "n_up", "pts", "weight")}
    return q, h, set(c.values())


def spy(months):
    from kit import CLOSE, DATES, STOCKS
    x = pd.Series(CLOSE[:, STOCKS.index("SPY")], index=pd.PeriodIndex(DATES, freq="M")).groupby(level=0).last()
    return x.reindex(months)


def main():
    q, h, ours = table()
    # exact closes where our price table has the stock, the funds' prices only for the missing ones
    from kit import CLOSE, DATES, STOCKS
    x = pd.DataFrame(CLOSE, index=pd.PeriodIndex(DATES, freq="M"), columns=STOCKS).groupby(level=0).last().reindex(q.index)
    # missing ones: US and Canadian numbers only, and not one that a US price in our table already covers
    keep = [c for c in q.columns if c in ours or (len(c) == 9 and c[0].isdigit())]
    q, h = q[keep].copy(), h[keep]
    for c in keep:
        if c in x.columns:
            q[c] = x[c].values
    live = q.ffill(limit=2)
    end = {s: q[s].last_valid_index() for s in q}
    lr = np.log(live).diff()
    # in the funds' prices, a jump by a round number (2, 3, 4 ... or 1/2, 1/3 ...) or by more than 2.5 times is nearly always a split or a wrong price
    rnd = np.min([np.abs(lr.abs().values - np.log(k)) for k in (2, 3, 4, 5, 6, 7, 8, 10, 15, 20)], axis=0) < .06
    big = lr.abs().gt(np.log(2.5)) & (lr > 0) | (pd.DataFrame(rnd, index=lr.index, columns=lr.columns) & (lr > 0)) | (pd.DataFrame(rnd, index=lr.index, columns=lr.columns) & (lr > -2.4) & lr.shift(-1).abs().lt(.3))
    big.loc[:, [c in ours for c in lr.columns]] = False
    print("prices thrown out as impossible:", int(big.values.sum()))
    lr = lr.mask(big, 0)
    level = lr.fillna(0).cumsum().where(live.notna())
    hold = h.rolling(3, min_periods=1).sum().shift(3).reindex(q.index)      # funds report once a quarter; public about 2 months later, one more to be safe
    ours_ = np.array([s in ours for s in q.columns])
    print("stocks", len(ours_), "| in our price table", ours_.sum(), "| stopped before", q.index[-1] - 4, sum(e < q.index[-1] - 4 for e in end.values()))
    months, S = q.index, spy(q.index)
    ret = np.expm1(lr.fillna(0)).values
    start = 13
    ny = (len(months) - 1 - start) / 12
    sb = ((S.iloc[-1] / S.iloc[start]) ** (1 / ny) - 1) * 100
    print(f"from {months[start]} to {months[-1]}; SPY without dividends {sb:.1f}% a year")

    # the managers team: more first-time buyers, more buyers and bigger bets than is usual for this stock, and growing positions
    H = h.rolling(3, min_periods=1).sum()
    P = {k: x.reindex(columns=q.columns).rolling(3, min_periods=1).sum() for k, x in PARTS.items()}
    usual = lambda x: x - (x.shift(3) + x.shift(6) + x.shift(9) + x.shift(12)) / 4
    conv = np.log(P["weight"].clip(lower=.01) / H)
    odd = [z.shift(3).reindex(q.index) for z in (usual(P["n_new"] / (H + 3)), usual((P["n_new"] + P["n_up"]) / H), usual(P["pts"] / H), conv - conv.shift(3))]

    def run(kind, n, only_ours, seed=0, span=(start, len(months) - 1)):
        rng, w, val, vals, noise = np.random.default_rng(seed), np.zeros(q.shape[1]), 1., [1.], np.random.default_rng(seed).normal(size=q.shape[1])
        for t in range(span[0], span[1]):
            ok = live.iloc[t].notna().values & (hold.iloc[t].fillna(0).values >= 5) & (live.iloc[t].fillna(0).values >= 5)
            r = pd.Series(np.where(ok, hold.iloc[t].values, np.nan)).rank(pct=True).values
            ok &= r >= .4
            if only_ours:
                ok &= ours_
            if kind == "strength":
                a = pd.Series(np.where(ok, level.iloc[t - 1] - level.iloc[t - 12], np.nan)).rank(pct=True)
                b = pd.Series(np.where(ok, level.iloc[t] - level.iloc[t - 6], np.nan)).rank(pct=True)
                x = (a + b).values
            elif kind == "managers":
                x = sum(pd.Series(np.where(ok, z.iloc[t].values, np.nan)).rank(pct=True).fillna(.5) for z in odd).values
                x = np.where(ok, x, np.nan)
            else:
                noise = .7 * noise + .714 * rng.normal(size=len(noise))
                x = np.where(ok, noise, np.nan)
            top = np.argsort(-np.nan_to_num(x, nan=-9e9))[:n]
            new = np.zeros(len(w))
            new[top] = 1 / n
            val *= 1 - .0015 * np.abs(new - w).sum()
            g = 1 + ret[t + 1]
            port = (new * g).sum()
            val *= port
            w = new * g / port
            vals.append(val)
        y = (span[1] - span[0]) / 12
        s = ((S.iloc[span[1]] / S.iloc[span[0]]) ** (1 / y) - 1) * 100
        return (val ** (1 / y) - 1) * 100 - s
    mid = list(months).index(pd.Period("2023-12", "M"))
    print(f"\npoints a year ahead of SPY    {'with every company':>34} {'only companies in our table':>34}\n{'':28}{'to 2023   2024 on   all':>36}{'to 2023   2024 on   all':>36}")
    gaps = {}
    for kind, ns in (("strength", (10, 15, 20, 30, 40, 60)), ("managers", (15, 20, 30, 40, 60)), ("random", (30,))):
        for n in ns:
            line = f"{kind + ', ' + str(n) + ' stocks':28}"
            both = []
            for only in (False, True):
                v = [np.mean([run(kind, n, only, s, sp) for s in (range(1) if kind != "random" else range(30))]) for sp in ((start, mid), (mid, len(months) - 1), (start, len(months) - 1))]
                line += "      " + "".join(f"{x:+10.1f}" for x in v)
                both.append(v)
            gaps.setdefault(kind, []).append(np.subtract(both[1], both[0]))
            print(line, flush=True)
    print("\nFLATTERY, points a year (table only minus every company), average over the sizes:")
    for k, g in gaps.items():
        print(f"{k:12} to 2023 {np.mean(g, 0)[0]:+.1f} | 2024 on {np.mean(g, 0)[1]:+.1f} | all {np.mean(g, 0)[2]:+.1f}   (range {np.min(g, 0)[2]:+.1f} to {np.max(g, 0)[2]:+.1f})")


if __name__ == "__main__":
    main()
