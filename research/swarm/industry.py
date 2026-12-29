"""INDUSTRY (XLI, XLU): good businesses, cheap for their cash, that give it back to their owners.

RULE. Average of four ranks inside the area, equal say (unknown = 0.5, at least half must be known):
  1 lasting cash returns: a year's operating cash flow on total assets, average of now, 1 year ago and 2 years ago
  2 free cash against price   3 buybacks against price   4 fewer shares than a year ago
The 10 best, kept while in the best 25.

WHY. In this area many companies need heavy plants and live by cycles. Few earn much cash on their assets year after year (parts and repair, dominant
routes, services with little plant). The price side keeps out the ones already paid for, and buybacks with fewer shares show the cash is real and
reaches the owners instead of going into empire building at the top of the cycle.

TRIED, IN ORDER (19 of 20 looks, all in industry_looks.csv; points a year against XLI/XLU in 2012-15 | 2016-19):
  1 lasting compounders +2.0 | +6.1   2 margin, sales and profit up -0.8 | +1.2   3 THIS RULE, machines and utilities ranked apart +3.4 | +6.9
  4 steady climbers with returns +6.7 | +2.6   5 ideas 3 and 4 in one +5.8 | +2.6   6 orders cycle +5.1 | -1.6   7 real cash, asset light -1.3 | +2.6
  8 idea 3 with a climb +3.5 | +2.4   9 idea 1 with a climb +3.6 | +3.9   10 idea 3 with 15 companies +2.6 | +4.7   11 idea 3 with operating profit +1.9 | +5.9
  12 the same without price +1.7 | +5.4   13 idea 3 with small swings +3.0 | +4.9   14 managers buying, few owners +1.0 | +9.1
  15 THIS RULE, one list +7.1 | +6.7   16 it with 15 companies +4.8 | +5.8   17 it without lasting returns +0.3 | +8.2
  18 it without free cash against price -0.8 | +4.8   19 it with small swings +3.7 | +6.2
WEAK SPOTS. It is the best of 19 looks, so part of its lead is luck: its neighbours average about +4 a year, not +7. Without the price side or without
the lasting returns the first half is gone. One list means hardly any utilities, so part of the lead against XLI/XLU can come from that."""
import numpy as np

N, KEEP = 10, 25


def score(P):
    assets = P.raw("total_assets"); cash = np.where(assets > 0, P.raw("operating_cash_flow") / np.where(assets > 0, assets, 1), np.nan)
    y = np.stack([P.at(P.back(cash, k) if k else cash) for k in (0, 252, 504)]); n = np.isfinite(y).sum(0); lasting = np.where(n > 0, np.nansum(y, 0) / np.maximum(n, 1), np.nan)
    x = np.stack([P.rank(q) for q in (lasting, P.num("results__free cash against price"), P.num("results__buybacks against price"), -P.num("results__more shares than a year ago"))])
    known = np.isfinite(x)
    return np.where(known.mean(0) >= .5, np.where(known, x, .5).mean(0), np.nan)
