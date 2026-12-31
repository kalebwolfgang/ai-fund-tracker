# Ideas to test

Trading ideas found in the data, written down exactly so the rules can't drift. Nothing here is proven or financial advice.

**The plan:** one round of new ideas a week until about March 24, 2027 (3 months), then judge what really worked. Don't change a rule after seeing its results: give the new version its own name and start date.

| Idea | Status | Since |
|---|---|---|
| 1. Snap-back | Paper trading (basket) | Dec 24, 2026 |
| 2. Dip Buyer | Paper trading (single stocks) | Dec 24, 2026 |
| 3. Breather | Paper trading (single stocks) | Dec 24, 2026 |
| 4. Quiet Laggard | Paper trading (basket) | Dec 24, 2026 |
| 5. Small-Fund Favorites | Paper trading (basket) | Dec 24, 2026 |
| 6. Team Vote | Paper trading (basket) | Dec 24, 2026 |
| 7. Tug of War | Paper trading (single stocks) | Dec 24, 2026 |
| 8. Avoid rules: Sprinter, Lone Chaser | Parked, look again later | Dec 24, 2026 |
| 9. Look-alikes | Paper trading (basket) | Dec 24, 2026 |
| 10. Twin Funds | Paper trading (basket) | Dec 24, 2026 |
| 11. Quiet Buying | Paper trading (basket) | Dec 24, 2026 |

All results are on the Combos page. Single-stock rules are in `collector/dips.py`, baskets in `collector/baskets.py`.

**Read this first (Dec 24, 2026).** Every "first look" below comes from December, and almost all of the gains came from baskets bought Dec 9 to 15, just before a rally. Baskets bought Dec 17 or later mostly trailed SPY through Dec 23. On two years of fund prices the snap-back effect is there but far smaller: about 0.4 points a week, not 3 or 4.

**The best rules so far, written out in full: [`WHERE_WE_ARE.md`](WHERE_WE_ARE.md).**

## Potential ideas (saved Dec 28, 2026, nothing started)

Kaleb: put them here first, start none of them yet. Numbers are from `research/README.md`, points a year over SPY 2012 to 2026 unless it says otherwise. All were picked on years already seen, so expect less.

### Ready to run on pretend money

