# K8? Taking "double down" apart (Kaleb, Dec 30, 2026, 11:51am)

*"stress test potential k8 some more, figure out where the limitations are, why is it doing good and why does it do bad, see if there are waves or other data combos to help improve it even more"*

Written and saved before the first run. **DD** = K7 plus 5% extra on every stock that is on 2 or more of Climb's 30, Research's 30 and Votes' 10, eight at most, as long as they agree (`../double_down.py`). Against K7: 30.9% a year, not 28.0%.

## A. Why is it good, why is it bad (only looking, nothing is chosen)
Which pairs of lists, which stocks, which industries, which years made the extra money. How long after they first agree. What the 20 worst extras had in common. What the market was like in DD's worst stretches against K7.

## B. Abuse
Costs x2, x4. Filled 1, 3, 5, 10 days late. Checked every 10, 42, 63 days. Lists a third shorter and longer. Extra 3%, 7%. Without its best 1, 2, 5, 10 stocks (K7 without the extras on them, too). Without each year. One start day at a time. 5,000 shuffled histories (blocks of 3 months): how often is DD ahead of K7 after 1, 3, 5, 10 years?
**The unseen years:** 2001 to 2012, the smaller K7 of `../old_years.py`. There, Climb and Votes can be compared for single stocks (Research can't), so: 5% extra on what is on both. Nobody has looked at this yet, it is the only honest exam.

## C. Waves
Is there a kind of market in which the extras work and one in which they don't? 16 yes/no states, all known at that day's close: SPY above its 200-day line; SPY up over 6 months; SPY within 5% of its high; VIX high (top fifth of 3 years); VIX low; 3-month VIX under VIX; tech ahead of SPY over 6 months; tech ten hot (over 25); hot over 15; more than half of the 1,000 stocks above their 200-day line; stocks far apart (spread of 6-month returns in its top third); many agree (6 or more); few agree (3 or less); the extras themselves beat K7 over the last 3 months; over the last 6; rates rising over 6 months.
Each: extras only in it, extras only outside it, double extras in it (10%) and none outside. 96 versions with both sides.
Luck: the same state moved in time by a random number of months, 200 times (keeps its waves, breaks its timing).

## D. Other data, stock by stock
Among the stocks that agree on a day: does the better half by some number do better in the next month than the worse half? All about 140 numbers of `../all_buckets.py` (funds, managers, insiders, reports, news, talk, contracts, prices, shares, visas, bets against ...) and about 15 of K7's own (report beats, forecast, margins, calm, how far it ran, age on the lists ...).
Counts only if it helps in 2012-18 AND 2019-26. With 155 numbers about 40 do that by chance, so: the same table with the numbers shuffled among the stocks of each day, 200 times, and the best real ones have to beat the best shuffled ones.
The ones that hold: extra 5% only on the better half, and 7.5% / 2.5%.

## E. How the extra is played
Let it grow in place of going back to 5%. Cut it when it falls under its 50- or 200-day line, or 15% / 25% after it was bought. Size by number of lists (2: 3%, 3: 8%). Only the first 6 months of agreeing, only after the first month. Paid for by the stocks on one list only in place of by everybody.

## F. Together
At most three things from C, D, E, only those that passed. Chosen on one half of the years and judged on the other, both ways round.

## When is it a K8?
Ahead of DD in both halves, score not lower in either, and beats 95 of 100 of its own luck test. Then against K7: ahead in both halves, score not lower in either, worst 12 months not more than 2 points worse. All versions are counted and told, also the bad ones.

## After A to E, before F (Dec 30, 2026, written before the run)
Seen so far: extras on Research + Votes without Climb earned nothing in 15 years (Intel). On 2001 to 2012 plain extras on Climb + Votes added 0.4 points a year against 4.4 since 2012. No wave filter passed (0 of 128). 22 of 80 versions of D and E passed; the pattern is "among the stocks that agree, the faster growing or stronger running half".
**F, 18 versions:** Climb has to be one of the lists, better half by (1) sales growth in the newest quarter, (2) the last 6 months against SPY, (3) the average place of both; extra 5%, 7.5%, 10%; flat, or winners may grow to three times their start.
**The exam for them on 2001 to 2012:** the same three halves (sales growth only where a report was read, from 2004 on), 5% flat, against plain extras and against 100 draws of as many of the same agreeing stocks.
**Cross-check:** of all 98 versions of D, E, F the best by score of one half of the years, judged on the other half.
**Finalist** = passes the K8 rule and has the best weaker half by score. It then goes through all of B again.
