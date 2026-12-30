# The VIX and the fear/greed index in K7: plan, written before any run (Dec 30, 2026, 12:55am)
Kaleb: "I want you to do the VIX and fear tests first, if they show real improvement we might make K8." His rule for ideas: not only alone, also combined with what we have.

**Data.** VIX close since 1990 (open file on GitHub, checked against our own: 4 of 507 days off by more than 0.1). 3-month VIX since 2009-09 (Cboe). CNN's fear/greed since 2011 (open file on GitHub, 22 days missing in June and July 2020, 1 in 2026: the last value stays). It is 0 (fear) to 100 (greed), and is itself made of the VIX, momentum, new highs, puts, junk bonds and safe havens.
**Timing.** A number of one day's close is traded at the NEXT day's close. 0.15% on whatever is moved. Cash earns the Fed rate.

## Look 1: is there anything in it?
K7's lead over SPY, and its own return, over the next 21 and 63 days, by five equal groups of each number. Nothing is decided from this.

## Round 1: ten signals, on or off
| | on when |
|---|---|
| V1 high | VIX above 80% of its own last 3 years |
| V2 jump | VIX 20% above its 20-day average |
| V3 scared now | VIX above the 3-month VIX |
| V4 sleepy | VIX below 20% of its last 3 years |
| V5 calming down | VIX was above 80% of its 3 years in the last 21 days, and is now 25% under its high of those days |
| V6 cheap fear | VIX less the swings SPY really made in the last 21 days, below 20% of its last 3 years |
| F1 extreme fear | fear/greed under 25 |
| F2 extreme greed | over 75 |
| F3 fear is fading | under 25 in the last 21 days, now over 35 |
| F4 mood falls | 20 points lower than 10 days ago |

**Five things K7 can do while one is on:** (a) half of everything to cash, (b) half of everything to SPY, (c) half of the tech money (recipe, votes) waits in banks and industry, like the brake, (d) tech gets three quarters in place of half, (e) the hot-stocks brake only counts while it is on (hot AND signal).
**Two speeds:** looked at every day, or every 21 days in three thirds. = 100 versions.

## Round 2: at the stocks
How much each stock moves against the VIX over 126 days (its link to daily VIX changes). (g) the fifth that falls most when the VIX rises can't be bought, (h) stocks that care least get a quarter of a rank more, (i) the opposite, (j) only while the VIX is high: g. For Climb + Research, for the tech lists, and for both = 12 versions. Same for daily fear/greed changes = 12 more.

## Round 3: combinations
The three best of Round 1 with each other (and / or), with the best of Round 2, and forecast jumps only bought while a signal is on or off. At most 20 versions.

## What counts as real, fixed now
1. In BOTH 2012-18 and 2019-26: score higher, points not lower by more than 0.3, worst 12 months not worse.
2. **Luck.** All signals moved together to another date, 300 times, and each time the BEST of all versions taken. The real best has to beat the best of 95 in 100 of those. With 100+ tries something always looks good.
3. It holds one day later, at twice the cost, and with the limits moved a bit both ways (70/90%, 15/25%, 20/30).
4. For the VIX: the same rule on 1990 to 2011, on QQQ against SPY, isn't harmful there.
5. Not one event: still better without March 2020 and without 2026.
All five = K8 can be proposed. Four = told, not proposed. Everything is told, also what fails.
Also reported, because brakes are for that: how much money was lost at worst, not only against SPY.

# Results (Dec 30, 2026, about 1:10am): no K8 from this
**141 versions, none passes the first of the five bars.** So bars 3 to 5 were never needed. K7 stays as it is.

- **Look 1.** K7's lead over SPY is about the same whether the VIX is high or low. Its own return is HIGHER after a high VIX: 25% a year against 20% (2012-18), 54% against 25% (2019-26); SPY the same, 17 against 11 and 32 against 10. Only 14 separate scares, so no rule on its own, but holding back in a scare is the wrong way round.
- **Round 1 (100 versions, `round1.csv`).** Best gain in score 0.02 (greed: half of tech waits). Best of all versions with the signals moved to other dates: usually 0.04. The real ones are not better than luck. On average half to cash costs 4 points a year, half to SPY 2.5, tech half waiting 1.2.
- **As insurance:** the most it saves is a deepest loss of 26% in place of 31%, for 4 points a year (cheap fear, half to cash).
- **Round 2 (24, `round2.csv`).** Stocks that react most to the VIX or to fear/greed: leaving them out costs 1 to 3 points, preferring calm ones too, preferring nervous ones brings 1 point and makes the worst 12 months 10 to 14 behind.
- **Round 3 (17, `round3.csv`).** Combinations with each other, with the stock rule, with the forecast jumps: best gain 0.03.
- **Controls.** A signal that knows the future passes (+0.71 in score), one that knows it 60% of the time too (+0.45). K7's own hot-stocks brake is worth +0.37. So the test can see a good signal; these are not.

**Why, most likely:** the brake K7 has looks at its own stocks. The VIX and fear/greed look at the whole market, and are high after the fall, when it is too late to step aside.

Sources: VIX github.com/datasets/finance-vix, fear/greed github.com/whit3rabbit/fear-greed-data (both read into /tmp/mood, not saved here), 3-month VIX `data/outside/vix3m.csv` (Cboe, `research/gather/vix3m.py`).

# Round 4, Kaleb's turn-around: plan, written before any run (Dec 30, 2026, 10:15am)
"What if you try the VIX as opposite? When the VIX is high that gives us more confidence and when it's low we use that as a caution?" Rounds 1 to 3 had each side alone (more tech while high: gain -0.05; caution while low: worse). Never both at once, never with more or less money at work.

**Fear, two-sided:** HIGH = confidence, LOW = caution, in between = K7 as it is. Four ways to measure: VIX (over 80% / under 20% of its last 3 years), VIX against the 3-month VIX (same places), fear/greed turned round (under 25 / over 75), and the average place of VIX and fear/greed (over 80% / under 20%).

| | HIGH | in between | LOW |
|---|---|---|---|
| k tech share | 75% | 50% | 25% |
| l tech share, sliding | 25% + half of the place | | |
| m caution only in money | all in | all in | half in cash |
| n money kept ready | all in | 80% in | 60% in |
| o borrowed money (Fed rate + 1.5%) | 125% | 100% | 75% |
| p the brake | off | as it is | all of it waits, not half |
| q forecast jumps | 7.5% each | 5% | 2.5% |
| r kind of stock | nervous ones preferred | as it is | calm ones preferred |

k to p daily and every 21 days, q and r at their own times: 4 x (6 x 2 + 2) = 56 versions.

**Bars:** the same five. **And a fair rival for m, n, o:** always having the same average share of money at work. More money at work earns more by itself, that isn't a signal. Counted there: return for the swing (year's return over cash / yearly swing), both halves.
**Luck:** the same 300 moves to other dates, best of all versions.
**Older years:** the money rules with the VIX on SPY and on QQQ (from 1999), 1993 to 2011, with 2000-02 and 2008 in it. High VIX in a long fall is where this idea can hurt.