| Idea | What the test said | Weak spot |
|---|---|---|
| **A. Third account's rules + visa team** (a third of the money each: climb, research, the 30 big companies asking for the most H-1B workers; news and managers as helpers for the first two) | +7.5, score 3.7, worst 12 months 9 points behind SPY. Third account's rules alone: +8.2, 3.3, 13 behind | Test has to be run again with the missing 2019 filings. Leans on tech |
| **K7. K6 that never buys what already did 4.5 times SPY over 3 years, and lets its winners grow (25% of the ten at most)** (Dec 29, 2026; best so far, official): [`K7_FORMULA.md`](K7_FORMULA.md) | +14.4, score 5.2, worst 12 months 8 behind | Lives from big winners: without the 10 best stocks letting them grow adds nothing. Picked with all years known, expect about +8 |
| **K6. K5 plus forecast jumps at good companies, none while hot** (Dec 29, 2026): 5% for half a year in every big tech company that makes good money and forecasts growth at least 10 points above what it just had, at most 6 at a time, no new one while the recipe's ten stocks are 25+ ahead of SPY over 6 months | +13.1, score 4.9, worst 12 months 10 behind (another version of the same: +11.7, 5.1, 10). Without the hot rule +12.4, 4.8, 13 | About 70 cases, most since 2019, half of them ahead of SPY, a few big winners; picked with all years known |
| **K5. K4 plus votes** (Dec 29, 2026; best so far with reports read by script): half third account's rules, a quarter Kaleb's recipe with the hot stocks brake, a quarter in the ten tech stocks most of our ten lists agree on, with the same brake | +10.4, score 4.8, worst 12 months 12 behind | Voting with random lists doesn't work, so it hangs on these ten lists, picked with all years known |
| **K4. Tech mix with the hot stocks brake** (Dec 29, 2026; better proven than K3): half third account's rules, half Kaleb's recipe with reports read by the script; half of the recipe's money waits in the bank and industry rules while its ten stocks are on average 25+ points ahead of SPY over 6 months | +9.5, score 4.4, worst 12 months 12 behind (read by hand +10.2, 4.7, 11 behind) | Just missed the two-thirds bar on 300 other mixes (66% and 61%) |
| **K3. Tech mix with a seat belt** (Dec 29, 2026): half third account's rules, half Kaleb's recipe; 15% always in the bank and industry rules, and half of the rest too while the mix is more than 10 points ahead of SPY over 6 months | +10.0, score 4.4, worst 12 months 9 behind. The nearest to the dream so far | Found among many versions with all years known; the brake passed 2 of its 4 tests |
| **K2. A third each: third account's rules, Kaleb's recipe, and seven small tech teams** (one per ingredient: trend, climb, sales speeding up, profit up, research, news, developers talking) | +10.2, score 4.1, worst 12 months 16 behind. With a swing limit: +7.9, 4.0, 10 behind | Seven ingredients chosen with all years known. All tech |
| **K. Kaleb's recipe** (Dec 29, 2026): half third account's rules, half the 10 of the 100 biggest tech companies with the best average of trend (200-day average), news mentions, what funds own and buy, and the last report's numbers | +9.6, score 4.1, worst 12 months 14 behind, ahead in 14 of 15 years. The ten alone: +10.7, 3.7 | A few huge winners carry it: without its best 5 stocks +4.7. A tech bet. Built after seeing other results |
| **A2. Half third account's rules, half the visa and contract list** (Dec 29, 2026; one list of 30: H-1B workers + government contracts, helped by news, managers and the last report's beat, growth and forecast) | +7.9, score 4.5, worst 12 months 6 behind, ahead in 13 of 15 years. Without the report numbers +6.4, 3.9 | Picked after seeing 450 mixes. Leans on tech: without it +1.7. The report numbers exist for 96 tech companies only |
| **B. The calm mix** (half the third account's rules, half SPY's own split with the best stocks of each industry, double bet on the industry that led for 12 months, back to normal after 4 quarters in a row) | +5.8, score 3.2, worst 12 months 9 behind | Earns less. The double bet only helped since 2019 |
| **C. Climb + research + companies shrinking their number of shares** | Best of 50 years (1976 to 2025, before costs): +5.3, score 3.2, ahead in all four stretches. In our own account +5.5, score 2.2 | Did not beat the plain combo in 2012 to 2026 |

### Good company meets a changing world (Kaleb's idea, Dec 29, 2026; first version tested, not passed)

Result: the scores light up on memory in summer 2025, but on far more duds. "Getting better" and "tailwind from neighbors" each work in tech alone, K5 knows most of it already. The jump in a company's own forecast, crossed with "makes good money", works: see K6. The same outside tech, with sales and margins of the SEC: nothing. Waiting for a third of the industry helps the sales jump in tech (+9.5 / +9.4 against +4.5 / +4.4), to be watched on new days.

"The best returns are a company that is really good at something, and then the world changes so that it is worth far more."
Two scores: **how good, and getting better** (profit on assets, margins against its own kind, growth without new shares, keeps its own forecasts, cash; the change counts at least as much as the level) and **tailwind** of a small business area (several companies of one kind speeding up and climbing at once, forecasts jumping, news above usual). Buy where both are high, leave with the hot stocks brake. Needs finer areas than SIC codes (memory, storage, optics, power) and new companies let in sooner than after a year. See "Looking back: could we see memory chips coming?" in `research/README.md`.

### Our own manager report from the daily files (Kaleb, Dec 29, 2026, not started)

