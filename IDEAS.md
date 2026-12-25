# Ideas to test

Trading ideas found in the data, written down exactly so the rules can't drift. Nothing here is proven or financial advice.

**The plan:** one round of new ideas a week until about March 24, 2027 (3 months), then judge what really worked. Don't change a rule after seeing its results: give the new version its own name and start date.

| Idea | Status | Since |
|---|---|---|
| 1. Snap-back | Pinned, not in paper trading | Dec 24, 2026 |
| 2. Dip Buyer | Paper trading (Combos page) | Holdings of Dec 24, 2026 |
| 3. Breather | Paper trading (Combos page) | Holdings of Dec 24, 2026 |
| 4. Quiet Laggard | Found, not in paper trading | Dec 24, 2026 |
| 5. Small-Fund Favorites | Found, not in paper trading | Dec 24, 2026 |
| 6. Team Vote | Found, not in paper trading | Dec 24, 2026 |
| 7. Two buy, one sells, added to an index | Too few cases to judge | Dec 24, 2026 |
| 8. Avoid rules: Sprinter, Lone Chaser | Parked, look again later | Dec 24, 2026 |

## 1. Snap-back (pinned Dec 24, 2026)

**Idea:** a stock that falls behind others in its category for 5 days tends to catch up over the next 5. One that sprints ahead tends to give some back.

**Exact rule**
1. Use US-listed stocks owned by manager-picked (active) funds at 5 or more companies. Locked-up shares don't count.
2. For each stock, take its 5-trading-day return minus the middle (median) 5-day return of every US stock we track in the same category.
3. Pick the lowest 20% (about 15 stocks), in equal amounts.
4. Buy at the close of the NEXT trading day. Sell 5 trading days later.
5. Compare with SPY, QQQ, and the whole group of stocks from step 1.

**First result (Dec 2 to Dec 23, 2026, 11 overlapping start dates)**

| | Average 5-day gain |
|---|---|
| Laggards | 4.7% |
| All stocks owned by 5+ companies | 2.3% |
| QQQ | 1.3% |
| SPY | 0.0% |

Beat both SPY and QQQ from 8 of 11 starts, and its own group from 10 of 11. It also showed up in non-tech stocks, so it isn't only AI.

**Weak spots**
- One month of data, and the dates overlap: really two or three separate tests.
- Most of the big wins came in the Dec 10 to 18 rally.
- Worked mainly in jumpy stocks, barely in calm ones.
- Used Dec 15 ownership for the whole month, which is a little hindsight.
- No trading costs or taxes counted.

**Next step (on hold):** pull two years of past stock prices and test the price part in good and bad markets. Past manager ownership can't be recovered, so that part needs live testing.

## 2. Dip Buyer (paper trading)

A manager-run fund added 10%+ to the stock (or opened it) in its last 3 files, the stock fell against its category that day (lowest quarter), and it is one of the 500 most traded. Buy the next close, hold 5 trading days, compare with SPY and QQQ. Exact rule: `collector/dips.py`.

First look, replaying the live rule on Dec 16 to 21 signals, held to Dec 23: 22 picks, +1.1% against SPY +0.7% and QQQ +0.4%. (The first research version, which left out every fund that uses swaps, showed +1.8% on 19 picks.)

## 3. Breather (paper trading)

A manager-run fund has 4%+ of itself in the stock, the stock was in the top quarter against its category over 5 days, then it fell (lowest quarter) that day. Same buy, hold and comparison as Dip Buyer.

First look, same replay: 28 picks, +1.3% against SPY +0.9% and QQQ +0.6%.

## 4. Quiet Laggard

Snap-back, but only when nothing seems to have happened: 2+ manager companies own it, it is in the lowest 20% against its category over 5 days, and no day in those 5 had 1.5 times its usual trading volume. Buy the next close, hold 5 trading days.

First look, Dec 2 to 23 (11 overlapping starts, about 40 stocks each): +3.5% against SPY 0.0% and QQQ +1.3%. Beat both from 9 of 11 starts and its category from 11 of 11. Stronger outside AI and tech. Laggards WITH a volume jump made +1.8%. Based on research showing price moves without news tend to reverse. Needs fresh volume for every stock every day, which the tracker doesn't collect yet (each stock is refreshed about once a week).

## 5. Small-Fund Favorites

Each manager-run fund's 3 biggest bets compared with similar funds, only for funds under $250 million. From the "Best Ideas" research (Anton, Cohen, Polk). First look, same dates, 5-day hold, about 75 stocks: +2.5% against SPY 0.0% and QQQ +1.3%; beat both from 9 of 11 starts.

## 6. Team Vote

Instead of one strict rule, score every stock on five weak signs (lagging its category, how many managers own it, how big a bet it is for someone, how heavily it trades, no volume jump) and buy the top 25. First look, same dates, 5-day hold: +4.7% against SPY 0.0% and QQQ +1.3%; beat both from 10 of 11. Biggest risk of fooling ourselves: the five signs were picked after seeing they worked.

## 7. Two buy, one sells, added to an index

2 manager-run funds add 10%+, 1 cuts 5%+, and an index fund adds it new, all in one month. Three cases so far: SPCX +2.1%, ANT +3.0%, RKLB -6.1% (Dec 21 to 23).

## 8. Parked: stocks to avoid

- **Sprinter:** a jumpy stock (top 40% by daily swings) in the top quarter against its category that day. 503 stocks averaged -1.3% while SPY made +1.1%.
- **Lone Chaser:** only 1 manager company owns it, and it added 10%+ with the stock at its month high. 10 stocks averaged -5.5%.

## Tried and didn't work

- Buying a stock because the other stocks its owners hold have run up: behind its category, and beat both SPY and QQQ from only 1 of 11 starts.
- Buying what funds were forced to sell when investors pulled out: no clear effect in one week.
- Holding the strongest theme funds: mostly just the AI boom, dropped.

All first looks for ideas 4 to 6 use mid-December ownership for the whole month, which is a little hindsight, and most of the gains came in the Dec 10 to 18 rally.
