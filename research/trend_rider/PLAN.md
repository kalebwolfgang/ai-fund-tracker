# Trend rider: plan, written before any run (Dec 29, 2026, evening)
Kaleb's question: can a system spot the big trends (list of 84 since 1998) while they happen, and ride a part of each?
The list is hindsight. So the rule must not know any name on it: it finds groups by itself, day by day.

GROUPS  each stock + the 5 others that moved most alike over the last 252 days (10-day moves, minus the average stock). No labels. Rebuilt every 21 trading days.
UNIVERSE  US companies living and gone, price over $2. big = 1,000 biggest of the day, wide = 3,000 biggest.
SCORE OF A GROUP  middle member's lead over SPY over L days. Counts only if at least 5 of 6 are ahead of SPY over L days and at least 5 of 6 are above their 200-day average.
BUY  the best groups, no stock twice, a new group may share at most 2 stocks with one held. Equal money per group. Bought one trading day later. Cost 0.15% big, 0.40% wide.
SELL a group: when it is X below its own high since bought. (After a sale its stocks can come back only through a new signal, not sooner than 21 days.) Empty places sit in SPY.
VERSIONS (all of them, 2 x 3 x 3 x 2 x 3 = 108)
  universe big/wide | L 63, 126, 252 | X 20%, 30%, 40% | 5 or 10 groups | confirm: none, sales speeding up at 3+ of 6, named in the news more than a year ago at 3+ of 6
JUDGE  pick on 2012-18, judge once on 2019 to Nov 2026, and the other way round. Report all 108.
CONTROLS  (a) the same stocks count by own climb alone, no groups. (b) groups of random stocks of the same climb. (c) SPY, QQQ.
FALSE ALARMS  every group bought: result against SPY, share that ended ahead, share that doubled.
CATCH  for each trend of the list since 2012: was one of its stocks held during its climb, what share of the climb did our stay in it make.
OLDER YEARS  one run of the version picked on 2012-18 (big, whichever L, X, n) on 1999-2011 with the open QSTK price copy. Survivors are over-represented there, so compare with the average stock of the same list, not only SPY.

# Round 2, written after round 1 failed (108 versions, 2 ahead of SPY in both halves) and before running
Flaw: the stop only looks at the price, so dull groups are never sold and block the places. A trend is over when it stops LEADING.
SELL (checked every 21 days)  A lead over SPY of the last 63 days below 0 | B the same over 126 days | C fewer than 3 of 6 above their 200-day average. Always also: 30% below its high (daily).
BUY FLOOR  middle lead over L at least 0% or 30% (a boom, not a drift)
TOGETHER  the 5 neighbors' average link at least 0 or 0.5 (a real theme, not six strangers)
L 126, 252 | 5 or 10 groups | big, wide | sales confirm none / speeding up at 3+ = 2x2x3x2x2x2x2 = 192 versions. Controls: random twins and single climbers with the same exits.
ALARMS (no account)  every first alarm of a group (none sharing 2+ stocks in the last 252 days): what came in the next 252 days, highest point and end, against SPY and against random stocks of the same climb.

# Round 3, written before running: can ALL our data tell a real boom from a dud, on the day of the alarm?
CASES  every 21 days, both universes, every group that raises the alarm (L 126, floor 30%), no two of a day sharing 2+ stocks.
OUTCOME  the six held equally for 126 and 252 days from the next close, lead over SPY; "boom" = at some point in the next 252 days 100% or more ahead of the start, "win" = ahead of SPY at the end.
CLUES  climb (21, 63, 126, 252), link, breadth, swings, size, nearness to the 3-year high, sales growth and its change, profit margin and its change, profit on assets, new shares, research for the price, news level and change, number of picking managers and its change, insiders' buying, how many more stocks climb with the group, same industry, tech, SPY above its 200-day average.
JUDGE  each clue alone: same sign in 2012-18 and 2019-25. A learner (boosted trees and a plain straight-line one): taught on finished cases only, year by year, scored 2016 on: how often it ranks a boom above a dud (50 = coin flip), and what the best tenth earned against SPY and against all alarms.
CATCH  for every trend of the list from 2012 on (its known stocks): first alarm holding 2+ of its stocks after the low, how much of the climb was still ahead.

# Round 4, written after rounds 1 to 3 (groups as such: no; all clues together: no) and before running
Older notes: single climbers kept while they stay near the top of the list did beat SPY, stops did not. So: the group only as a FILTER.
30, 20 or 10 stocks, best climb (average rank of the 126 and 252 day lead, above the 200-day average), kept while in the best 3 x as many, every 21 days, 7 start days, 0.15%.
Filter: none | at least 3 of its 5 closest neighbors are ahead of SPY by 10%+ over 126 days and above their average ("a trend") | the opposite ("a loner"). In all 1,000 and in tech only. 18 versions.
Must: trend beats none AND loner in 2012-18 and in 2019-26. Luck: same filter with the neighbors of another stock, 40 times.
CATCH again for the winner: which trends of the list it held, and what it made while holding them.