K7 learns what managers own from quarterly filings, which come out up to 45 days after the quarter ends. Our daily fund files show it the next day. First look (`DATA_AUDIT.md`): for the 100 big tech stocks our 90 manager-picked funds own 93%, and their ranking goes with the filings at 0.7 (1 = the same). For the 1,000 most owned stocks 77% and 0.56. So: a promising early signal for tech, not a replacement. Needs at least one full quarter of daily files, then compare with the filing for the same day. Until then keep collecting every day.

### Messy data to try next

| Source | Why it could work | To check first |
|---|---|---|
| **D. Report card for every quarterly report** (below) | Says how the business is doing, not only what it earned | Whether months later is early enough: studies find the price takes in the press release within the first day |
| **E. Patents** | Does the money for research turn into anything? Could sort the good spenders from the bad ones | Free, but the government's site needs a login now |
| **F. Customer complaints** (banks: consumer bureau; cars: road safety agency) | Outside tech, where we are weakest | Big companies always get more: count against size |
| **G. Wording changes in yearly and quarterly reports** | Companies that suddenly rewrite their report did worse later in a well-known study | Part of D |
| **H. Government contracts since 2008** | Tested once on 2018 to 2026 without success | Download keeps breaking off |

### D. Report card for every quarterly report (Kaleb's idea)

**What is read:** the press release every US company files with the SEC on the day it reports (form 8-K, item 2.02, exhibit 99), and the quarterly report itself (10-Q, 10-K). Public, back to 2004. Not call transcripts: they belong to the companies that write them down.

**The card, 0 to 100, five parts:**

| Part | Example | How |
|---|---|---|
| 1. The beat | sales +12%, profit +20% on a year ago, faster than the last four quarters | From the numbers. No free history of analysts' forecasts, so the beat is against the company's own trend |
| 2. The tone | 90% good words | Good words against worried and careful ones ("headwinds", "may", "softness"), **against its own last four reports**, because nearly every company always sounds upbeat |
| 3. The areas | 4 of 5 parts of the business growing, one slowing | Companies must report each part's sales in a form a computer can read |
| 4. The outlook | raised, kept, cut, or no word | Fixed phrases next to numbers |
| 5. What is new | first time "backlog", "shortage" or "price cuts" shows up | Words that weren't in the last four reports |

**Every company its own profile (Kaleb, Dec 28, 2026: this is where the edge would be).** Companies don't talk alike, so nothing is compared across an industry. For each company:
- **Its normal:** how it sounds in an ordinary quarter: good, worried and careful words, length, what it opens with, which numbers it always gives. From its own reports so far, never later ones.
- **How it talks in good, expected and bad quarters:** its past reports sorted by what the numbers did, so "solid" can be a warning at one company and praise at another.
- **What came before its turns:** the 1 to 4 reports before its sales or profit turned down or up.
- **Today:** how far, and in which way, the newest report is from its normal.

**The hard part:** one company has about 60 reports since 2012 and only a few real turns, too few to learn from alone. So the *normal* is each company's own, but what a *move away from normal* means is learned from all companies together (say: a number it always gave is gone, the outlook paragraph gets shorter, careful words double). A company's own past turns only count extra once it has several. A new company needs about 8 reports before it gets a profile.

**Questions, in this order:** does the card say something about sales a year later? About the stock over the next 3 and 12 months, against similar stocks? Which of the five parts carries it? Do words and numbers that disagree (great numbers, worried words) mean something? Then as a team or helper.
**Rules:** card fixed before any test; picked on 2012 to 2018, judged on 2019 to 2026; buys at the earliest the close after the report; living and gone companies; plain Python and our own word list (the best-known one, Loughran-McDonald, is free for academic research only).
**To check first:** the SEC's site seems to refuse our GitHub computers (the share counts in `collector/sec_shares.py` never arrived). If so, only through open copies of the filings, not around the block.
**First step, small:** 50 companies, all their reports since 2012, read 40 cards by eye against the text. Only if the cards are right: all of the 1,000 biggest.

