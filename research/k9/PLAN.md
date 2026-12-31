# Is K7 really that strong, and can it be better? (Kaleb, Dec 30, 2026, 8:18pm)

Kaleb sent a long list of ideas for K7 ("i want to know your thoughts on this") and then: "i think we should look into it and see if theres anything, if not we just verify how strong it is, if not we make it even better or see it wasnt that good to begin with". **Written and saved to GitHub before any run.** K7 and K8 on pretend money are not touched, whatever comes out, until March 30, 2027.

## Step 0: the news counts, put right first

News feeds Climb, the recipe and the votes. GDELT hardly ever sees that Amazon, Apple or Berkshire is a company (Amazon: 8 stories a year). Now a story also counts for a company named in its headline (`gather/news_names.py`), counted again for every day since April 2013. The first draft of the fix could read the headlines of 71 of 100 living companies and 21 of 100 gone ones, which would have been hindsight; now it is 100 and about 93 among the 1,000 biggest of each year, the same as for the old counts. A giant with fewer than 12 stories a year counts as unknown (before: none). **The formula stays the same. K7 with the right news is the base for everything below, better or worse.**

## Step 1: how strong is it? (only looking, no changes)

1. The lead over SPY drawn again 5,000 times from its own quarters, in blocks of four: how often is it above 0, 5, 10 points a year?
2. Without its best 5, 10 and 20 stocks. 3. One in five companies left out, 50 times. 4. Every year left out. 5. Costs of 0.30% and 0.50%; decided a week late.
6. The same machine with random stocks of the same lists (what does picking add over "tech that is big"?): 100 times.
7. After taxes: every gain taxed when it is sold, 24% if held for a year or less, 15% if longer, losses set against gains; SPY taxed once at the end. A rough picture, no tax advice.

## Step 2: 29 changes, one at a time

**A. Votes by kind.** Four kinds: MARKET (climb, trend), BUSINESS (sales speeding up, profit up, the report mix), INNOVATION (research, developers' talk), OWNERS AND FAME (funds, news).
A1 a vote for every kind in which a stock is on at least one list. A2 the average place over the four kinds, each kind being the average of its lists. A3 today's votes, and one more for every kind.

**B. Leave one piece out** (what does each piece really do?): B1 Climb, B2 Research, B3 the recipe, B4 the votes, B5 the forecast jumps, B6 the brakes, B7 the too far rule, B8 winners may grow, B9 news everywhere, B10 managers' and funds' numbers everywhere, B11 the reports in the recipe. When a part goes, the others share its money.

**C. Too far, unless the business grew too.** C1 a stock that did 4.5 times SPY in 3 years may be bought if its sales of a year explain at least half of the rise (in logs). C2 not the price but the price for sales counts: none that got 3 times as expensive for its sales in 3 years. C3 = both: far AND 3 times as expensive.

**D. A steadier climb.** D1 the lead over SPY divided by the stock's own swings. D2 the climb and the share of the last 12 months it was ahead, half each. D3 today's climb with steadiness as a small helper (a quarter as much say). D4 the same helper, but how far ahead of its own industry's ETF.

**E. Research that pays.** Small helpers (a quarter as much say) in the research team: E1 sales growing faster than research. E2 operating profit up, against assets. E3 research growing.

**F. Health.** Left out like the fifth with the least managers' money: F1 the fifth with the most new shares in a year. F2 the fifth with the least cash from the business on assets. In Climb, recipe and votes.

**G. Another brake.** G1 only when hot AND less than half of the 100 tech companies are above their 200-day average. G2 only when hot AND SPY swings more than usual (63 days against the middle of 3 years). G3 hot = above 80% of its own last 3 years instead of a fixed 25 points.

**What passes:** a better score than the base in 2012 to 2018 AND in 2019 to 2026, more points in at least one and not more than 0.5 less in the other, and a worst 12 months not more than 1 point deeper. Then luck: it has to beat 95 of 100 made-up versions of itself (the same change with the clue dealt to other stocks, or the brake moved to other dates), and its neighbors have to work too.
With 29 tries one or two pass the first part by luck alone.
**B is read the other way round:** a piece isn't needed if the score without it is not more than 0.2 lower in either half.

## Step 3: combinations

1. Everything that passed, together, and every mix of it. 2. The SIMPLE K7: only the pieces that B says are needed. 3. Fair choice: the pieces and changes that look best on one half only, judged on the other half. 4. The best of it next to K8's doubling down.
**The older years (2001 to 2012, a smaller K7, `old_years.py`)** for whatever can be tested there. They were looked at for K7 and K8, so they are not untouched anymore, but none of these changes has seen them.

## Honest limits

2012 to 2026 has been looked at hundreds of times. No past years are left that nobody has seen. So a change that passes here is only a candidate for a K9; the real exam is new days, next to K7 and K8.
Not tested: changes in Wall Street's estimates (no free history known). Already tested before, not again: smaller stakes in wild stocks, "good" companies as such, margin jumps, more stocks, cash in falling markets, votes that may not hold the recipe's stocks (`research/README.md`).
