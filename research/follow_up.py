"""Tougher checks on what stood out in the ten buckets (Dec 28, 2026). SAVED TO GITHUB BEFORE ANY RUN; chosen AFTER seeing the first scores, so these can only kill an idea, not prove one.     results: follow_up.csv
(1) Industries that climbed: only the 1,500 biggest companies, industries of 5 or more; and what the best and worst fifth of industries then made.   (2) Stocks that ran ahead of their industry last month fall back: the same, biggest 800 apart.
(3) Buybacks, big Congress buys, insider's first sale in 2 years: money made, not only rank, in the 1,500 biggest and each half.     (4) Avoiding: what the wildest, biggest-loss, most-shorted tenth cost.
Money = average extra return of the tenth against all ranked stocks of similar size, per span, with SURE. Fresh prices on the day of buying only."""
from all_buckets import *

rows = []
Y = size_later()
V = value()[DAYS]
order = (-np.where(CELL[DAYS] >= 0, np.nan_to_num(V), -1)).argsort(1).argsort(1)
W = {"1,500 biggest": (order < 1500) & (CELL[DAYS] >= 0), "biggest 800": (order < 800) & (CELL[DAYS] >= 0), "801 to 4,000": (order >= 800) & (CELL[DAYS] >= 0)}
half = np.where(MONTH[DAYS] < HALF)[0][-1] + 1
cum = np.cumsum(LR, 0, dtype=np.float64).astype(np.float32)
B = {k: cum[DAYS] - cum[np.maximum(DAYS - k, 0)] for k in (21, 126, 252)}
ind = np.where(CO.sic.fillna(0) > 0, CO.sic.fillna(0).astype(int) // 10, -1)


def money(name, x, group, share=.1, sides=("high", "low")):
    for side in sides:
        s = []
        for i, (sn, h) in enumerate(SPANS.items()):
            m = np.full(len(DAYS), np.nan)
            for t in range(len(DAYS)):
                g = np.isfinite(x[t]) & np.isfinite(Y[i, t]) & W[group][t]
                if g.sum() < 100:
                    continue
                a, b = x[t, g], Y[i, t, g]
                pick = a >= np.quantile(a, 1 - share) if side == "high" else a <= np.quantile(a, share)
                if pick.mean() < share * 3 and pick.sum() >= 5:
                    m[t] = b[pick].mean() - b.mean()
            a, b, c = tval(m, h), tval(m[:half], h), tval(m[half:], h)
            rows.append(dict(name=name, group=group, side=side, span=sn, extra=a[0] * 100, sure=a[1], old=b[0] * 100, new=c[0] * 100, old_sure=b[1], new_sure=c[1]))
            s.append(f"{sn} {a[0] * 100:+.1f} ({a[1]:+.1f}; {b[0] * 100:+.1f}/{c[0] * 100:+.1f})")
        print(f"{name:42} {group:14} {side:5} " + "  ".join(s), flush=True)


def by_industry(x, group):
    ok = W[group] & (ind >= 0)[None]
    d = pd.DataFrame(np.where(ok, np.expm1(x), np.nan)).T
    g = d.groupby(ind)
    return np.where(ok, g.transform("mean").where(g.transform("count") >= 5).T.values, np.nan)


for grp in W:
    for k, n in ((21, "month"), (126, "6 months"), (252, "year")):
        m = by_industry(B[k], grp)
        money(f"industry climbed, {n} (best / worst fifth)", m, grp, .2)
        if k == 21:
            money("ahead of its industry, month", np.where(np.isfinite(m), B[k] - np.log1p(m), np.nan), grp)
F = {b: files(b) for b in ("prices", "results", "congress", "insiders", "against")}
for grp in W:
    money("buybacks against price", F["results"]["buybacks against price"], grp, sides=("high",))
    money("research against price", F["results"]["research against price"], grp, sides=("high",))
    money("operating profit on assets", F["results"]["operating profit on assets"], grp)
    money("big Congress buys", np.where(F["congress"]["big buys ($50,000+), half year"] > 0, F["congress"]["big buys ($50,000+), half year"], np.nan), grp, .2, sides=("high",))
    money("wildest (bumps, year)", F["prices"]["bumps, year"], grp)
    money("most shorted (FINRA)", F["against"]["FINRA shorts, share of the company"], grp)
    money("days to buy back (FINRA)", F["against"]["FINRA days to buy them back"], grp)
    money("new stock sold", F["results"]["new stock sold against price"], grp, sides=("high",))
pd.DataFrame(rows).round(2).to_csv(os.path.join(HERE, "follow_up.csv"), index=False)