## 1. Snap-back (paper trading)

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

## 4. Quiet Laggard (paper trading)

Snap-back, but only when nothing seems to have happened: 2+ manager companies own it, it is in the lowest 20% against its category over 5 days, and no day in those 5 had 1.5 times its usual trading volume. Buy the next close, hold 5 trading days.

First look, Dec 2 to 23 (11 overlapping starts, about 40 stocks each): +3.5% against SPY 0.0% and QQQ +1.3%. Beat both from 9 of 11 starts and its category from 11 of 11. Stronger outside AI and tech. Laggards WITH a volume jump made +1.8%. Based on research showing price moves without news tend to reverse. Uses fresh volume for every US stock, collected daily since Dec 24, 2026.

## 5. Small-Fund Favorites (paper trading)

Each manager-run fund's 3 biggest bets compared with similar funds, only for funds under $250 million. From the "Best Ideas" research (Anton, Cohen, Polk). First look, same dates, 5-day hold, about 75 stocks: +2.5% against SPY 0.0% and QQQ +1.3%; beat both from 9 of 11 starts.

## 6. Team Vote (paper trading)

Instead of one strict rule, score every stock on five weak signs (lagging its category, how many managers own it, how big a bet it is for someone, how heavily it trades, no volume jump) and buy the top 25. First look, same dates, 5-day hold: +4.7% against SPY 0.0% and QQQ +1.3%; beat both from 10 of 11. Biggest risk of fooling ourselves: the five signs were picked after seeing they worked.

## 7. Tug of War (paper trading)

Kaleb's combo: 2 manager-run funds add 10%+, another one cuts 5%+, and an index fund adds it new, all in the last 20 files, with at least one of those in the last 3. Buy the next close, hold 5 trading days. Three cases so far: SPCX +2.1%, ANT +3.0%, RKLB -6.1% (Dec 21 to 23).

## 8. Parked: stocks to avoid

- **Sprinter:** a jumpy stock (top 40% by daily swings) in the top quarter against its category that day. 503 stocks averaged -1.3% while SPY made +1.1%.
- **Lone Chaser:** only 1 manager company owns it, and it added 10%+ with the stock at its month high. 10 stocks averaged -5.5%.

## 9. Look-alikes (paper trading)

The professional version is called pairs trading. For each stock owned by a manager, find the one stock that moved most like it over 15 days (0.85+ correlation), then buy the 10% that fell furthest behind their look-alike over 5 days. First look, only 7 overlapping starts, about 76 stocks: +4.3% against SPY +1.8% and QQQ +3.7%; beat both from 4 of 7. Weak evidence.

## 10. Twin Funds (paper trading)