# Round 5: why do big losers come up? Written before running (Dec 29, 2026, 9:20pm). Kaleb: "what went wrong, why did big losers come up, and can we apply any of that to K6?"
FIRST LOOK, only looking: the trend rider (10 best climbing tech stocks, kept while in the best 30, checked every 21 days, 7 start days). A STAY = one stock from buying to selling. Big loser = 25 or more behind SPY over the stay, big winner = 25 or more ahead.
 1 HOW it lost: one bad day (15%+ down, half or more of the loss) | its own neighbors fell too (at least half as much) | gave back a gain of 25+ | never worked. In which months.
 2 WHAT WAS KNOWN on the buying day, winners against losers, 2012-18 and 2019-26 apart: how far above the 200-day line, climb of 1, 3, 6, 12 months, how long the climb is already running, one single day's share of the climb, swings, size, price per sales, climb less sales growth ("price ran ahead of the business"), sales growth and its change, profit, new shares, news, days since the report, neighbors, how hot the ten are, share of tech above its 200-day line, bought before and sold again.
 3 THE WAY DOWN: once a stock is 10, 15, 20, 30 behind its high since bought, what comes next?
A clue counts only if it points the same way in both halves.
THEN K6, with a new plan here BEFORE its run: at most 8 changes, each from something found above. Kept only if score and worst 12 months are both better in 2012-18 and in 2019-26, neighbors of the setting agree, and it beats the same change done to random stocks or dates.
Already tried and not to be repeated: smaller stakes in wild stocks, 15 or 20 stocks, leaving out dangerous stocks, cash in falling markets, tech switch, selling jumps early (see autopsy.py, five_fixes.py).

## What round 5 found (trend rider, about 377 stays, 36 big losers, 55 big winners; before anything was tried on K6)
- 55% of the big losers lost it in ONE bad day (36% of those a report day, where we know the days). Nothing in our numbers warned of it. After a day of -15% the stock was still +1.6 ahead of SPY in 63 days in both halves (any held stock: +1.6 and +4.7), and about the same after 15 to 30% below its high. So stop losses don't help, and report days as a whole MADE money.
- What marks winners also marks losers: far above the line, fast climb, wild. Leaving those out loses both.
- ONE thing pointed the same way in both halves and is new: OLD climbs. Over a year above the 200-day line when bought: -3.5 and +0.6 a stay, big losers 9 and 22%; younger ones +6 to +18, 0 to 14%. 3-year climb more than 150 log points (4.5 times SPY): -13.5 and +0.1, big losers 28 and 29%.
- Hardly named in the news: -2.2 and -0.8 a stay, often named +20 and +13. (K6 has news already.)
- The big losers came in clusters: 2021 (8 of 36), 2024 to 2026.
Against it: older note "no edge in being early" (kitchen.py: age of the trend against XLK says nothing among the 100 biggest tech companies). So it may be nothing in K6.

# Round 6: K6 without old climbs. Written before K6 was rebuilt or run (Dec 29, 2026, 9:22pm)
RULE A  a stock that has been above its 200-day line for more than 252 days without a break can't be BOUGHT (one that is held may stay)
RULE B  a stock 150 log points or more ahead of SPY over 3 years can't be bought
WHERE  t = recipe and votes | all = also the climbing team of the third account
8 VERSIONS  A t, B t, A+B t, A all, B all, A+B all, and B with SELLING too (t, all). Jumps stay as they are.
KEPT  score AND worst 12 months better than K6 in 2012-18 AND in 2019-26.
NEIGHBORS of the best one, whatever it is: 189, 315, 378 days; 100, 125, 200 points. LUCK: the same number of stocks of each list and day banned at random, 40 times.
FIRST, only looking: do old climbs do worse among K6's own stocks (recipe, votes, climbing team)?

## Result of round 6
None of the 8 kept. Closest: B all, +13.4, 5.0, 8 behind (K6: +13.1, 4.9, 10), score of 2012-18 lower by 0.07. Numbers: ../README.md and ../no_old.csv.

# Round 7: does K6 sell its big winners too early? Written before running (Dec 29, 2026, 9:40pm). Kaleb's yes.
A note on the bar: Kaleb asked why the rule of round 6 was not kept when it is better on all three totals. He is right that the miss (score 2012-18, 0.07) is noise: drawn again from its own quarters it lies between -0.26 and +0.13. So from now on, set before this run:
KEPT = score and worst 12 months better over all years AND no half worse than 0.15 in score or 1 point in worst 12 months AND better than 90 of 100 random versions of the same change. Everything is shown with and without the rule of round 6 ("4.5 times", recipe, votes, climbing team).
LOOKING (recipe, votes, climbing team, research team)
 1 after K6 SOLD a stock: what did it do in the next 63, 126, 252 days against SPY, against what was bought in its place. Apart for big winners (sold 25+ ahead) and the rest, both halves.
 2 of the whole climb of a big winner (from 126 days before the buy to 252 days after the sale, low to high against SPY): how much came before we bought, while we held, after we sold.
 3 why sold: pushed out by better ranked ones, or no longer among the 100 biggest tech companies. And how often sold and bought back.
 4 trimming: every month all ten are set back to equal money. How much would the winners have made without?
8 VERSIONS, recipe and votes only
 1 keep while in the best 40 (now 25)   2 in the best 60   3 keep while above its 200-day line, whatever its rank   4 no trimming: stakes run, new ones share what sales bring   5 the same, no stock over 25% of the ten   6 = 3 + 5   7 only big winners (50+ ahead of SPY since bought) are kept while above the 200-day line   8 = 7 + 5
LUCK for the best: the same number of kept stocks, but dealt to other held stocks at random (3, 6, 7, 8); for 1, 2 a random held stock stays instead; for 4, 5 the stakes dealt to other stocks of the ten. 40 times.
NEIGHBORS of the best: its number a step up and down.

## Result of round 7
Winners are not sold too early (1 to 3, 6, 7: no better). They were trimmed: version 5 passes (+14.2, 5.0, 9 behind; with the rule of round 6 +14.4, 5.2, 8). Numbers: ../README.md, ../winners.csv.
