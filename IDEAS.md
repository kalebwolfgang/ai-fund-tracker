# Ideas to test

Trading ideas found in the data, written down exactly so the rules can't drift. Nothing here is proven or financial advice.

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
