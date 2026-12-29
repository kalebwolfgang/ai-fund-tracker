"""HEALTH (XLV): NEW DOLLARS IN THE NEWEST QUARTER, AND THE MARKET LIKED THE REPORT

RULE. Three numbers with equal say, each a rank among the health companies of that day (unknown = 0.5, at least two of the three must be known):
  1  new sales dollars: sales of the newest quarter less the same quarter a year earlier, against everything the firm owns (total assets)
  2  new profit dollars: the same for operating profit
  3  how the stock took its newest report
WHY. In health care the winners are firms with a launch (a drug, a device, a test, more insured members) that really brings in money. Growth in percent is fooled by tiny biotechs that go from 1 to 3 million;
new dollars against the size of the firm are not. Profit asks that the growth isn't bought. The reaction tells whether it was better than expected, and prices are known to follow such news slowly.
Biotechs without sales that keep selling stock fall away by themselves: no new sales, bigger losses.

TRIED IN ORDER (2012 to 2019 only, all looks in health_looks.csv; points a year against XLV, 2012-15 / 2016-19)
  1 steady growth + cash + calm -6.8 / +8.4 | 2 sales speeding up + profit up + reaction +4.9 / +7.7 | 3 growth + cash + fewer shares +2.2 / +3.2 | 4 = 2 + cash +1.8 / +5.7
  5 THIS RULE +12.2 / +14.3
  neighbours of 5: 6 no reaction +3.4 / +7.2 | 7 15 firms, keep 40 +5.9 / +8.7 | 8 no profit +6.7 / +7.0 | 9 no sales +0.8 / +9.8
  variants of 5: 10 last two reports +6.5 / +5.4 | 11 + sales speeding up +8.0 / +8.5 | 12 + more managers joining +10.7 / +10.2 | 13 ranked within drugs, devices, services +7.9 / +11.8 | 14 against price, not assets +7.6 / +3.2 | 15 + calm +1.7 / +7.1
  16 the reaction alone -0.4 / -1.5 (useless by itself: it only helps as a check on new dollars) | 17 = 12 with 15 firms, keep 40 +3.2 / +6.2
CAUTION. Neighbours 6 to 9 are ahead of XLV in both halves, but by about 5 to 7 points a year, not 13. The rule is the best of all looks, so part of its lead is luck."""
import numpy as np

N, KEEP = 10, 25


def score(P):
    assets = P.raw("total_assets")
    new = lambda k: P.at(np.where(assets > 0, (P.raw("q_" + k) - P.raw("q_" + k + "_ago")) / np.where(assets > 0, assets, 1), np.nan))
    r = np.stack([P.rank(x) for x in (new("revenue"), new("operating_income"), P.num("results__how the stock took its newest report"))]); known = np.isfinite(r)
    return np.where(known.mean(0) >= .5, np.where(known, r, .5).mean(0), np.nan)
