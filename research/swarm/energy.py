"""ENERGY AND MATERIALS (XLE, XLB): "discipline inside its own kind".
IDEA. In a business that sells what everybody sells, nobody sets his price. Money is lost when everyone builds at the top of the price cycle and new shares pay for it. So: buy the companies that hold back.
RULE. Three numbers with equal say, each ranked only among companies of the same kind (oil and gas producers, oil services, refiners, pipelines, metals, mining and coal, chemicals, the rest):
  1 total assets grew least in a year   2 smallest part of the cash from the business spent on plants and wells   3 share count grew least in a year (or fell)
  Unknown = middle; at least two of the three must be known. The 10 best, kept while in the best 25. Ranking inside the kind keeps it from being a bet on or against oil, or on refiners.
TRIED, IN ORDER (2012-19 only; points a year against XLE/XLB, first half / second half; everything in energy_looks.csv):
  1 discipline ranked inside the ETF +6.5/+0.7 | 2 free cash, buybacks, no new shares +10.1/-1.8 (39% refiners) | 3 low debt, profit on assets, calm -2.0/+0.9 | 4 = 1 and 2 together +12.1/-2.3 | 5 = 4 inside its kind +2.5/+0.5
  6 doing better than peers +2.9/-3.4 | 7 insiders buying -9.5/-1.4 | 8 discipline and strength +8.2/-4.6 | 9 discipline and doing better +5.5/-5.4 | 10 THIS RULE +3.4/+4.7
  Neighbours of 10: 11 fifteen kept to 40 +4.4/+3.2 | 12 without asset growth +8.8/-0.8 | 13 without spending -5.9/+3.2 | 14 without new shares -1.1/+1.1 | 15 with debt not rising -4.9/-0.9 | 16 averaged with a year ago +4.9/+0.7
  17 with profit on assets +5.6/-0.9 | 18 half 1, half 10 +4.9/-0.3 | 19 kinds cut by two SIC digits +1.4/+2.0
  20 the function below as handed in +4.0/+4.2: look 10 gave the worst spending rank to 96 company-days with a missing cash number, here they count as unknown. (That fix was first run once outside the counter, in a check meant to show that this file equals look 10; look 20 records it.)
WEAK SPOTS. 10 is the best of about ten relatives, so its number is flattered; its relatives made from -3 to +4 a year, most of them +1.5 to +4. Leaving out one of the three hurts. About a fifth of the companies have no known spending number."""
import numpy as np, pandas as pd
N, KEEP = 10, 25


def kinds(sic):
    two, three = sic // 100, sic // 10
    return np.select([np.isin(three, (138, 353)), three == 291, np.isin(two, (46, 49, 51)), np.isin(two, (10, 12, 14, 33)), two == 28, np.isin(two, (13, 29))], [1, 2, 3, 4, 5, 0], 6)


def inside(P, x, kd):
    """0 to 1 among the companies of the same kind on that day; unknown where fewer than 4 are known."""
    x = np.where(P.OKD & np.isfinite(x), x, np.nan); out = np.full(x.shape, np.nan)
    for g in set(kd): j = np.flatnonzero(kd == g); c = np.isfinite(x[:, j]).sum(1)[:, None]; out[:, j] = np.where(c >= 4, (pd.DataFrame(x[:, j]).rank(axis=1).values - .5) / np.maximum(c, 1), np.nan)
    return out


def score(P):
    cash, spent = P.at(P.raw("operating_cash_flow")), P.at(P.raw("capital_expenditure")); part = np.where(cash > 0, spent / cash, np.where(np.isfinite(spent) & np.isfinite(cash), 9, np.nan)); kd = kinds(P.sic)
    a = np.stack([inside(P, -x, kd) for x in (P.num("results__assets growing"), part, P.num("results__more shares than a year ago"))]); known = np.isfinite(a).sum(0)
    return np.where(known >= 2, np.where(np.isfinite(a), a, .5).mean(0), np.nan)
