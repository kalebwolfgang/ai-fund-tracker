"""CONSUMER (stores, restaurants, food, clothes, cars, homebuilders, hotels, media, phone): one rule that ranks companies inside the area.

IDEA. A cash-rich business that is getting better, and whose own bosses aren't leaving. Five numbers, equal say:
  1 cash the business brings in, on its assets       (against its own kind: food / shops / media)
  2 operating profit up in a year, against assets    (against its own kind)
  3 operating margin now less a year ago             (against its own kind)
  4 how the stock took its newest report             (against the whole area)
  5 insiders: buyers less sellers, half a year       (against the whole area)
Unknown counts as the middle (0.5); at least half of the five must be known.
WHY IT SHOULD WORK. Shops, brands and restaurants live from cash out of what they already have. Profit and margin rising together show a concept that works; a good welcome
for the newest report says it was news to the market; bosses see the tills daily. Comparing with its own kind keeps food, shops and media all in the team.

TRIED, IN ORDER (20 looks, all of them in consumer_looks.csv; points a year against the area's ETFs, 2012-15 / 2016-19):
   1 rollout that pays for itself -4.2/+4.7 | 2 business turning up +1.2/+1.7 | 3 good business, fair price, buybacks -14.5/-1.8 (cheap shops were dying shops)
   4 more out of its assets, free cash -5.5/-1.7 | 5 quiet steady growers -1.1/+3.4 | 6 taking customers from neighbours -2.4/-2.9 | 7 profit growing, cash, calm, report -1.5/+6.5
   8 whole subgroup turning up -2.6/-3.3 | 9 insiders, big funds, buybacks in a good business -1.7/+10.1 | 10 growing without spending -0.7/+1.4
  11 this rule plus "big bets of managers" +4.5/+4.8 | 12 only insiders, big bets, fewer shares +4.2/+0.5
  13-17 neighbours of 11: 15 picks +2.2/+4.8; without insiders -2.2/+2.8; without big bets +6.4/+6.0 (THIS RULE); without report -1.4/+2.8; without cash +3.8/-0.2
  18 this rule, 15 picks kept to 40: +1.3/+3.9 | 19 same idea with sister numbers +8.1/-5.1 | 20 without profit and margin -3.7/+10.0
WEAK SPOTS. It was picked as the best of 20, after seeing the neighbours. It needs both the insiders and the report number, and look 19 (the same idea measured otherwise) lost in 2016-19.
So the true edge is likely much smaller than the +6 a year shown."""
import numpy as np

N, KEEP = 10, 25


def score(P):
    """Any Pack -> deciding days x companies, higher = better, nan = unknown. Uses only that day's row of each number."""
    with np.errstate(all="ignore"):
        now, ago = P.raw("revenue"), P.raw("revenue_ago")
        margin_up = np.where(now > 0, P.raw("operating_income") / now, np.nan) - np.where(ago > 0, P.raw("operating_income_ago") / ago, np.nan)
    x = np.stack([
        P.rank(P.num("insiders__buyers less sellers, half year")),
        P.rank(P.num("results__cash on assets"), own=True),
        P.rank(P.num("results__operating profit up, against assets"), own=True),
        P.rank(P.at(margin_up), own=True),
        P.rank(P.num("results__how the stock took its newest report"))])
    k = np.isfinite(x)
    return np.where((k.mean(0) >= .5) & P.OKD, np.where(k, x, .5).mean(0), np.nan)
