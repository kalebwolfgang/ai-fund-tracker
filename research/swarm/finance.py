"""FINANCE (banks, insurers, brokers and asset managers, landlords): GOOD, NOT DEAR, FEWER SHARES.

IDEA. A bank or insurer is worth its owners' money times the return it earns on it. So look for
  1  a return on the owners' money that lasts        (this year's, and the worst of the last 3 yearly looks)
  2  a high profit for the price                     (this year's profit, and the average profit a share of 3 yearly looks)
  3  fewer shares than before                        (against 1 year ago, and against 2 years ago)
Equal say for the three, each measured in two ways so that the picks don't hang on one way of measuring.
Every number is ranked only among companies of the same kind: banks and lenders | insurers | brokers, markets, asset managers | real estate.
Landlords: cash from the business in place of profit (write-offs eat their profit), and property (all assets) in place of the owners' money.

WHY IT SHOULD WORK. Growing fast is easy in finance (lend more, insure more, print shares) and usually ends badly. A firm that earns well, is cheap for it
and still needs no new shares leaves more of the profit to each owner, and buys its own stock at a good price.

WHAT WAS TRIED, IN ORDER (18 of 20 looks, 2012-2019 only; numbers in finance_looks.csv, points a year against XLF/VNQ in 2012-15 / 2016-19)
  1 return that lasts, profit a share up, fewer shares +0.4/-2.0 | 2 THE IDEA, each number one way +3.2/+3.5 | 3 careful lender: slow growth, no new shares, calm +0.7/-1.9
  4 getting better and noticed: profit up, climb, report +1.3/-2.7 | 5 idea 2, teams of 15 +0.1/+0.4 | 6 without shares -6.6/+1.8 | 7 without lasting return -0.8/+3.9
  8 plus climb +1.4/-1.2 | 9 plus payouts -2.6/+0.8 | 10 plus calm -0.2/-0.3 | 11 shares over 2 years only -1.8/+1.6 | 12 landlords by growth +2.8/-1.2
  13 plus insiders buying -1.8/+2.7 | 14 plus report well taken -1.9/-2.6 | 15 yield on 3 years' profit +4.4/+1.5 | 16 THIS RULE, each number two ways +3.7/+1.5
  17 idea 2 ranked in two groups, not four -0.1/+4.5 | 18 this rule, teams of 15 +0.4/+1.9
Look 2 had the prettier numbers, but shrank to +0.3 in teams of 15; this one keeps +1.2 there, so it hangs less on a few lucky names. Honest size of the edge: more like +1 than +2.6."""
import numpy as np, pandas as pd

N, KEEP = 10, 25


def score(P):
    g = P.sic // 100; kind = np.full(P.m, 2); kind[np.isin(g, [60, 61])] = 0; kind[np.isin(g, [63, 64])] = 1; kind[(g == 65) | (P.sic == 6798)] = 3; land = kind == 3

    def rank(x):
        x = P.at(x); x = np.where(np.isfinite(x), x, np.nan); out = np.full(x.shape, np.nan, np.float32)
        for k in range(4):
            j = np.flatnonzero(kind == k)
            if len(j): out[:, j] = pd.DataFrame(x[:, j]).rank(axis=1, pct=True).values
        return out

    def years(x, how):                                       # today, a year ago, two years ago; at least two known
        z = np.stack([x, P.back(x, 252), P.back(x, 504)]); return np.where(np.isfinite(z).sum(0) >= 2, how(z, 0), np.nan)

    two = lambda a, b: np.nanmean([a, b], 0)                 # both ways, or the one that is known
    with np.errstate(all="ignore"):
        import warnings; warnings.simplefilter("ignore", RuntimeWarning)
        so = P.raw("shares_out"); eq = P.raw("common_equity"); eq = np.where(np.isfinite(eq), eq, P.raw("total_equity")); eq = np.where(eq > 0, eq, np.nan)
        own = np.where(land, P.raw("operating_cash_flow"), P.raw("net_income")); back = own / np.where(land, P.raw("total_assets"), eq)
        good = two(rank(back), rank(years(back, np.nanmin)))
        cheap = two(rank(own / P.value), rank(years(own / so, np.nanmean) * so / P.value))
        fewer = two(rank(-so / P.back(so, 252)), rank(-so / P.back(so, 504)))
    a = np.stack([good, cheap, fewer]); known = np.isfinite(a)
    return np.where(P.OKD & (known.sum(0) >= 2), np.where(known, a, .5).mean(0), np.nan)