Snap-back for whole funds: buy the 5 tracked funds furthest behind other funds with the same theme over 5 days, hold 5. The only idea here tested on two years (492 start days): +0.65% a week against SPY +0.24% and QQQ +0.32%, and +0.39 points against its twins. Beat both SPY and QQQ half the time. The edge was zero in calm markets and about 0.5 to 0.6 points otherwise, which is why every basket now saves the VIX (the market's fear gauge).

## 11. Quiet Buying (paper trading)

**Idea:** a stock that is weak for the week but keeps closing near the top of its daily range may have buyers stepping in every afternoon.

**Exact rule**
1. Use US-listed stocks owned by manager-picked funds at 2 or more companies.
2. Find the weakest 30% by 5-trading-day return.
3. Keep those also in the top 40% for where they closed between the day's low and high, averaged over the same 5 days.
4. Buy equal amounts at the next close, sell 5 trading days later, compare with SPY and QQQ. Fewer than 4 stocks: no trade that day.

First look, 9 overlapping starts bought Dec 4 to 16: +5.6% against SPY +0.7% and QQQ +2.4%; beat both from 7 of 9. The same weak stocks closing LOW in their range made +2.0%. On two years of funds a similar rule made 0.45% over 3 days against SPY 0.16%.

**Weak spots:** it was the best of 17 signals tried, nearly all of the gain came from baskets bought Dec 10 to 15, and the picks can bunch up in one category (on Dec 23 mostly chip stocks).

## Worth watching

- After the VIX jumps 20% above its 20-day average, QQQ made 1.0% over the next week against 0.3% usually. Only 45 days in two years, so just a few separate scares.

## Tried and didn't work

- Learning models on two years of fund data (weighted formula, random forest, boosted trees, neural net, look-alike days, evolved rules, following the hot signal): none kept an edge in the second half of the test. Try again on stocks once there are 3+ months of prices.
- Buying a stock because the other stocks its owners hold have run up: behind its category, and beat both SPY and QQQ from only 1 of 11 starts.
- Buying what funds were forced to sell when investors pulled out: no clear effect in one week.
- Buying at the close and selling at the next open: over two years SPY made 23% overnight and 4% in the daytime, but trading costs of only 0.04% a day wiped out nearly all of it.
- Buying after a day of unusually heavy trading: no edge in December.
- Holding less QQQ when it gets jumpy: 19% instead of 32% over two years, with the same worst drop.
- Following a manager's second buy in a row: managers are about 10 times more likely to buy again the day after a buy (13% against 1%), but the stocks didn't do better.
- Holding the strongest theme funds: mostly just the AI boom, dropped.

All first looks for ideas 4 to 6 use mid-December ownership for the whole month, which is a little hindsight, and most of the gains came in the Dec 10 to 18 rally.

### Tried and dropped (Dec 29, 2026)

- **Read the reports of all 3,000+ companies** (checked on 144 more tech companies): Didn't pass: score 3.7 with all of them, same as with the first 96; the new ones alone 3.0 against 2.9 without reports. The recipe rarely buys them. Not worth it.
- **One stock-picking rule for each area outside tech** (five helpers): health, energy and consumer failed on 2020-26. Industry held (+3.5 against its ETFs), finance nearly (+2.2). Kept as a possible shock absorber: a quarter in those two next to the tech accounts gives +8.1, score 4.0, worst 12 months 8 behind (tech alone +9.6, 4.1, 14 behind).
- **Five fixes for K6** (tech switch, cash in weak markets, votes without the recipe's stocks, letting jumps run, double size when the industry confirms): none makes it clearly better, together they hurt (+8.1, 3.3). K6 stays as it is.
- **More mixing of the pieces we have**: 803,812 mixes tried, choosing by the past is worth nothing (+8.1 a year walking forward, the average mix +8.0). Only new information can help: the companies' own forecasts outside tech (the reader works now), years before 2012, or new days.

### Tested: the companies' own forecasts outside tech (Dec 29, 2026)

Not a find (see `research/README.md`): 9,026 releases read, jumps ahead of SPY in neither half for sure (+4.9 and -3.1 at best). Left out so far: companies that report outside the four busy stretches, and companies below the 100 biggest.
- **VIX and fear/greed in K7** (Dec 30, 2026): dropped, 0 of 141 versions pass. `research/mood/PLAN.md`
- **An outside critique of K7** (Dec 30, 2026): votes by kind, a smarter too far rule, steadier climb, research that pays, company health, other brakes, fewer pieces: 18 changes and 960 mixes, none passes. To watch: climb divided by the stock's own swings (calmer, 0.3 points less). `research/k9/PLAN.md`
- **P/E and volume** (Kaleb, Dec 30, 2026, 10:37pm; `research/k9/pe_volume.py`, 60 versions): cheap for its profit hurts nearly everywhere, also as a deal among its own industry (alone 4.5 points a year BEHIND SPY; everywhere in K7 +9.0 instead of +13.4). Volume (from 2018, living companies): nothing clear as a helper. Best: sell a stock after a day with 3 times its usual volume and a fall of 5% against SPY: +14.0, score 5.1. Small, for the March review.
