# Research: testing ideas against the past

**New here, or back after a while? Read [`../WHERE_WE_ARE.md`](../WHERE_WE_ARE.md) first.**

Everything needed to test a new idea is in this folder. Nothing here runs on a schedule or touches the live pretend account (`collector/votes.py`).

| File | What it is |
|---|---|
| `kit.py` | **Start here.** Runs the live three-team account on Feb 2020 to Dec 2026 and tries a new signal against it |
| `example_wikipedia.py` | A complete example of testing a new data source |
| `gather/` | The scripts that gathered company results, insider trades and Congress trades, run by hand on GitHub (Actions > Research data) |
| `government_names.py` | Matches names in federal contract files to stocks |
| `data/prices.npz.xz` | Daily returns, closes and dollars traded for 3,037 US stocks, 2018 to Dec 24, 2026. **Nearly all still trade today: companies that failed or were bought are missing, which flatters every test (see "Missing companies")** |
| `data/open_high_low.npz.xz` | The day's open, high and low as log(price / close) x 20,000, same rows and columns |
| `data/signals.npz.xz` | Which stocks could be bought each day, and the strength and news ranks |
| `data/managers.npz.xz` | Monthly manager counts per stock from SEC fund reports, Oct 2019 on |
| `data/news_mentions.npz.xz` | Daily counts of headlines and name drops per stock (GDELT) |
| `data/news_counts.pkl.xz` | The fuller GDELT counts by outlet, trend and company |
| `data/cusip_to_stock.pkl` | CUSIP numbers matched to stocks |
| `past_scripts/` | Every script behind past tests, kept as a record. They use folders that no longer exist and won't run as they are |

Outside data gathered so far is in `../data/outside/`: Wikipedia page views (2018 on), federal contracts, grants and loans (fiscal 2018 to 2026), and since Dec 27, 2026 company results, insider trades, signs of bets against stocks and trades by members of Congress (next section). The scripts that gathered those are in `gather/`, run by hand on GitHub (Actions > Research data).

## Rules for a fair test

1. Row *t* of a signal may only hold what the public knew by the close of day *t*. Use the date something was **published**, not the date it happened.
2. Decide at one close, buy at the next, pay 0.15% of whatever is traded.
3. Set the bar before looking. **A new team counts only if it beats the present account in both 2020 to 2023 and 2024 to 2026, and clearly beats random picks from the same stocks.**
4. Count and report every version tried. About 2,350 mixes were already tried on these same years, so a new "best" is often luck.
5. If data covers only part of the years, say so. It can't pass the bar on years it doesn't have.

## Research label, news, developers' talk (Dec 31, 2026, 0:30am, Kaleb: "fix the research label then news then developer talk")

Plan pushed before the runs: research and talk stay because they are right; the news outlets only if K7's score falls by no more than 0.2 in either half (2012 to 2018, 2019 to 2026).

| K7 on 2012 to Nov 2026 | Points a year | Score | Halves |
|---|---|---|---|
| Before | +13.4 | 5.1 | |
| Research spending under its other names (872 companies, 8,096 reports; Adobe, Cadence, Tyler had none) | +13.4 | 5.1 | 3.6, 3.8 |
| + developers' talk from a copy that still runs, more names | +13.4 | 5.0 | 3.6, 3.7 |
| + 86 more newsrooms | +13.7 | 5.2 | 3.8, 3.7 |
| + wrong names taken out = **what runs now** | **+13.6** | **5.1** | 3.8, 3.6 |

- **News.** The free index hardly sees Reuters, Bloomberg, the Wall Street Journal, MarketWatch and AP anymore: 4,900 stories a day in 2016, 1,000 in 2026. Now 11,400 and 3,100. Left out on purpose: machine-written stock pages and press releases (`collector/news_history.py`, MORE). All years counted the same way.
- **Wrong names.** Found when Motorola Solutions was about to be bought: phone reviews counted for it. A word that stands next to a money word much less often in the new papers gets a stricter rule (133 words, `gather/news_rules.py`), and 14 names never count (`NOT_THEIRS` in `gather/news_names.py`).
- **Talk.** The old copy of Hacker News ended on Aug 23, 2026. The new one gets every day; same names, same counts. Known for about 60 of the 100 biggest tech stocks (49 before). Still none: Workday, Zoom, Toast, Block (everyday words) and companies hardly anyone there talks about.
- Money and strength hardly moved. The fixes make the live picks right, they don't make K7 better.

## The news of all companies (Dec 30, 2026, 10pm, Kaleb: "figure out ways to get all of the companies")

One rule for every company, living or gone, decided by the names alone and counted again for every day since April 2013 before K7 was run with it (`gather/news_names.py`, `news_rules.py`).
- **Names of one word** (Airgas, Microsemi, Philips) had been left out for companies that developers never talked about, mostly gone ones. Now they count if the word can be told apart: how often it stands next to a money word in all 14.6 million headlines (`data/long/news_rules.csv`). Everyday words (market, energy) don't.
- **Companies with a new number at the SEC after a merger** (Marvell, Cigna, Alcoa, Waste Connections, 66 in all) had no stories at all in the test. Now both numbers count.
- **A name with its own ticker close behind** ("viking vik stock", "progressive pgr price") counts for everybody, however common the word.
- Short forms in the price files are written out, and 70 press names are kept by hand (`press_names.csv`: AT&T, H&R Block, Philips).

About 1,400 companies that had no story now have some (507 living, 914 gone); stories added 2.9% and 2.0%. Of the 1,000 biggest of any year 322 had less than one a month before.
**K7 with it: +13.4 a year, score 5.1, 9 behind. K8: +17.2, 5.8, 9 behind.** A little less money than before, the same strength. It stays, because it is right, not because it is better.
Not solved: Nasdaq and the New York Times (stories mean the index or quote the paper), and names like Compass or City Holding. They count as average.

## Is K7 really that strong, and can it be better? (Dec 30, 2026, 8:18pm, Kaleb)

Plan, written and saved before any run: [`k9/PLAN.md`](k9/PLAN.md). Results: `k9/changes.csv`, `strength.csv`, `parts.csv`, `mixes.csv`. **Short: K7 holds up, none of the ideas makes it better, and it leans hard on a few stocks. K7 and K8 on pretend money were not touched.**

**The news counts first.** Now a story also counts for a company named in its headline (Apple 607 to 1,276 stories a year, Amazon 8 to 637, Berkshire 0 to 2,266), the same way for living and gone companies (stories added: 6.9% and 5.6%). This replaces `gather/news_fix.diff`. The live weekly job counts this way too since Dec 30, 2026, 9pm (Kaleb's yes).

| 2012 to Nov 2026 against SPY | Points a year | Score | Worst 12 months |
|---|---|---|---|
| K7, old news counts | +14.1 | 5.5 | 8 behind |
| **K7, right news counts** | **+14.2** | **5.2** | **10 behind** |
| K8, old news counts | +18.4 | 6.2 | 9 behind |
| **K8, right news counts** | **+18.4** | **5.8** | **10 behind** |

**How strong is it?** (`k9/strength.py`, `k9/with_k8.py`)
- Drawn again 5,000 times from its own quarters: 9 of 10 times between +9.4 and +22.4 a year. This only says how much it swings, not that the years ahead look the same.
- Random stocks from the same lists, 100 times: +1.6 in the middle, +5.3 at best. So the picking did it, not just "big tech".
- **Few stocks carry it.** Without its 5 best stocks +8.4 (score 3.7), 10 best +6.6 (3.1), 20 best +4.0 (2.0). Without the 10 best AND the 10 worst +8.7. NVIDIA is about 41% of the lead, Micron 29%.
- One in five companies left out, 50 times: +9.1 to +15.9, ahead in both halves every time. Behind SPY only in 2022 (3 points).
- Trades at 0.50% instead of 0.15%: +13.1. Everything 10 days late: +13.3.
- After taxes, roughly: 21.6% a year against 13.3% for SPY (before taxes 28.6% and 14.4%). No tax advice.
- **The luck of the search:** the best of 10,000 worthless tries would show a score of about 3.7, of 800,000 about 4.7. K7 has 5.2. Our tries are close relatives, so this is a harsh yardstick, but the room above it is small.
- **K8's extra:** without extras on its 5 best (NVIDIA, AppLovin, Micron, Palantir, Block) it is +1.0 a year instead of +4.2, without 10 it is -0.5. Extras on any of the same agreed stocks, 100 times: +1.4 in the middle, K8 beat them all.

**The 18 changes: none passes.** (Base +14.2 and 5.2.) Votes by kind +13.3 to +13.9 (4.9 to 5.1). Too far, unless the business grew +13.4 to +14.0 (5.0 to 5.1). Steadier climb +13.9 to +14.5 (5.2 to 5.3). Research that pays +13.6 to +14.3 (5.1 to 5.2). Leaving out companies with the most new shares: +9.5 (3.4), much worse, it throws out Facebook, Salesforce, AMD and Palantir while they grow. Least cash left out +13.4 (5.2). Other brakes +13.5 to +14.3 (4.9 to 5.1).

**Which pieces are needed?** Left out one at a time, the score drops by more than 0.2 in a half without votes, brakes, the too far rule, news, managers and funds, or reports. Climb, research, the recipe, the forecast jumps and growing winners are each not needed by the plan's line, because the others step in, but they can't all go: **the simple K7 (votes only, set back monthly) makes the same +14.2 but with score 4.3, 22 behind over 12 months and 34% behind from its best point.** More pieces mostly buy calm.
- Without Climb it looks better since 2012 (+16.1, 5.4, but 13 behind), and worse on 2001 to 2012 (+3.2 and 0.6 against +4.3 and 1.0). Climb stays.

**960 mixes of twelve switches: none passes the plan's rule.** The best score is 6.0 but with +11.9 points a year. Mixes that look best on one half are no better than K7 on the other half (score 4.0 against 3.9, and 3.7 against 3.7; points 13.1 against 18.4, and 9.2 against 9.7). How a mix did in one half says nothing about the other (link 0.01).

**The older years, a smaller K7 on 2001 to 2012** (`k9/old_test.py`): +4.3 a year, score 1.0, 31 behind. No piece left out and no change makes it clearly better. From 2008 on it was weak in every version.

**One to watch, not a K9:** climb divided by the stock's own swings. A bit calmer everywhere (worst 12 months 9 behind, on the older years 27 instead of 31), but 0.3 points a year less since 2012, and it failed the rule.

Not tested: changes in Wall Street's estimates (no free history known). The luck tests and "next to K8" of the plan were only for changes that pass, so there were none.

## The live account, and an honest correction

First reported: 21.4% a year against 14.4% for SPY (+7.0). Re-run cleanly here it is **+6.5**. About 0.3 came from a filter that saw December 2019 manager reports a few weeks early in February 2020. The rest is rounding in the stored data. Read it as "roughly +6 to +7 in a test that knew those years". Always compare a new idea with the number `kit.py` prints, not with +7.0.

| | 2020 (from Feb 3) | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (to Dec 24) |
|---|---|---|---|---|---|---|---|
| Account | 22.5% | 31.6% | -12.9% | 26.1% | 36.7% | 30.7% | 16.4% |
| SPY | 17.5% | 28.7% | -18.2% | 26.2% | 24.9% | 17.7% | 9.8% |

If manager reports ran 5 months late instead of 3, the edge was about +4 (original run). Its worst drop was a little deeper than SPY's.

## Missing companies: found and fixed on Dec 28, 2026

**Use `honest.py`, not `kit.py`, for every new test** (`from honest import *`). These notes used to say `kit.py`'s price table had many companies that are gone. It had 2. Silicon Valley Bank, First Republic, Twitter and Xilinx were all missing, so no pick could ever go bust. `honest.py` adds 2,710 of them, with prices from the SEC's failed-delivery files (`../data/outside/gone_*`), under the same buying rules.

| Points a year ahead of SPY | Without them (`kit.py`) | With them (`honest.py`) |
|---|---|---|
| Live account | +6.5 | **+6.3** (+4.3 in 2020-23, +9.1 in 2024-26) |
| Strength alone | +10.6 | +10.5 |
| Managers alone | +5.5 | +5.0 |
| Fame alone | +4.6 | +3.7 |

A first estimate the same night (`missing_companies.py`, monthly prices) said results were 3 to 5 points too high. **That estimate was wrong:** it counted companies that only changed their number as dead. What is still weak: gone companies borrow the news rank of a living one of like size, have a price only every 2 to 3 days, no dividends and no trading volume. Tables below marked "before" used `kit.py`.

## What has been tried

"Ahead" means points a year ahead of SPY, Feb 2020 to Dec 2026, from the original runs.

| Idea | Result |
|---|---|
| **Three teams, calmer teams get more money** | **Live.** +7.0 as first run, +6.5 here |
| Strength, fame and managers each alone | All less steady than together |
| The 24-vote account (strength plus news) | Replaced by the three teams |
| Buying a whole trend or area at once | Lost to SPY, whether the area was strong, in the news or being bought by managers. The old trend accounts are paused, not deleted |
| Buying dips, earnings reactions, heavy trading | Lost to SPY |
| Headline and story counts, for buying or selling trends (2018 on) | Didn't help the buys or the sells |
| Growing or shrinking metros, regional stocks, headquarters; options and covered calls; betting on falling stocks | Tested in Dec 2026 and none became part of the live account. Exact numbers weren't written down here, so retest before relying on that |
| 24 random sets of picks from the same stocks | All lost to SPY |
| **Wikipedia readers** (26 versions, Dec 27, 2026) | No. As a fourth team, the same as random picks. Readers come 2 to 5 days after the price moves |
| **Government contracts** (28 versions, Dec 27, 2026) | No. Big new contracts alone were +1.5 to +3 but very bumpy (-19 in 2020, +26 in 2022). As a fourth team at best +6.2 against +7.0. Knowing contracts a day later instead of 90 didn't help |

### Combos with the new data (Dec 28, 2026): 70 ideas and 46 random runs, none adopted

Three rounds, each list saved to GitHub before it was run (`combos_dec28*.py`, every result in the matching `.csv`). Before `honest.py`. Live account: +3.7 (2020-23), +10.5 (2024-26), +6.5 (all).

| Idea | 2020-23 | 2024-26 | All | Verdict |
|---|---|---|---|---|
| Strength team alone (all start days) | +5.7 | +17.8 | +10.7 | Best lead. It lagged SPY in 2021 and 2023, and it is not clearly different from the live account (about 80% likely better) |
| Strength alone, 10 stocks | +11.0 | +19.8 | +14.6 | Not tested again on honest data |
| Strength from any stock | +16.9 | +24.1 | +19.9 | Too good to be true, and small stocks suffer most from missing companies. Not tested again |
| Half the money in strength | +4.5 | +13.5 | +8.2 | Same lead, milder |
| Fame + company results | +4.2 | +12.8 | +7.7 | Second lead. With random numbers in its place: +5.0 to +6.4 |
| Fewer stocks in all teams (5 to 30) | +1.9 to +6.7 | +8.7 to +12.7 | +4.7 to +8.3 | Up and down, no steady climb. Start days alone move a result by a point |
| Company results, insiders, Congress, signs of bets against, as a 4th team or a filter | +0.1 to +4.0 | +4.2 to +12.4 | +4.1 to +6.0 | No. Little better than a random 4th team (+2.8 to +4.5) |
| FINRA short interest (7 ideas) | +0.7 to +5.1 | +5.3 to +16.6 | +2.6 to +9.7 | No. Best as a 4th team of little shorted stocks, +6.45, the same as live |
| All evidence in one score, or weights learned from the past | -3.1 to +2.2 | +0.9 to +8.4 | -1.0 to +4.7 | No |
| The Fed's rate (`fed_rate_test.py`) | | | | Sitting in SPY while it rises +5.6, while it falls +2.8: neither helps. But strength was 26 points a year ahead while the rate fell and 1 behind while it rose. Only 5 such stretches, so a hint, not a rule |

2019, which no other test used: strength rebuilt from prices made +23.8% against +21.4% for SPY and +0.6% to +17.8% for eight random runs. That was before `honest.py`: see the harder 2019 check below.

### Niche trends, ETFs and leaders, on honest data (Dec 28, 2026): 65 more versions, 24 random runs

Lists saved before running: `niches_dec28.py`, `etf_rotation.py`, `leaders_dec28.py`, `check_2019.py`. With the earlier rounds that makes about 135 versions tried that night, so expect some luck in the best ones.

| Idea | 2020-23 | 2024-26 | All | 2021-23 only | Verdict |
|---|---|---|---|---|---|
| Live account | +4.3 | +9.2 | +6.3 | +2.4 | The steadiest: ahead over 86% of 12-month stretches, worst one -4 |
| **Lead 1. Leaders of their own niche**: half how far a stock beat its niche over 6 months, half how far it beat SPY over a year | +7.4 | +19.1 | +12.2 | -4.1 | Holds at 3 and 9 months, niches of 8 to 30, other start days, twice the cost (+10.4 to +12.4). Random groups instead of niches: +7.6 to +9.2. Worst 12 months -22 |
| **Lead 2. Strength alone** | +7.6 | +14.3 | +10.4 | +1.0 | +11.2 on other start days. Without its 10 luckiest stocks +2.9, without 20 zero. Worst 12 months -13 |
| **Lead 3. Leaders + strength + managers**, three teams | +6.8 | +13.8 | +9.7 | -1.5 | Smallest worst drop of the leads (-33%). Worst 12 months -12 |
| Strength + managers, two teams | +5.6 | +11.8 | +8.2 | -0.7 | A milder lead 3 |
| Hot niche by moving average points, then strength picks | +1.9 | +15.3 | +7.3 | | Not better than randomly dealt niches (+0.5 to +7.9) |
| Hot niche, then managers, fame, results, insiders or everything picks | +0.3 to +5.9 | +1.2 to +9.1 | +1.4 to +4.8 | | No |
| The site's 315 trends, then strength picks | +1.7 | +16.2 | +7.6 | | Behind the live account in 2020-23 |
| In SPY while SPY is under its 200 day average | | | +3.8 | | No, for strength |
| Rotating between 120 broad and industry ETFs (24 ways) | -9.7 to +8.5 | -7.3 to +3.3 | -8.7 to +3.6 | | No. The edge is in picking stocks, not areas |

**The warning: 2019, which none of these rules had seen.** SPY made +21.4%. Among all stocks, leaders made +8% and strength (without news) +7%, no better than random picks. Among the most managed half, which is closer to the real rules but uses early 2020 counts, leaders made +19% and strength +13%, random picks +11% to +22%. So every lead lost to SPY that year, and all of them owe most of their edge to 2020 and 2024-25. They may only work in some kinds of market.

**None is adopted.** The leads swing more than the live account (27% to 32% a year against 22%), and the chance that each is truly better than it is only about 70% to 77%.

Short-term ideas from the first weeks are in `../IDEAS.md`.

## Traps already found

- Federal contracts: the Defense Department publishes 90 days late, and shared contracts carry placeholder sizes up to $1 trillion. Drop anything over $20 billion.
- Contracts were gathered by the first word of a company's name. A second pass (started Dec 27, 2026) adds names such as ModernaTX. The tests above ran before it finished.
- Cencora (COR) and V2X (VVX) aren't in the price table.
- Wikipedia: some pages (F5, NetScout) have years of robot traffic, and some pages only exist since the company got popular.
- A company registered abroad has a different CUSIP, so its managers were undercounted until that was fixed.
- Ticker changes break history. Check old and new tickers.

## Sources looked at and not used

- The Pentagon's daily contract page refuses programs. That is respected.
- Google Trends' official access is by application only. Reddit is closing its free access.

## The four new sources (gathered Dec 27, 2026, tested Dec 28: see the combos above)

| Source | Files | Stocks covered (of 3,037 in the test) | Years | Delay | Gaps |
|---|---|---|---|---|---|
| 1. Company results | `results_{year}`, `results_foreign`, `results_dates`, `results_companies` | 2,920. By days a stock could be bought: 98% | Reports published 2017 on. Each also repeats the year before | Full report: usually 38 days after the quarter ends, 9 in 10 within 59. The announcement is often earlier: `results_dates` has the minute | Numbers stop Sep 30, 2026 (announcement dates run to Dec 18). 246 are foreign companies, most with full numbers only once a year. The other 117 are mostly funds, plus foreign companies and a few banks that don't report to the SEC |
| 2. Insider buys and sales | `insider_buys`, `insider_sales_{year}` | 2,737 with any trade, 2,498 with a buy | 2017 to Dec 23, 2026, no month missing | Usually 2 days after the trade, 9 in 10 within 4 | Most foreign companies didn't have to report. 1,062 of 156,090 buy lines are corrections nobody could match or have a warning: check `status` and `flags` |
| 3a. Failed deliveries (shares sold but not handed over on time) | `bets_fails_{year}` | 3,034 | Jan 2017 to Nov 30, 2026, every trading day | About 27 days, 35 at most | A stand-in, not short interest. `public` is worked out from the SEC's usual posting days plus 5 |
| 3b. Stocks US funds bet against themselves | `bets_funds` | 2,928 | Reports published Oct 2019 to Sep 29, 2026 | Usually 56 days, 9 in 10 within 60 | Only about 170 to 260 funds a year, a few big ones make most of the lines. Nothing before Oct 2019 |
| 3c. Put and call options in big managers' reports | `bets_puts_{year}` | 2,946 | 2017 to Dec 17, 2026 | 46 days after the quarter ends | Trading firms (Jane Street, Susquehanna, Citadel) hold most of them to balance their books. Compare puts with calls, or leave those firms out |
| 4. Members of Congress | `officials_trades`, `officials_reports` | 1,814 since 2018 | 2014 to Dec 23, 2026 | Usually 26 to 40 days after the trade | Paper scans nobody could read: about 3% of House and 15% of Senate reports since 2018. Only dollar ranges, never amounts. The yearly lists (`annual_b`) come over a year late |

**Using them without hindsight**
- `public` is New York time. Anything after 3:30pm counts from the next trading day. Congress has only a day (`filed`), so always count it from the next trading day.
- Never use `end`, `traded` or `noticed` as the date something was known.
- Compare a quarter with the same quarter a year before inside the same report: share counts aren't adjusted for splits.
- `results_companies.csv` says which SEC number is which stock. One with a blank `cusip` and a small `seen` is usually a typo in a filing. Some stocks have two numbers (Disney before and after 2019).
- `results_foreign` is in each company's own currency.

**Where they come from.** The SEC still turns away GitHub's machines (checked Dec 27, 2026), so sources 1 and 2 are read from open copies of the SEC's public domain files, by the same maker as the fund reports used since Dec 24 (ZipLime on Hugging Face, Apache 2.0). Source 4 is that maker's copy (CC0) of the House and Senate reports.

**Terms, source 4.** Federal law (5 U.S.C. 13107(c)) and the Senate site forbid any commercial use of these reports, except by news media. Research with pretend money is all they are used for here. Settle whether trading real money on them is allowed before doing it.

**Source 3, the real numbers.** Since Dec 28, 2026 FINRA's own short interest is gathered through Kaleb's free account into his private repo `short-data`: all 216 counts from Dec 29, 2017 to Dec 15, 2026, NYSE and Nasdaq stocks included, known for 99% of the days a stock could be bought. FINRA doesn't allow passing it on, so nothing per stock may be copied here. The three sets above came first, as stand-ins. Nasdaq and NYSE sell theirs. Copies of FINRA's numbers on Hugging Face were left alone for the same reason. The three sets above are public domain SEC records instead, read from open copies (XOOMAR for failed deliveries, ZipLime for the other two). None of them counts all the bets against a stock, so say "signs of bets against", never "short interest".

## The 17-year lab (Dec 28, 2026)

`lab.py` tests on 2012 to 2026: the 1,000 biggest US companies of each day, gone companies included, 30 stocks, 0.15% cost. Made from `data/long/`. Checked: all 1,000 in equal amounts lands within half a point a year of RSP, the real fund.

**The bar, set before testing:** ahead of SPY in 12 of 15 years, a score of 3 (yearly edge / its yearly swing x square root of years), and ahead in both halves. Why so high: with 7 years, 1 idea in 16 is ahead in 6 of them by luck alone, and the best of 50 useless ideas usually shows +10 to +13 a year.

**Round 1, `long_ideas.py`, 68 ideas, listed first.** Picked on 2012-19 only, then run on 2020-26. One got through: *research against price* (research spending / market value).

| Points a year against SPY | 2012-19 | 2020-26 | all | years ahead | score |
|---|---|---|---|---|---|
| research against price | +9.7 | +7.4 | +8.6 | 10 of 15 | 2.1 |
| strength (our own first team, no news) | +2.5 | +5.5 | +3.9 | 9 of 15 | 1.1 |
| leader of its industry | +3.6 | +1.8 | +2.8 | 9 of 15 | 0.8 |
| cheap / good business / insiders / managers and mixes of them | below 0 to +2 | mixed | mostly below 0 | | |

**Trying to break it, `break_research.py` and `research_big.py` (about 80 more versions).** Holds: other start days, costs, sizes, 3 months late, without drug companies, without its 10 luckiest stocks (+6.5). Does not hold up:
- Random companies that do research made +2.1 (biggest 1,000) and +2.9 (biggest 500); the luckiest of 40 random sets made +9.3. QQQ, a plain tech fund, made +4.4. So a good part is "tech won", and the real extra is nearer 4 to 6 points.
- Without chips, computers and software the second half drops to +0.8.
- "Only the biggest 500" met the bar in this lab (+9.3, 13 of 15 years, score 3.1), but in the other lab (`honest.py`, other prices and pretend account) it made +3.9 in 2020-26 instead of +10.2, while the biggest 1,000 made +9.5. The order flips, so the 500 was partly luck.
- As a 4th team beside the live three it adds nothing (+5.8 against +6.3), the same as random research companies (+4.8 to +6.0).
- It is public knowledge: Chan, Lakonishok and Sougiannis, Journal of Finance 2001 (older years than ours).

**Verdict: the best lead so far and the only one that held on years it had not seen, but not good enough to add.** The live account is unchanged. About 285 versions tried in all since Dec 28.

## Every bucket scored by itself (Dec 28, 2026)

The question: does the bucket say anything about how a stock does later, against stocks of the same size and climb? Not yet against SPY, and not a trading test. The 4,000 biggest US companies, 2011 to Nov 2026 where the data goes back, gone companies included, only what was public, only fresh prices.
Scripts: `signal_lab.py` (the yardstick), `all_buckets.py` (147 numbers; `all_buckets_singles.csv` each alone, `all_buckets_best.csv` the most a bucket can tell), `bucket_insiders.py`, `market_buckets.py` (Fed, ETF money, trends), `follow_up.py`, `leak_check.py`.

"Better of two" = of two stocks, how often the one with the better score did better (50 = coin flip), worked out from the rank correlation. From a learner that only ever saw earlier years.

| Bucket | Correlation, 3 months / 1 year | Better of two, 1 year | The 800 biggest only, 1 year | Numbers that count alone |
|---|---|---|---|---|
| Prices | +0.091 / +0.137 | 54.4 | 50.7 | 12 of 32 |
| Company results | +0.078 / +0.123 | 53.9 | 51.7 | 14 of 34 |
| Bets against | +0.041 / +0.085 | 52.7 | 49.8 | 1 of 13 |
| Managers and funds | +0.052 / +0.074 | 52.4 | 50.8 | 4 of 16 |
| Insiders | +0.030 / +0.043 | 51.4 | 50.1 | 4 of 19 |
| Congress | +0.014 / -0.002 | 49.9 | 49.8 | 4 of 17 |
| News mentions | +0.011 / -0.011 | 49.7 | 50.2 | 0 of 15 |
| Fed rate | no clear link with SPY | | | |
| ETF money (33 funds) | about +0.05 at a year, not sure enough | | | |
| Our trends | a trend's climb says nothing about its next months | | | |
| Daily ETF holdings | since mid-December 2026: can't be scored yet | | | |

- What works is mostly about AVOIDING: wild stocks (-0.114 at 6 months), companies that lose money, companies that keep issuing shares (-0.077), many shorts (-0.068, just under the line). Buybacks +0.054, profit on assets +0.077. Most of it is in smaller companies.
- What managers and funds BUY or SELL has no link (-0.004 to +0.007). HOW MANY own a stock has a small one (+0.05).
- News was only counted (how often a company is named), never read: good or bad news was not told apart.
- `market_buckets.py` shows a strong link for SEC industries that climbed (+0.10); it did not hold up in money or among bigger companies (`follow_up.py`).

### Two mistakes found and fixed that day
1. **Old prices.** Small companies don't have a price every day in the failed-delivery files. A jump before the buy then looked like a gain after it: insider buying seemed to give +0.7% in a week at small companies, with fresh prices +0.3% and not sure. Always ask for a new price on the day of buying (`signal_lab.py`).
2. **Future splits.** `shares_ago` was not put into today's shares while `shares` was, so "more shares than a year ago" held the stock's FUTURE splits. A learner found it: +12.3 a year with 20 stocks, score 4.7. Fixed: -3.8. `hunt.csv` and `all_buckets_*.csv` are from after the fix. Run `leak_check.py` on every new number.
   NOT YET REDONE: `long_ideas.csv` from the same morning used the wrong number in "fewer shares", "MIX all five" and every idea with "good" in its name. Ignore those rows. *Research against price* didn't use it.

`hunt.py`, the learner on company results as a pretend account: -2.7 a year against SPY for the version fixed beforehand. Not an idea to use.

### The single best way in each bucket (`best_way.py`, Dec 28, 2026)

Picked on the older half of each bucket's history only, out of 60 to 170 ways, then measured once on the newer half. "Better of two": 50 = coin flip. "Fifths": return of the best fifth less the worst fifth over the span, newer half.

| Bucket | Best way | Span | Newer half: link, better of two, years right | Fifths |
|---|---|---|---|---|
| Company results | fewer shares than a year ago | 1 year | +0.142, 54.5, 7 of 7 | +9.7% |
| Bets against, 800 biggest | shorts need few days to buy back | 1 year | +0.081, 52.6, 3 of 3 (from Mar 2023) | +7.0% |
| Bets against, all | shorted by mutual funds + few shorts in all + many failed deliveries | 3 months | +0.044, 51.4, 4 of 4 | +1.8% |
| Company results, 800 biggest | big buybacks for the price | 1 year | +0.089, 52.8, 6 of 7 | +4.2% |
| Prices | small daily swings | 1 year | +0.115, 53.7, 5 of 7 | -1.5% (few huge winners among the wild ones) |
| Managers | few owners leaving + owned by many | 1 year | +0.067, 52.1, 5 of 5 | -0.5% |
| Congress | big buys, $50,000 or more | 3 months | +0.024, 50.8, 5 of 6 | too few to say |
| ETF money (33 funds) | money that came in last month | 1 year | +0.064, 52.0, SURE only 2.1 | |
| Fed | falling rates: fast growers do better (+3.8% in 3 months, -1.1% while rising) | 3 months | only 3 falling stretches, no separate check possible | |
| Insiders | nothing held (+0.002) | | | |
| News | nothing held (+0.002). Good and bad headlines by word list, 2026 only (`news_tone.py`): +0.005 | | | |
| Our trends | nothing to trust: trends that climbed for a year did worse the next (-0.09), but the labels are from Dec 2026, which makes fallen stocks that came back look better | | | |

`trends_fresh.py`: with fresh prices the strong industry link of `market_buckets.py` falls from +0.10 to about +0.02, and "ahead of its trend last month falls back" from -0.045 to -0.008. Both were old prices.

### How often is a bucket RIGHT when it is most sure? (`conviction.py`, `safe_side.py`, `other_two.py`, Dec 28, 2026)

Seven yes/no questions for each stock (up, up 5%+, beats similar stocks, falls 20%+, has peaked ...). A learner per bucket, retrained every January on finished earlier years, so every answer is about a year it had not seen. Score: of one stock that did and one that didn't, how often it rates the right one higher (50 = coin flip). **Every bucket is best at the same thing: spotting stocks that will fall 20%+ in a year** (usually 26% do; 74% don't).

| Bucket | Score | Surest 1% to fall 20%+: really did | Safest 1%: did not |
|---|---|---|---|
| Prices | 72.3 | 60% | 94% (worst year 82%) |
| Company results | 71.5 | 58% | 91% (54%) |
| Trends (groups from past prices and industries, not our labels) | 70.4 | 57% | 89% (65%) |
| Managers | 65.7 | 47% | 90% (75%) |
| Bets against | 65.2 | 49% | 90% (85%) |
| ETF holdings (stand-in: active funds' monthly reports, 2023 on) | 63.6 | 44% | 89% (85%) |
| Insiders | 61.2 | 43% | 90% (77%) |
| Congress | 55.7 | 22% (usual 21%) | 89% (usual 79%) |
| News mentions | 54.1 | 34% | 82% |
| Fed (SPY up a year later, rule from 2001-12, scored 2013 on) | 53 | SPY up in 93% of months after 6 months of rising rates, 65% after falling, usual 81%; only 4 rising stretches since 2001 | |
| ETF money (33 funds, beats the average fund) | 52.4 | top 5 for new money beat it 51%, usual 49% | |

- All together (72.4) are no better than prices alone. For WINNERS the best score is 61 (up in a year) and 54 (beats similar stocks). PEAKS can't be called: 57 at best, right 21% of the time against 15%.
- `conviction.py singles` was written but not run.

### Real value before the price (`value_first.py`, Dec 28, 2026)

- **The business is what moves a stock.** With hindsight, the profit gained in a year goes with that year's return at +0.26, the right sign in every month since 2011. Of companies whose sales rose 15%+ and profit 25%+, 61% beat similar stocks; of those whose profit fell 25%+, 31%.
- **Take-offs can be seen coming from public numbers.** Score 82.6: the surest 1% took off 64% of the time (usual 13%). Falling profit: 78.9, right 85% (usual 26%).
- **But the price already knows.** The surest 1% for a take-off beat similar stocks 42% of the time (usual 45%). None of 16 setups written down beforehand (speeding up, better margins, not moved yet, cheap, insiders buying ...) does clearly better than usual. NVIDIA set off most of them in 2016, 2020 and 2023, and so did more than 1,000 other companies, whose stocks on the whole did no better than usual.
- So what is needed is a sign of the business BEFORE it is in a company report: traces left by the people who use the product.

### A points card, and teams side by side (`points.py`, `points2.py`, Dec 28, 2026)

- **The danger card works as a prediction.** Plain ranks (wild swings; low dividends and profit for the price; few and small owners; no insider selling; many shorts), chosen on answers finished by 2018: score 75 then, **71.5 on 2019 and later**, as good as the learner. The upside card doesn't (54.8, then 51.0).
- **As a shield it hurts.** Leaving out the 30% most dangerous turns strength from +5.7 a year (2019-26) into -3.9, a random 30% into +2.9; the live account from +6.5 (2020-26) into +0.8, a random 30% into about +5. The big winners look dangerous too. Asking which of two equally wild stocks soars and which crashes: 56.3 to 2018, 52.5 after; no use either.
- **Two teams side by side is the best combo so far.** Half strength (without news), half research against price, evened out each quarter: +7.4 a year in 2019-26 and +5.1 in 2012-18, ahead in 12 of 15 years, score about 2 (target 3), worst 12 months -33. Ten times with random research companies instead: +3.3 (best +4.7). With the shield on the research half only: +6.4 and +3.6, worst 12 months -21.
  Not proof: strength and research had both been looked at on these years, and about 30 combinations were tried in these two rounds. A good part comes from 2020.
- In the live account's lab (2020-26) nothing beat the live account (+6.5): research as a 4th team +5.0, in place of fame +5.5.
- The live account is unchanged.

### Company values fixed, sizes, small companies (Dec 28, 2026, afternoon)

- **Company values.** Some reports count shares the company bought back (Coca-Cola: $319 billion for $196 billion). `lab.py` now uses the average number in investors' hands when the other has been 8% or more above it in most reports. 19 of 20 known values now fit (Exxon still doubles: no average in its reports). **Everything above this section was run before the fix.** The two-team combo again (`recheck.py`): +6.8 a year, 12 of 15 years, score 2.1; research alone +8.7; the best of 20 random teams next to strength +3.7. Bought only at fresh prices with other start days (`sizes.py`): +5.6 and +5.7 in the two halves, 11 of 15 years. So: about 5.5 to 7.
- **Buying less of dangerous stocks** (`sizes.py size`): no use. Half the money for the dangerous ones and the rest in SPY: +4.6 / +4.9 for +5.6 / +5.7, the same score; simply owning less of everything does as well.
- **Smaller companies** (`sizes.py small`): no use after costs. The two teams on the 1,001st to 2,000th biggest at 0.5% a trade: +2.7 / -4.2, falls of 60%; on the 2,001st to 4,000th at 1%: -12.9 / -10.1. At half those costs still behind in 2019-26. The links with small companies are mostly about what to avoid.
- **The combo runs as a second pretend account** since Dec 28, 2026 (`collector/pair.py`). From June 22 to Dec 24, 2026 it would have lost 9% while SPY made 1.5%: chip stocks that had soared fell 40 to 80% (climbing team -33%), the research team made 17%. Both data sets agree on that.

**Exxon too (2:35pm).** About 1 in 6 of the biggest companies gave no average share count (Exxon, Bristol-Myers, Merck, Boeing), so their value was wrong or missing. `gather/long_history.py` now works it out as profit / profit per share; all 27 known values checked fit. With that (`recheck.py`): research +9.5 a year, score 2.5; the two teams **+7.7 a year (+7.8 to 2019, +7.7 after), 12 of 15 years, score 2.5, worst 12 months -30**; best of 20 random teams next to strength +4.3. The numbers in the section above are from before this. The second pretend account's first picks were made again with the right values at 2:36pm on Dec 28, before anything was bought.

**Crashes that were read as splits (Dec 28, 3pm). These are the numbers that count now.** While checking company values, `lab.py` turned out to have removed some real price drops as if they were stock splits (ServiceNow on Oct 30, 2026: -33%, read as 3-for-2). That made the strength team look better than it was. Now a split needs proof: the company's own share count changed to match, or a second price source (Yahoo) shows no drop that day. A jump with neither source to check it is removed only if it is an exact 2, 3, 4... to 1; 2 of 256 such cases are in big companies.

| `recheck.py`, points a year ahead of SPY | 2011-19 | 2020-26 | All | Ahead in | Score |
|---|---|---|---|---|---|
| Strength (no news) | +2.7 | +6.4 | +4.4 | 10 of 15 | 1.3 |
| Research | +11.1 | +6.4 | +8.9 | 10 of 15 | 2.4 |
| **Two teams** | +7.2 | +7.1 | **+7.2** | 12 of 15 | 2.4 |
| 20 random teams next to strength | | | +2.3 (best +5.2) | | best 1.8 |

Worst 12 months for the two teams: 30 points behind SPY. **Everything above this section was run before this fix**, so strength and anything that uses past prices may be a few points too high there.

**How close the company values are.** Against 152 published values: half are within 0.9%, nine in ten within 3.5%. Further off: MicroStrategy (-19%), Hershey (-16%), Boeing (-16%), Intel and D.R. Horton (about 5%), mostly because of new shares since the last report we hold (Sep 30, 2026). Six are missing: Visa, Disney, BlackRock, Marvell, Copart, Veralto.

### Every bucket on top of the two-team combo (`all_in.py`, Dec 28, 2026, 3:30pm)

147 numbers from 7 buckets, each both ways round and in three ways (a third team, a help in picking, a reason to leave a stock out): 882 versions, plan saved before the run. Results: `all_in.csv`, `all_in_best.csv`, `all_in_luck.csv` (300 made-up numbers), `all_in_mix.csv`, `all_in_closer.csv`, `all_in_attack.csv`.

- **By the rule set beforehand nothing passed.** The version chosen on the first years did not beat the plain combo in the later years for any bucket. Only 9 of 882 had a better score in both.
- **All buckets at once is worse:** every bucket as help +4.9 a year (combo +7.1), a learner with all 147 numbers as third team +2.4, as help +3.4. The Fed rate, SPY's direction and swings as a dial between the teams: 24 of 27 within a point of the combo or worse, best +8.3.
- **Two small helpers stood out over all years** (found by looking at all of them, so weaker proof): NEWS (how often stories name the company, last week to last year; a quarter as much say as the team's own rank) and MANAGERS (leave out the fifth of stocks that take the smallest place in managers' funds).

| Points a year over SPY | 2012-17 | 2018-22 | 2023-26 | All | Score | Ahead in | Worst 12 months |
|---|---|---|---|---|---|---|---|
| The combo as it is | +6.3 | +4.6 | +12.0 | +7.1 | 2.4 | 12 of 15 | -31 |
| + news (known since 2018) | +6.3 | +7.1 | +13.7 | +8.4 | 3.2 | 13 | -19 |
| + managers | +7.0 | +8.4 | +14.8 | +9.4 | 3.3 | 14 | -22 |
| **+ both** | +7.0 | +9.1 | +13.6 | **+9.4** | **3.7** | 14 | -15 |
| Best of 200 made-up numbers in their place | | | | +8.0 / +7.7 | 2.7 / 2.5 | | |

  **Attempts to break them:** news 1, 3 or 6 months old still +8.1 to +8.2 (score 3.1 to 3.2); every strength from 0.1 to 1 gives a score of 3.1 to 3.2; company size in place of the news +6.7; only whether a company is followed by the news +7.3; the news turned round +2.7; 15, 20 or 50 stocks a team and 0.4% a trade all better with both than without. The managers part is weaker: reports 3 to 6 months older take most of it away (+7.9, +7.3), against stocks of the same size +7.5, and size alone does nearly as well (+7.9).
  Expect less than +9.4: these two were picked out of 882, and the news part rests on 9 years.

### Trying to break the news helper (`break_news.py`, `break_both.py`, Dec 28, 2026, 4:15pm). THESE NUMBERS REPLACE THE +9.4 ABOVE

List of attacks saved before any run. New data: `data/long/news_named.csv.xz`, stories that name each company, April 2013 to now, for living AND gone companies by one rule (`gather/news_names.py`, from GDELT). The old counts only covered companies that still exist.

**As a way to earn more, the news broke.** By the rule set beforehand (no gain in the unseen years = broken):

| Points a year over SPY, from April 2014 | 2014-17 (unseen) | 2018-22 | 2023-26 | All | Score | Worst 12 months |
|---|---|---|---|---|---|---|
| The combo as it is | +2.6 | +4.6 | +12.0 | +6.1 | 2.0 | -31 |
| + news | +2.5 | +5.4 | +13.5 | +6.8 | 2.4 | -16 |
| + managers | +3.6 | +8.4 | +14.8 | +8.8 | 2.8 | -22 |
| + both | +2.7 | +6.7 | +13.1 | +7.3 | 2.8 | -13 |

From January 2012, like the table above: combo +7.1 (2.4), + news +7.9 (3.0), + managers +9.4 (3.3), + both **+8.2 (3.3)**, not +9.4 (3.7). Both still ahead in 14 of 15 years.

- **Gain from news:** +0.5 a year, drawn again from its own quarters between -1.8 and +2.8, above zero 64% of the time. The best of 882 made-up numbers does as well (+6.7, score 2.4).
- **It is fame, not news:** 24 months old it works as well (+6.9). After size, climb, wildness and research are taken out: +6.3 against +6.1.
- **What held:** the calmer ride. Worst 12 months -16 for -31; 150 times with the news of another company of the same size and industry: middle -24, best 5% -21. Better on 18 of 21 mixes of start day and evening-out day. Without its best 1, 5, 10, 20 stocks, without the 20 or 50 biggest, without 2020, a day late: a gain of 0.3 to 0.9 each time.
- **Other stocks** (1,001st to 2,000th biggest): -0.6 becomes +2.8, all of it from 2018-22; -2.4 became -3.3 in 2023-26.
- **The managers rule held better:** it helped in all three periods, and beat all 150 swaps with another company of the same size and industry (middle +5.3). But it was found by looking at these years, and reports 3 to 6 months older take most of it away.
- **THE COMBO IS A TECH BET.** Without SIC 35, 36, 73 (computers, chips, software) it makes -0.5 a year against SPY, with both helpers -0.7. Whatever we add, it needs tech to do well.

### The third team: what developers and scientists already know (`talk.py`, Dec 28, 2026, 5:15pm)

818 companies looked up in life-science papers by quarter, 2010 to 2026, and every company in Hacker News posts by month. Tests and rules saved before the data arrived. Results: `talk_links.csv`, `talk_team.csv`.

- **The business: yes, a little.** When scientists use a company's products more, its sales grow faster a year later, beyond what today's growth and size say: link +0.038 (sure 3.5; +0.027 / +0.055 in the two halves); papers and developers together +0.030 (3.9).
- **The stock: no.** The same growth says nothing about the later return against similar stocks (0.00 a year on, +0.01 / -0.03). The market already sees it.
- **As a third team: no.** Alone +5.4 a year in 2012-18, -3.1 in 2019-26. Next to the other two it takes the score of 2019-26 from 2.7 to 1.6 and beats 0 of 20 random teams there (17 of 20 in 2012-18). EARLY (talk grows, price and sales don't yet): +1.0 and -7.0.
- **One number passed the saved rule: how MUCH developers talk about a company, not how fast it grows.** Link with the next 3 months +0.036, sure 3.0 and 2.0 in the two halves (1 of 56 tests of stocks that points up in both). `talk_level.py`, April 2014 on: the 30 most talked about +6.6 a year (+5.7 / +4.3 / +11.0 in 2014-17, 2018-22, 2023-26), score 2.8, worst 12 months -20; as a third team next to the combo +6.5, score 2.6 (combo alone +6.1, 2.0); the fund QQQ +4.9, 2.1; 100 random teams of talked-about companies: best 5% +3.1. Without tech it is -1.7 a year, so it is another tech bet, and mostly the famous names (Apple, Microsoft, Amazon, Facebook, Nvidia, Tesla).
- Nvidia: always among the most talked about (top 10% from 2013 on), but the growth numbers were usual before its best years. They would not have singled it out.
- A weak spot: which names were looked up in papers was decided by their total over all years, so companies that became known later are in. That helps the team, and it still failed.

### Four ideas to improve the combo (Dec 28, 2026, 8pm)

**1. Outside tech (`non_tech.py`, `balanced.py`): no team found, but the "tech bet" is only half true.** Plans saved before the runs.
- 58 teams from the big companies outside SIC 35, 36, 73: 29 numbers, against all or against their own industry. None beat SPY in both halves (2012-18, 2019-26). Even random ones trail SPY by 2.2 and 4.7 a year, because SPY itself holds a lot of tech (22% of the money in 2012, 50% now). The climb inside its industry: -2.6 / -4.1. Profit growth for the price: -7.8 / -1.3.
- **The combo is not just tech.** With every pick swapped for a company of the same industry and size (200 times) it makes -2.9 a year against SPY instead of +7.1; the real one beats all 200. It picks well, but its picking pays off mostly among tech companies.
- Spread over 13 industries like the whole market's money, the combo still beats SPY in both halves, with less: +4.8 and +3.3 (score 1.4 against 2.4); with the managers rule +4.6 and +5.0 (1.9). As a third team no balanced team helps the combo in both halves.

**2. Managers rule and news on pretend money:** the third account, `collector/trio.py`.

**3. What the government knows first (`gov_fda.py`).** Contracts were NOT new: 28 versions were tested on Dec 27 (2018 on, only companies on our lists), without success. Now again from fiscal 2009 and with gone companies: results below.
- **FDA decisions: no.** 58,629 devices cleared, 42,799 decisions on high-risk devices and 82,566 on drugs since 2008, matched by `who_is_it.py`. Only about 47 of the 1,000 biggest have regular decisions. All seven teams: +2.4 to +5.6 a year in 2012-18, -0.9 to -4.2 in 2019-26, no better than random ones of the same companies (+4.5, -3.1). As a third team or helper no better either; same for the 1,001st to 2,000th biggest.

- **Government contracts: no** (run Dec 29, 2026, once all years 2010 to 2026 were in; 7 numbers, plan saved before). About 171 to 229 companies with $5 million or more a year in contracts. Against SPY, 30 stocks: -4.9 to +1.3 points a year in 2012-18 and -2.0 to +1.7 in 2019-26. Nothing beat 95 of 100 random teams of the same companies in both halves. The closest was the mix of all three (+0.1 and +1.7 a year; better than 80 and 99.5 of 100). As a third team or a helper it also misses the bar in the older half. Table: `gov_fda_contracts.csv`.

**4. Choose on some years, judge on others:** used for all of the above.

### Every stock against its own industry's ETF, and SPY's split with the best of each area (`own_etf.py`, `match_split.py`, Dec 28, 2026, 9pm; Kaleb's ideas)

SPY stays the last test, but picking is now judged against the ETF of each stock's own industry (11: XLK, XLF, XLV, XLE, XLI, XLP, XLY, XLU, XLB, VNQ, VOX), with dividends and without costs. Plans saved before the runs. One flaw found after the first run and fixed: money without a pick sat in SPY, which made research at banks and utilities look good; now it sits in that industry's ETF.

- **The combo does pick better than its industries:** +4.4 points a year ahead of the same money in each stock's own ETF (+4.6 in 2012-18, +4.3 in 2019-26), so about 4.4 of its 7.1 come from picking and the rest from which industries it is in. With news and managers: +5.8 (+4.2, +7.3).
- **Nearly all of it in tech.** The climb inside tech, 10 stocks: +11.9 and +7.3 against XLK, better than 99% of random picks. In the ten other industries together the climb trails their ETFs (-1.3, -2.5).
- **Outside tech one number held in both halves:** companies buying back the most stock for their price, +1.1 and +0.9 a year against their ETFs (random -0.7, -2.1), ahead in 6 and 7 of 10 industries. Fewer shares than a year ago: +0.7, +1.5, just short of the bar. Choosing the best number for each industry apart is mostly luck: ahead in the other half in about half of them.

| SPY's split, best stocks of each area; points a year over SPY | 2012-18 | 2019-26 | All | Score | Worst 12 months |
|---|---|---|---|---|---|
| Rules chosen on 2012-18 only (tech: 6-month climb, rest: buybacks) | +0.8 | **+1.8** (unseen) | +1.3 | 0.9 | -13 |
| Rules chosen on 2019-26 only (tech: research, rest: fewer shares) | **-0.3** (unseen) | +4.5 | +2.2 | 1.0 | -10 |
| Tech climb + research, rest research + buybacks | +0.3 | +2.0 | +1.2 | 0.8 | -12 |
| The same with managers and news | +0.3 | +3.2 | +1.8 | 1.4 | -7 |
| Random stocks, same split | -1.9 | -2.1 | | | |
| The combo | +6.5 | +7.7 | +7.1 | 2.4 | -31 |
| Third account's rules | +5.8 | +10.4 | +8.2 | 3.3 | -13 |
| Half third account's rules, half SPY's split | +3.1 | +6.9 | +5.0 | 2.9 | -10 |

So the idea works, but small: it follows SPY closely and adds 1 to 2 points. What makes the combo earn more is that it may own much more of what is working. Its cost is the rougher ride.

### An extra bet on the winning industry, with a pull-back (`gather/winner_bet.py`, `winner_bet_etfs.py`, `combo_split.py`, Dec 28, 2026, 9:15pm; Kaleb's idea)

The market's split, but the industry that did best gets 1.5 or 2 times its share; after 4 quarters in a row as the winner it goes back to normal. Plans saved before the runs. 100 years come from Kenneth French's data library (only our results are saved, his data may not be passed on).

- **Kaleb's rule holds over 100 years when "winner" means best over the last 12 months:** 2x, back to 1x after 4 quarters in a row: +0.24 a year (1927-1969), +0.58 (1970-1999), +0.82 (2000-now), all +0.50, score 3.2, worst 12 months -3. Better than 95 of 100 random winners in both judged spans (+0.28, +0.45). It passes the bar set beforehand. With 12 or 10 industries; with 17 the last span is a hair below zero, with 30 and 49 there is next to nothing.
- **The pull-back is the good part.** Without it: about the same return (+0.47) but the worst 12 months are -8 instead of -3. An industry that had been the 12-month winner for 4 or more quarters trailed the market by 5.1% over the next year, behind it in 63 of 100 cases (60 quarters, many next to each other); after 1 quarter as winner it was 3.1% ahead.
- **Best over the last quarter only: no use** (-0.17 a year), and 4 in a row then happened 2 times in 100 years, never since 2012. Keeping the bet until it falls out of the best 30%: no use either (-0.06).
- With real ETFs since 2012 the same rule adds about 0.6 a year to the plain split (-0.2 in 2012-18, +1.4 in 2019-26).

**With the two-team combo picking inside SPY's split (`combo_split.py`), points a year over SPY:**

| | 2012-18 | 2019-26 | All | Score | Worst 12 months |
|---|---|---|---|---|---|
| Combo inside the split | -1.2 | +0.4 | -0.3 | 0.0 | -23 |
| + bet on the winner with pull-back (12 months, 2x) | -1.8 | +2.8 | +0.6 | 0.4 | -22 |
| Combo with news and managers inside the split | -0.4 | +2.2 | +0.9 | 0.8 | -15 |
| + the bet with pull-back | -1.0 | +5.1 | +2.2 | 1.4 | -14 |
| Half that, half the third account's rules | +2.4 | +7.8 | +5.2 | 2.7 | -14 |
| Third account's rules alone | +5.8 | +10.4 | **+8.2** | 3.3 | -13 |

Random winners on the same picks: middle -0.5 / +2.3, best 5% +0.2 / +4.2. So the bet helped lately and not before 2019. Holding the combo to SPY's split takes away more than the bet gives back, because the combo's climb only works in tech.

### All the ideas in one strategy (`all_together.py`, Dec 28, 2026, 9:50pm)

160 mixes of the blocks found so far, always around the two-team combo. Plan saved before the run (it said 208; mixes that would have been the same twice were left out).

| Average change when a block is switched on | Points 2012-18 | Score | Points 2019-26 | Score | Worst 12 months | Kept? |
|---|---|---|---|---|---|---|
| News and managers as helpers | +0.1 | +0.2 | +2.5 | +1.0 | 13 better | yes |
| In SPY's split: climb only in tech, buybacks elsewhere | +0.6 | +0.3 | +0.5 | +0.2 | 4 better | yes |
| Double bet on the 12-month winner, in the split part | -0.1 | -0.1 | +1.2 | +0.2 | same | lately only |
| Push for the winner's stocks, in the combo | -0.8 | -0.3 | +0.8 | +0.3 | 2 better | lately only |
| Pull-back after 4 quarters, in the combo | +0.1 | +0.1 | -0.3 | -0.1 | 1 worse | no difference |
| Half the money in SPY's split | -2.6 | -0.6 | -2.6 | -0.1 | 7 better | a trade: calmer for less |

| Points a year over SPY | 2012-18 | 2019-26 | All | Score | Ahead in | Worst 12 months |
|---|---|---|---|---|---|---|
| Two-team combo | +6.5 | +7.7 | +7.1 | 2.4 | 12 of 15 | -31 |
| **Third account's rules** (combo + news + managers) | +5.8 | +10.4 | +8.2 | 3.3 | 14 | -13 |
| Third account's rules + push for the winner | +5.1 | +11.7 | +8.5 | 3.5 | 13 | -15 |
| 3/4 third account's rules, 1/4 split with the bet | +4.4 | +9.4 | +7.0 | 3.3 | 13 | -11 |
| 1/2 and 1/2 | +3.1 | +8.3 | +5.8 | 3.2 | 13 | **-9** |

- Best mix of 2012-18 (managers, pull-back): 61st of 160 in 2019-26, still +11.1 (2.6). The order of the mixes in the two halves agrees by 0.5.
- The push beats 40 random "winners" in 2019-26 (+11.7, best 5% +10.2) and loses to most of them in 2012-18 (+5.1, middle +5.4). The pull-back is no better than with random ones.
- At 0.4% a trade: third account's rules +7.2 (2.9), with a quarter in the split +6.1 (2.9).

### 50 years instead of 15 (`gather/osap.py`, `sixty_years.py`, `more_teams.py`, Dec 28, 2026, 10:45pm)

**New data:** monthly returns of the best tenth of US stocks by 179 published signals, 1926 to 2025, big companies counting most. Open Source Asset Pricing, Andrew Y. Chen and Tom Zimmermann (2022), "Open Source Cross-Sectional Asset Pricing", Critical Finance Review 11(2), 207-264, licence CC BY 4.0 (`data/long/osap_vw.csv.xz`: only tenths 1, 9 and 10 kept, reshaped, rounded). Measured against the S&P 500 with dividends, before trading costs. Plans saved before the runs.

**1. Our two teams were ahead in all three stretches nobody had looked at.** Points a year over the S&P 500 (edge / swing):

| | 1976-89 | 1990-99 | 2000-11 | 2012-25 | All 50 years | Score | Worst 12 months |
|---|---|---|---|---|---|---|---|
| climb + research | +4.4 (0.41) | +9.8 (0.51) | +6.8 (0.33) | +3.3 (0.18) | +5.7 (0.33) | 2.3 | -42 |
| **+ shares** (companies shrinking their number of shares) | +5.1 (0.63) | +6.5 (0.52) | +7.2 (0.54) | +2.9 (0.23) | +5.3 (**0.45**) | **3.2** | -27 |
| + shares + profit | +4.0 (0.60) | +6.2 (0.63) | +6.4 (0.65) | +2.9 (0.29) | +4.7 (0.52) | 3.7 | -18 |
| + shares + profit + cheap | +4.2 (0.72) | +5.2 (0.63) | +7.2 (0.84) | +2.7 (0.29) | +4.8 (0.59) | 4.2 | -16 |

**So our own account's edge / swing of about 0.6 to 0.85 in 2012-26 is higher than the 0.33 of 50 years: part of it is luck or picking.** The teams there are the same idea, not the same rule (link of the monthly edges with ours: climb 0.72, research 0.43).

**2. Shares is the best third team of the 50 years:** hardly alike with climb (-0.15) or research (0.03). Third team in the search: 22 of 151 signals lifted the pair in 1976-99, 2000-11 and 2012-25, a third of them about fewer shares. It is also the number that held outside tech in `own_etf.py`.

**3. A mix built only from the best of 1976-99 fell apart:** score 6.3 in 1976-89 and 3.0 in 1990-99, still 3.3 in 2000-11, then -1.1 in 2012-25. High scores in the years you choose on mean little, ours included.

**4. In our own account 2012-26, after costs:**

| | 2012-18 | 2019-26 | All | Score | Ahead in | Worst 12 months |
|---|---|---|---|---|---|---|
| climb + research | +6.5 | +7.7 | +7.1 | 2.4 | 12 of 15 | -31 |
| climb + research + shares | +4.8 | +6.1 | +5.5 | 2.2 | 13 | -16 |
| climb + research, news + managers (third account) | +5.8 | +10.4 | +8.2 | 3.3 | 14 | -13 |
| climb + research + shares, news + managers | +4.1 | +7.9 | +6.0 | 2.9 | 13 | -12 |

It did not pass the bar set beforehand (a higher score in both halves here as well): 2012-26 is the one stretch where more teams didn't help, in the 50-year data too the gain was smallest then. Profit and cheap cost a lot in 2012-26.

### Dirty data that held: who asks for H-1B workers (`gather/visas.py`, `who_is_it.py`, `gov_fda.py visas`, `break_visas.py`, Dec 28, 2026, 11pm)

Kaleb's idea: messy data Wall Street overlooks or doesn't quite believe. The Labor Department publishes every company's H-1B filings (public, free, fiscal 2008 to 2026): 40 files, another layout nearly every year, 153,715 spellings of employer names, 60% or more of the workers matched to companies, living and gone. A study (Jiang, Parsons, Sun, Titman, "Undervaluing Skilled Immigrants", 2026) found such companies' stocks did better, which is why it was tried first. Plan saved before the run; known 75 days after a quarter ends.

**First new source to pass the bar set beforehand.** The 30 of the 1,000 biggest companies that ask for the most workers: +4.9 a year over SPY (2012-18) and +6.8 (2019-26), score 3.1, better than 97 of 100 random teams of companies with filings in both halves; as a third team next to the combo better than 98 and 99 of 100. Two of 8 numbers were ahead of the 95 in one half or both; growth in filings was useless (-5 in 2019-26).

**Attacks (list saved before the run):**

| | 2012-18 | 2019-26 | All | Score |
|---|---|---|---|---|
| Most workers | +4.9 | +6.8 | +5.9 | 3.1 |
| Swapped for a company of the same industry and size, 200 times: middle | +1.5 | +1.7 | +1.7 | beats 100% |
| Against each stock's own industry ETF | +2.8 | +2.7 | +2.7 | 1.8 |
| The biggest companies with filings instead | -0.5 | -0.4 | -0.4 | -0.5 |
| Filings 6 / 12 / 24 months later | +4.2 / +2.4 / +2.2 | +7.4 / +6.6 / +7.5 | +5.9 / +4.6 / +5.0 | 2.5 to 3.0 |
| Without its best 1 / 5 / 10 stocks | +3.9 / +3.1 / +1.8 | +5.2 / +4.0 / +2.2 | +4.6 / +3.6 / +2.0 | 2.6 / 2.0 / 1.2 |
| Without tech | +3.1 | +1.3 | +2.2 | 0.7 |
| Without staffing companies | +5.0 | +7.1 | +6.1 | 3.1 |
| Workers for the price, without tech | +3.4 | +6.1 | +4.8 | 1.2 |

Seven start days +5.6 to +6.1; one in five companies left out, 50 times: ahead in both halves every time. Alike with climb 0.12, with research 0.61.

**With the rest (points a year over SPY, score):**

| | 2012-18 | 2019-26 | All | Ahead in | Worst 12 months |
|---|---|---|---|---|---|
| Third account's rules | +5.8 (2.4) | +10.4 (2.9) | +8.2 (3.3) | 14 of 15 | -13 |
| **+ visa team, a third of the money** | +5.5 (2.6) | +9.4 (3.4) | **+7.5 (3.7)** | 13 | **-9** |

The first thing that lifts the score of the third account's rules in both halves (random companies with filings: 2.0 and 2.6).

**Weak spots:** a slow number, more "what kind of company" than news, like fame; half tech; fiscal 2019 was missing at first (see the rerun below); visa rules can change; the study's authors saw the years up to its end too.

**Rerun with fiscal 2019 (Dec 29, 2026, nothing else changed):** it holds. The tables above are the first run; the full one gives:

| | 2012-18 | 2019-26 | All (score) | Ahead in | Worst 12 months |
|---|---|---|---|---|---|
| Most workers | +4.9 | +7.0 | +6.0 (3.2) | 12 of 15 | -16 |
| Against each stock's own industry ETF | +2.8 | +2.5 | +2.6 (1.8) | | |
| Without its best 5 / 10 stocks | +2.4 / +1.6 | +3.9 / +2.8 | +3.2 (1.7) / +2.2 (1.3) | 11 / 10 | -16 / -18 |
| Without tech | +3.1 | +0.9 | +1.9 (0.7) | 9 | -16 |
| Third account's rules + visa team | +5.5 | +9.4 | **+7.5 (3.7)** | 13 of 15 | -10 |

Same-industry-and-size swaps: middle +1.9, beaten 100% of the time. Third account's rules + random companies with filings: score 2.7 (best 5%: 3.2). A little weaker without its best five stocks and without tech than in the first run: it leans on tech.

## Company report profiles (started Dec 29, 2026)
Kaleb's idea: every company gets its own profile, how it talks in good, normal and bad quarters and what came before its turns, with a % return next to every report. One company at a time, from the largest down.

- **The texts:** the SEC's own site turned our requests away, so they come from an open copy of its public daily feed (huggingface.co/datasets/lfqian/sec-edgar-feed; its page names no licence, the filings themselves are public). `gather/release_text.py all 2010 2013` reads some years at a time; everything from 2002 to December 2026 is in `data/long/reports/text_*.csv.xz`. Two other copies only had the cover pages.
- **Who:** the 50 largest companies that file US-style quarterly releases (`data/labels/largest50.csv`). Not possible: Saudi Aramco, Samsung, TSMC, Tencent, ASML, Roche and other foreign ones (other forms or none), SpaceX and Anthropic (too new).
- **The return map:** `report_map.py` -> `data/labels/report_returns.csv`: 4,240 reports with the first reaction, and 1, 3 and 12 months after it, plain and against SPY, plus the run-up before. Gaps still to fix when their turn comes: Netflix, Costco, Berkshire, Tesla, Oracle, Linde.
- **First look at the map:** after a big first rise a stock went on to do about 1 to 2 points better than its own average over 3 months, in both 2002-14 and 2015-26. After a big drop: nothing clear. Descriptive only: these 50 are today's winners, so every return in the map looks rosy, and the averages use the whole history.
- **Apple is done** (`profiles/AAPL.md`, 95 reports read by eye). It never says a quarter was bad: in all 11 quarters with shrinking sales the headline moved to a piece that was doing well. Its four slumps in business showed 1 or 2 reports early, each time through another clue, with many false alarms. Its best and worst reports to own read almost the same. Four clues were written down to test on the other 49; Apple itself doesn't count as proof.
- **Alphabet is done** (`profiles/GOOGL.md`, 89 reports, read without the returns, six guesses saved first). Its headlines say nothing; the one word it uses for the quarter says it all. Five guesses did nothing or didn't last, and the sixth came out backwards: after words weaker than its own last four reports the stock did +17 against SPY in the next year, otherwise +5, in all four eras. Found on the way and about 13 separate cases, so it is a clue to test on the others, not a result. Apple doesn't show it.
- **The other eight of the top ten are done** (`profiles/MSFT, NVDA, AMZN, AVGO, META, TSLA, LLY, BRK .md`). For these the plan was fixed first (`cards.py`), the reports read with the returns hidden, and the cards saved before looking.
- **The ten side by side** (`side_by_side.py` -> `data/labels/clues_by_company.csv`; Apple and Alphabet left out of the totals because the clues came from them):
  - **No clue works for everybody.** "Words weaker than its own last 4", the Alphabet clue: +27 with, +25 without (200 of 520 reports). Against each company's own average the gap is 0.4 points: nothing.
  - **Company by company it does differ** (gap in the next year, with minus without): Meta +15, Nvidia +13, Alphabet +12, Amazon +8, Microsoft +5, Eli Lilly +4, Apple -3, Broadcom -26, Tesla -31. Berkshire never uses a word. Luck alone would spread them this far about 7% of the time, so this is a hint, not proof.
  - Same direction before and after mid 2015: Alphabet, Eli Lilly, Microsoft, Nvidia (weaker words, better year), Broadcom and Tesla (worse year; Tesla rests on two giant leaps). It flipped at Apple, Amazon and Meta.
  - Headline loses its strong word: +35 against +23, but it is mostly Nvidia and only since 2015 (luck: 5%). Forecast means much less growth: +20 against +32 (luck: 12%). The other three: nothing (67 to 81%).
  - Five clues were tried, so one at 5% is close to what luck gives. Found while looking, not planned: reports with no praise at all, +16 against the company's own average (60 reports, luck 11%).
  - Berkshire's own two: the year after big buying of its own stock +5, after it stopped -14, each on 5 reports in a row.
  - Limits: these ten are today's winners, next-year returns overlap from report to report (roughly a dozen separate cases per company, not 90), and the mood was scored by one reader.

## Group movements: do whole areas warn before they fall behind SPY? (Dec 29, 2026, Kaleb's idea)
`sector_moves.py` (plan saved before the run), second look `sector_check.py`. The 1,000 biggest companies of each day, 2012 to 2026, gone ones included, in 11 areas; what is predicted is the area's ETF against SPY.
- **Groups are steadier:** a year later an area is usually 8 points away from SPY, a single stock 19.
- **The main test failed:** all eleven signs together (sales, profits, margins, prices, investment, new shares), the 3 worst areas against the rest: -0.5 over 12 months (luck does as well 66% of the time), -1.0 over 6 months (21%).
- **One of 11 signs looked strong and isn't:** many new shares, -6.7. Real estate and utilities were always among its 3 worst, so it mostly says "those two trailed SPY". With each area's own average taken out: -3.7, and only -1.2 in 2012-18.
- **Alone or all of them:** companies whose sales growth slowed by 5+ points did -2.7 against SPY in the next year when they were alone, -7.1 when most of their area slowed too (2012-18: -3.9 and -8.4; 2019-26: -1.6 and -6.1). The average company: about -4. Same direction in both halves, but not yet checked for luck.
- **Tech by itself** was behind SPY in only 20% of the 12-month stretches, so there are few bad spells to learn from. After its weakest signs it did better (+15), not worse (+6): the same direction as "weaker words" at Google.
- **Next: many more tech reports.** `tech_list.py` -> `data/labels/tech.csv`: the 100 biggest tech companies at the start of every year 2011 to 2026, 246 in all, 100 of them gone since. Texts: `gather/release_text.py tech 2010 2012` and so on -> `data/long/reports/tech_*.csv.xz`.

## Tech by hand, batch 1 (Dec 29, 2026)
Kaleb wants all 246 tech companies read by hand, in batches. Batch 1: Micron, Oracle, AMD, Intel, Cisco, Palantir, IBM, Texas Instruments, Applied Materials, Palo Alto (828 reports). Moods and cards: `tech_cards.py`; pages: `write_pages.py` -> `profiles/`; the comparison of all 20: `side_by_side.py`. With Apple, Microsoft, Nvidia, Alphabet, Broadcom and Meta that makes 16 of the 246.
- **Weaker words, all companies but Apple and Alphabet:** next year +20 with, +19 without (513 of 1,280 reports); luck does better 75% of the time.
- **"Every company its own language" got weaker.** After ten companies the differences between them were rarely luck (6 to 7%); after twenty, luck spreads them that far 40% of the time. Intel (+21), Cisco (+6) and Eli Lilly (+4) point the way Alphabet does, most of batch 1 shows nothing.
- "No praise at all" fell from +16 to +2: that one was luck.
- Only the forecast drop keeps its direction: next year -17 against the company's own average when its forecast means 10+ points less growth (luck 7%).
- **The two-part score** (stock + area) is written down in `two_part_score.md`, to be tested when enough of tech is read.

## Tech by hand, batch 2 (Dec 29, 2026)
Adobe, Qualcomm, Salesforce, HP, EMC, ServiceNow, VMware, ADP, Intuit, Yahoo (576 reports from 2010 on; three were bought since). 26 of the 246 are read. Moods and voice notes were saved before looking at returns.
- **Weaker words, all companies but Apple and Alphabet:** next year +15 with, +14 without (711 of 1,789 reports); luck does better 63% of the time. In these ten alone: +2 with (198 reports), +1 without (311).
- **"Every company its own language":** luck spreads them that far 31% of the time (40% after batch 1, 7% after ten companies). Still nothing to lean on.
- **The forecast drop** keeps its direction but shrank: -11 against the company's own average (-17 before), luck 11%. In the five new companies that give forecasts only ServiceNow showed it (4 reports).
- "No praise at all": +2, luck 58%.
- New tools: `own_promise()` in `tech_cards.py` reads the forecasts of Qualcomm, Intuit, ServiceNow and Adobe (ServiceNow only forecasts subscriptions, scaled up to all sales). `gather/report_prices.py tech` brought the prices of 122 tech companies that still trade; `gone_prices_for_reports.py` builds those of 105 that are gone, from the 17-year lab (good to about a day; a big one-time dividend, like VMware's, is spread over the year).
- **Fixed on the way:** in texts with straight quotes the machine sometimes took the words between two quotes for the quote. It only touched the "trouble mentioned" clue; all tech cards were rebuilt.
- Berkshire: only about 15 scattered releases before 2018 exist in the open copy, so its page stays at 2018 to 2026.

## Tech by hand, batch 3 (Dec 29, 2026)
Dell (before 2013), AppLovin, the old Broadcom, HP Enterprise, Shopify, NetApp, Cognizant, Block, Activision, Zoom (380 reports). 36 of the 246 are read. Moods, forecasts and voice notes were saved before looking at returns.
- **Weaker words, all companies but Apple and Alphabet:** next year +13 with, +14 without (850 of 2,100 reports); luck does better 82% of the time. "Every company its own language": luck spreads them that far 35% of the time.
- **The forecast drop** still holds: -12 against the company's own average (150 of 1,063 reports), luck 8%. Nearly all of it is since 2015 (-18; before: -1).
- **Computers and storage look different (seen afterwards, NOT proof).** For HP, NetApp, HP Enterprise, EMC and the old Dell, weaker words came before bad years: -9 with (81 reports), +5 without (106); ahead of SPY 27% against 56% of the time. For Alphabet, Intel, Adobe and Intuit it is the other way around. The group was chosen after looking, so it needs companies not read yet.
  **Written down before reading them:** Western Digital, SanDisk, Seagate, Pure Storage and the new Dell (those that are in `tech.csv`) should also do worse after weaker words than after normal ones.
- Shopify has only 8 reports here (a foreign company until 2025). HP Enterprise misses November 2017. Block's sales jump with bitcoin, so its sales growth says little.
- `own_promise()` now also reads the forecasts of NetApp, Cognizant, old Broadcom, AppLovin, Activision and Zoom.

## Tech by hand, batch 4 (Dec 29, 2026)
Western Digital, SanDisk, Seagate, Pure Storage, Dell Technologies (first, to test the guess above), Analog Devices, LinkedIn, Motorola Solutions, Juniper, Amphenol (537 reports). 46 of the 243 are read. Moods, forecasts and voice notes were saved before looking at returns.
- **The guess about computers and storage did not hold (`storage_guess.py`).** For the five new ones the gap after weaker words was -5.5 points against their own average (100 of 204 reports), and luck gives that 40% of the time. Before mid 2015 it was there again (-17.5), since then not at all (+2). So: not a rule to use.
- **Weaker words, all companies but Apple and Alphabet:** next year +13 with, +14 without (1,038 of 2,557 reports), luck 68%. "Every company its own language": luck 42%.
- **The forecast drop faded.** With the new companies the gap is -3.5 points (204 of 1,397 reports), luck 56%; it was -12 after batch 3. It was the last of the clues that still pointed somewhere.
- **Taken together: after 46 tech companies no clue from the words says anything useful about the next year of a single stock.** What does hold is the call on the next earnings report, below.
- The list went from 246 to 243: Vocus, Skillsoft and Micropac are tiny companies whose share count the lab had misread as huge. They could also have slipped into the lab's 1,000 biggest in those years (2012, 2017, 2025); to be fixed there.
- The buckets inside tech, and the businesses inside one company (Google's ads next to its cloud), are written down in `two_part_score.md`. Kaleb's idea, not started.

## Tech by hand, batch 5 (Dec 29, 2026)
TE Connectivity, Workday, Snowflake, Arista, KLA, Snap, Electronic Arts, Xerox, Autodesk, Cerner (559 reports). 56 of the 243 are read. Moods, forecasts and voice notes were saved before looking at returns.
- **Weaker words, all companies but Apple and Alphabet:** next year +12 with, +13 without (1,252 of 3,046 reports), luck 75%. "Every company its own language": luck 44%. Forecast drop: -3 (267 of 1,795 reports), luck 52%. "No praise": -1, luck 76%. Nothing in the words helps with the next year of one stock.
- **The earnings call held for the third time in a row** on companies it had not seen, a little weaker: 60%, and 69% when it is surest (table below).
- Prices: TE Connectivity, Xerox, Marvell and Viavi (JDSU) still trade, but the lab loses them when their share number changes. `gather/report_prices.py more ...` fetched them -> `data/long/reports/prices_more.csv.xz`.
- Holes: Xerox 2019 to 2023 sales were looked up by eye (its new holding company has another SEC number). Snap stopped giving a dollar forecast in most releases after 2022. EA had left the market by the end (last report May 2026).

## Tech by hand, batch 6 (Dec 29, 2026)
Red Hat, Synopsys, Altera, Cadence, Gen Digital (Norton, once Symantec), CrowdStrike, Citrix, NXP, Marvell, Twitter (473 reports). 66 of the 243 are read. Moods, forecasts and voice notes were saved before looking at returns.
- **Weaker words, all companies but Apple and Alphabet:** next year +11 with, +12 without (1,404 of 3,453 reports), luck 54%. "Every company its own language": luck 44%. Forecast drop: -2.5 (329 of 1,855 reports), luck 54%. "No praise": -1, luck 74%. Same answer as before: nothing in the words helps with the next year of one stock.
- **The earnings call held for the fourth time in a row** on companies it had not seen: 59%, and 70% when it is surest (table below). But the size of the beat is guessed no better than "the same as usual" in the last two batches.
- **Every company read so far now has a bucket** (`data/labels/tech_buckets.csv`, 11 of them), and the plan for the first bucket test is written in `two_part_score.md`: 2 signals x 4 questions = 8 versions, to be run at about 100 companies, not before.
- **Marvell since June 2021 was read on its own investor site** (it got a new SEC number, and searching the big daily files for its 23 reports ran for about an hour and then failed). Its terms allow reading but not republishing, so only numbers and scores are kept: `data/labels/hand_facts.csv`. **From now on, when a company's reports are missing: its own investor site first, the daily files last.**
- Holes: NXP reported to the SEC as a foreign company until 2019, so it starts in 2020. Red Hat gave too few forecasts in its releases to use. Twitter gave no sales forecast from 2016 to 2018. Corrected by hand: Marvell's sales in 2016 and early 2017 (it sold parts and restated), Red Hat's March 2010.

## Tech by hand, batch 7 (Dec 29, 2026)
CA, Twilio, First Solar, IHS Markit, Veeva, Skyworks, Atlassian, Xilinx, F5, Fortinet (513 reports). 76 of the 243 are read. Moods, forecasts, voice notes and buckets were saved before looking at returns, with one small exception (see Atlassian).
- **Weaker words, all companies but Apple and Alphabet:** next year +10 with, +12 without (1,571 of 3,897 reports), luck 49%. "Every company its own language": luck 36%. Forecast drop: -2.5 (369 of 2,152 reports), luck 51%. "No praise": -1, luck 75%. Still nothing in the words for the next year of one stock.
- **The earnings call held for the fifth time in a row** on companies it had not seen: 62%, and 70% when it is surest (table below). This time it also guessed the size a little better than "the same as usual" (off by 1.7 against 1.8).
- **Atlassian from October 2016 to August 2022 was read outside our copy** (24 reports; it reported to the SEC as a foreign company then): its own files, Business Wire and GlobeNewswire. The January 2019 forecast comes from a news article, and the mood of October 2018 and October 2019 from the first words of the call. Only numbers and scores are kept (`data/labels/hand_facts.csv`). Its first three reports as a listed company (February to July 2016) are missing. While searching, news lines showed how the stock moved that day for three reports (October 2017, April and October 2019), so those three moods were not fully blind; they follow the wording.
- Holes: IHS Markit starts with the merger of 2016. CA, IHS Markit and First Solar only forecast whole years, so their beats can't be measured. Fortinet puts forecasts in its release only since 2018. Veeva's March 2016 report is missing. Skyworks also warned on March 4, 2020, which is not in our copy.

## Tech by hand, batches 8 and 9 (Dec 29, 2026)
Batch 8: Linear Technology, Microchip, Cloudflare, Teradata, Vertiv, DocuSign, Verisk, The Trade Desk, Verisign, Pinterest (463 reports). Batch 9: Rackspace, BMC, Datadog, Enphase, Splunk, Tripadvisor, Maxim, Roblox, CSC, Nuance (386 reports). **100 companies are read now, 96 of them tech, out of 243 on the tech list.** Moods, forecasts and buckets were saved before looking at returns; the voice notes were written after.
- **Words still say nothing about a stock's next year:** +10 with weaker words, +12 without (1,852 of 4,607 reports; all companies but Apple and Alphabet), luck 56%. "Every company its own language": luck 35%. Forecast drop: -3.7 (452 of 2,955 reports), luck 33%. "No praise": +1, luck 78%.
- **The earnings call held again, twice** (65% and 66%; 77% and 78% when it is surest, table below).
- An early note with the results counts as the news day, good or bad (Microchip 10 times, Nuance 7, Vertiv, Teradata and Splunk once). The full report weeks later is then skipped, and so is the forecast in it.
- Holes: Linear's October 2016 and Microchip's January 2010 reports are missing. No usable sales forecast for the quarter in the releases of Teradata, Verisk, Verisign, Rackspace, BMC, Tripadvisor, Roblox, CSC and Nuance. Enphase has no quote on the quarter since 2018, so its words are all zero. Pinterest forecast in rough percents until 2023. Microchip's 2012 to 2019 sales are the adjusted ones its forecasts were about.

## New combos: visas, contracts, report numbers (Dec 29, 2026, 2:30pm, Kaleb's idea)
`new_combos.py` (plan saved before any run), `break_combos.py` (attacks saved before running), `combo_visa_contracts.py` (looked at AFTER the results). 509 versions in all: 59 inside the hand-read tech companies, 450 mixes of six blocks (climb, research, visas, shares, developers talking, contracts) with three kinds of help.

**What came out: a second list that is hardly like the third account.** One list of 30 stocks: the average rank of H-1B workers asked for and government contracts, with news, managers and the report mix (last beat, growth speeding up, what the forecast asks for) as helpers. Points a year over SPY (score):

| | 2012-18 | 2019-26 | All | Ahead in | Worst 12 months |
|---|---|---|---|---|---|
| Third account's rules | +5.8 (2.4) | +10.4 (2.9) | +8.2 (3.3) | 14 of 15 | -13 |
| Third account's rules + visa team (idea A) | +5.5 (2.6) | +9.4 (3.3) | +7.5 (3.7) | 13 | -10 |
| Visa and contract list alone | +4.8 (2.5) | +9.8 (5.2) | +7.4 (4.6) | 13 | -7 |
| the same without the report numbers | +2.6 (1.7) | +6.3 (3.8) | +4.5 (3.1) | 13 | -10 |
| **Half third account's rules, half this list** | +5.3 (2.8) | +10.3 (4.2) | **+7.9 (4.5)** | 13 | **-6** |
| the same without the report numbers | +4.2 (2.4) | +8.5 (3.9) | +6.4 (3.9) | 13 | -8 |

- **By the bar set beforehand nothing passed:** none of 450 mixes beat the third account's rules in both halves by points AND score. This one wins on score and calm, not on points.
- **Luck:** 30 times the whole search with made-up numbers in place of visas, shares, talk and contracts: best score 3.4 as a rule, 4.2 at most (this list: 4.6). Visas and contracts of another company of the same industry and size: +3.9 (2.3), beaten 100 of 100.
- **The report numbers help here:** with those of another read company +5.7 (3.7), beaten 100 of 100 by points and 98 by score. The first version let hindsight in, because the read companies are the biggest of 16 years; in the table the reports only decide WHICH read company gets a place, not how many. On climb and research they did not help (+7.6, 3.1).
- **Weak spots of the half and half:** picked after seeing 450 results, so expect less. Without its best 5 stocks +5.5 (3.3), without the best 10 +4.8 (2.9). Without tech +1.7 (0.6), and nothing since 2019. At 0.4% a trade +7.1 (4.1). Without the 20 biggest +7.5 (3.8). With numbers a year old the list alone still makes +6.5 (3.9): it says what kind of company this is, it is not news.
- **Contracts alone failed the same day** (see `gov_fda.py`); they only did something together with visas.
- The best of 2012-18 (climb + visas + talk + contracts in one list, +10.4 there) made +5.3 later: place 164 of 450. The best of 2019-26 was this list: place 191 in 2012-18.
- What each block added on average (score, 2012-18 / 2019-26, side by side): research +0.5 / +0.4, visas +0.4 / +0.7, talk +0.7 / +0.5, shares and contracts nothing. Four teams (climb, research, visas, talk) +7.4, score 4.0, worst -10.

**Inside the hand-read tech companies** (10 stocks out of about 67; random tens of them already make +6.6, that is the hindsight): last beat + climb +15.9 and +22.8 a year, ahead of 100 and 99 of 100 random tens, score 4.4. But climb alone does +17.4 and +19.5, so it missed the rule (better than both its halves in both spans); 0 of 45 pairs passed. Without its best 10 stocks +4.8, and at worst 35 points behind SPY in 12 months. Too wild and too much hindsight to use as it is.

## K7 on 2000 to 2012: is it just recent tech? (Dec 29, 2026, 10:15pm, Kaleb's question)

`old_years.py old | new` (plan `old_years_plan.md`, pushed before any run), `old_reports.py`, `trend_rider/oldpx.py`, `k7_against_funds.py`. News, managers, developers' talk and company numbers don't exist for those years, so this is **K7 small** (see the plan), and the same K7 small on 2012 to 2026 next to it. 3,565 old results releases of 118 tech companies were read (sales within 2% of the known number in 96% before 2009, 87% after). A first run on 2012 to 2026 was thrown out: prices were read in the wrong order.

**Answer: partly yes.**

| K7 small, points a year (score, worst 12 months) | Against SPY | Same machine with random ranks | Lead over random | Beats random (points, score) |
|---|---|---|---|---|
| Feb 2001 to 2002, crash | +4.2 (0.6, -2) | +1.2 | +3.1 | 82%, 98% |
| 2003 to 2007 | **+12.9** (2.3, -20) | +5.5 | **+7.5** | 100%, 98% |
| 2008 to Feb 2009, crash | **-10.1** (-1.7, -30) | -5.4 | -4.7 | 2%, 68% |
| Mar 2009 to 2012 | +2.5 (0.3, -29) | +6.5 | -4.0 | 0%, 10% |
| **Feb 2001 to 2012** | **+4.3** (1.0, -31) | +2.6 | **+1.7** | **88%, 90%** |
| **2012 to 2026** | **+8.8** (2.8, -24) | +1.9 | **+6.9** | 100%, 100% |

- By the bar set before (better than 90 of 100 in points and score): just missed.
- **Not only a tech bet:** 2001 to 2012 QQQ was 1.3 behind SPY a year and XLK 3.0; K7 small was 5.7 and 7.3 ahead of them, 2.9 ahead of the average tech stock of the list.
- **But the picking inside tech did nothing then:** recipe +1.0 and votes +1.4 a year against +1.4 for the average tech stock. Climb +7.4 (average stock of the list +6.1). They worked in 2003 to 2007 and failed from 2008 to 2012. The best tenth by climb of all US stocks, dead ones included, trailed SPY too from 2008 to 2012.
- **It falls hard:** 66% of the money was gone at worst (SPY 55%), and it was 31 behind SPY in 12 months.
- All of it is flattered: companies that died are mostly missing. Only the comparison with random ranks is fair.
- Only 12 forecast jumps were bought before 2013, so that rule is hardly tested there.

**The real K7 by span:** 2012 to 2018 +9.6 a year, 2019 to 2022 +9.7, **2023 to 2026 +29.6**. Without the last four years +9.6 (score 3.8). Against QQQ +10.0 in all, +6.1 without the last four years; against XLK +8.8 and +5.2.

**So:** the edge is older than the AI boom, but the last four years make the total look far better, and a stretch like 2008 to 2012 can make it useless for five years. Expect about +5 a year rather than +8, and 30 behind in a bad year. (An estimate, not a result.)

## Does K6 sell its big winners too early? (Dec 29, 2026, 9:50pm, Kaleb's question)

`winners.py` (plan in `trend_rider/PLAN.md`, pushed before the run), `winners.csv`; `winners_check.py` was written after the results. 8 versions, each with and without the "4.5 times" rule of the section below.

**First: why that rule was not kept, and that this was too strict (Kaleb).** It is better on all three totals. The miss (score 2012-18, 0.07 lower) is noise: drawn again from its own quarters between -0.26 and +0.13. Over all years its score is better in 89% of the draws, its points in 71%. New bar, set before this run: better score and worst 12 months over all years, no half clearly worse (0.15 in score, 1 point), better than 90 of 100 random versions.

**1. No, it does not sell too early.**
- After the sale of a big winner (sold 25+ ahead of SPY) the recipe's stocks did -3 (2012-18) and +2 (2019-26) in 3 months, what was bought in their place +3 and +5. Votes: -2 and +7 against +1 and +13. After a year it is mixed (recipe 2019-26: sold ones +14, new ones +3).
- Of the whole climb of a big winner 32% came before we bought, 54% while held, 14% after the sale (recipe; votes the same).
- Keeping them longer (best 40 or 60, or while above the 200-day line, all or only the big winners) gives +12.6 to +13.0, 4.8: a little worse.

**2. But it trims them.** Every month all ten stocks were set back to equal money, so each winner was cut again and again. Now: stakes run, new stocks share what sales bring, no stock over 25% of its ten.

| Against SPY 2012 to 2026 | Points | Score (2012-18 / 2019-26) | Worst 12 months | Deepest fall |
|---|---|---|---|---|
| K6 as it is | +13.1 | 4.9 (3.6 / 3.5) | 10 behind | 14 |
| + "4.5 times" rule | +13.4 | 5.0 (3.5 / 3.7) | 8 behind | 13 |
| + no trimming, 25% at most | +14.2 | 5.0 (3.9 / 3.6) | 9 behind | 15 |
| **+ both** | **+14.4** | **5.2** (3.8 / 3.9) | **8 behind** | 14 |

- **Passes.** The same uneven stakes dealt to other stocks of the ten, 40 times: beaten in 100% (points), 98% (score), 100% (worst 12 months); on top of the rule 100%, 100%, 55%. Limits of 15, 20 and 35% give +13.7 to +14.1, on top of the rule +14.0 to +14.3.
- Both changes against K6 as it is: points better in 99% of draws from its own quarters, score in 94%.
- **It lives from big winners.** Without its 3 or 5 best stocks (Nvidia, Micron, Broadcom, Meta, Western Digital) no trimming still adds 0.3 to 0.6 points, without the 10 best nothing (-0.1 to -0.3).
- One stock is usually 8% of all money at most, once 14% (Nvidia, August 2017), before the forecast jumps. Deepest loss of money unchanged: -31% (SPY -34%). Ahead in 14 of 15 years.
- Careful: chosen after many tries on the same years. On new days expect about +8, as before.
- **Official since Dec 29, 2026, 9:45pm (Kaleb): K6 with both changes is K7.** Rules in `../WHERE_WE_ARE.md`, equation in `../K7_FORMULA.md`, `k7_today.py` makes `k7_holdings.csv` and `k7_curves.csv.xz`.

## The trend rider, and why big losers come up (Dec 29, 2026, 9:30pm, Kaleb's questions)

Kaleb: a list of about 84 big trends since 1998 (`past_scripts/hist/waves2.py`). Can a system spot them while they happen and ride a part of each? Then: why did big losers come up, and does K6 learn from it? Plans written before every round: `trend_rider/PLAN.md`. The first four rounds were run before they could be pushed; round 5 and 6 were pushed first. 318 versions, then 8 for K6. No rule knew a name of the list.

**1. Spotting: early enough, but far too many false alarms** (`trend_rider/`, rounds 1 to 3)
- Groups found by the stocks themselves (a stock and the 5 that move most like it). By eye they are real: memory chips, crypto miners, quantum, cybersecurity, shale.
- Of 58 trends since 2012 it raised the alarm in 38, in the middle 6 to 7 months after the low. 30 of the 38 still had 100% or more to go.
- But 11,263 alarms in all. A year later about 40% were ahead of SPY; about 1 in 40 was at some point 100% ahead.
- Buying the groups: 2 of 108 versions beat SPY in both halves (bad selling rule: dull groups were kept for years), then 2 of 192 with better selling. Average behind SPY.
- 23 clues of all our data on the day of the alarm (climb, sales, profit, news, managers, insiders, research and so on), alone and together: no useful difference between booms and duds on unseen years. The best tenth of a learner did no better than all alarms.

**2. Riding the strongest single stocks: works, wild** (round 4, 18 versions). Asking for a climbing group around the stock made it worse.

| 10 best climbing tech stocks of the 1,000 biggest, kept while in the best 30, monthly | |
|---|---|
| Against SPY 2012-18 / 2019-26 / all | +10.7 / +13.3 / +12.1 a year, ahead in 12 of 15 years |
| Score | 1.2 |
| Deepest fall | -64%, at worst about 55% behind SPY in 12 months |
| Trends of the list ridden (3% of the money or more for 2 months) | 24 of 58 |

- 27% of its money was in trends of the list while they climbed. That made 431 of its 454 points (hindsight: "while they climbed" is known only later). The other 73% made next to nothing.
- 2001 to 2012, another price set, never looked at before: 10 best climbers of all stocks +18.6% a year, the average stock of that set +12.6%, SPY +3.2%. Survivors are over-represented there, so only the gap of 6 counts. (That set has made-up practice stocks called ML4T-..., take them out.)

**3. Why big losers come up** (`losers.py`, `losers2.py`: 377 stays, 36 lost 25+ against SPY, 55 won 25+)
- **55% of them lost it in one bad day.** About a third of those were report days. None of our numbers warned of it.
- **Selling after the bad day doesn't help:** 63 days later such stocks were +1.6 against SPY, in both halves. The same after falling 15 to 30% below their high. Report days as a whole made money.
- **Winners and losers look alike when bought:** fast, wild, far above their average. Leaving those out loses both.
- **One thing was different: old climbs.** Over a year above the 200-day line when bought, -3.5 / +0.6 a stay (younger ones +1 to +18). 4.5 times SPY or more over 3 years: -13.5 / +0.1, and 28 to 29% became big losers (others 0 to 15%).
- They come in bunches: 2021 most of all.

**4. K6 without old climbs** (`no_old.py`, `no_old.csv`; 8 versions)

| Against SPY 2012 to 2026 | Points | Score (2012-18 / 2019-26) | Worst 12 months |
|---|---|---|---|
| K6 as it is | +13.1 | 4.9 (3.6 / 3.5) | 10 behind |
| **Never buy a stock that did 4.5 times SPY over 3 years** (recipe, votes, climbing team) | +13.4 | 5.0 (3.5 / 3.7) | 8 behind |
| the same, only recipe and votes | +13.3 | 5.0 (3.6 / 3.6) | 9 behind |
| Never buy after more than a year above the 200-day line | +12.8 | 4.7 (3.7 / 3.3) | 11 behind |

- **Not kept by the rule set before:** it had to be better in score and worst 12 months in both halves; the score of 2012-18 is a hair lower. All 8 missed.
- **But worth watching:** as many stocks banned at random, 40 times: ours is better in 98% (points) and 100% (score, worst 12 months). 100, 125 and 200 points give +12.9 to +13.4, 4.9 to 5.1, 8 to 9 behind.
- Such stocks were 5% of the recipe's buys and 19% of its big losers, 6% and 33% in the votes, 8% and 24% in the climbing team (Super Micro 2024, SanDisk 2026, Enphase 2020 and 2021). It also skips winners: Broadcom 2020 (+337), Palantir 2025 (+58). So little is left over.
- **Losers are not K6's problem.** Recipe: about 16 big losers cost 586, 32 big winners brought 3,236.
- On Nov 24, 2026 the rule would block new buys of Micron, Western Digital, SanDisk and Palantir.

## Forecast jumps outside tech (Dec 29, 2026, 8:10pm)

Hope: a company that suddenly forecasts far more sales is a winner outside tech too. Test planned and saved before the texts were in, run once (`jumps_other.py`, `jumps_other.csv`).

- **Read:** 9,026 results releases of 228 companies, 2011 to 2026 (health, industry, everyday goods, shopping; everybody who was among the 100 biggest outside tech on any day since 2012). 3,928 with a sales forecast the script can read (`../data/labels/other_forecasts.csv`), mostly for the full year. By eye about three in four of the jumps are real. Only the four busy stretches of each year are in: companies that report in other weeks (Nike, Costco, FedEx, Accenture) are mostly missing.
- **Cases:** 136 jumps after takeovers are out, 89 of them apart enough to be bought. Many are rebounds in 2021 from a bad 2020.

| Next 6 months against SPY (against the average of the 100) | 2012-18 | 2019-26 |
|---|---|---|
| Year's growth 10 points above last year's (53 cases) | +4.9 (+5.7) | -3.1 (-1.0) |
| Forecast for the same year raised by 5% or more (48) | +0.2 (+0.8) | -5.2 (-3.2) |
| Any jump (89) | -0.2 (+0.6) | -5.0 (-2.7) |

- **Not a find.** No kind is ahead in both halves, crossing with clues doesn't help, random companies of the same list do about as well (the lead beats 72%, 30% and 19% of 100 random draws for the three best mixes).
- On top of K6 the first kind gives a smoother ride (+12.4, score 5.4, 9 behind, for +13.1, 4.9, 10), but random big companies outside tech on the same days nearly do the same. That is spreading, not the signal. Not added.
- With real sales and margins of all 1,000 companies (section above) it was the same: **jumps work in tech and not outside.** A likely reason: outside tech a jump is more often a rebound, a takeover or a one-off (vaccines) than a new wave that goes on for years.

## Everything in one pot: 803,812 mixes (Dec 29, 2026, 9:20pm, Kaleb: "any other combo of all the ideas we've tried?")

`everything.py`, plan saved before the run. 25 pieces (all our teams, with and without brakes, and the area rules), every set of 1 to 6 with equal money, with 4 things on top (nothing, forecast jumps, the same run longer, sales jumps with the group). List of the 500 best: `everything_best.csv`.

- **280 of 803,812 (0.03%) beat K6 in points and score in both halves**, 131 of them with no deeper worst year. That is with all years known. The best: about +11 to +13, score 5.1 to 5.3 (K6: +13.1, 4.9). Pieces that come back: third account, developers' talk, news, recipe, banks.
- **Could we have found them in advance? No.** A mix's score in 2012-18 says nothing about its score in 2019-26 (correlation -0.03). The 20 best of 2012-18 made +7.1, score 2.0 later, worse than the average of all mixes (+10.3, 2.4) and K6 (+16.8, 3.5).
- **Walking forward:** every January from 2016 the 20 best mixes of all years before, for the next year: +8.1 a year. The average of ALL mixes: +8.0. K6: +11.9 (but K6 was found with these years known). Picking the best combo by its past is worth nothing.
- **So what to expect:** the usual mix of our pieces made +8.8, score 3.5, 12 behind. New days will more likely look like +8 than like +13, and even the pieces were found with these years known.
- **The pieces are the value, not the mixing.** More can only come from new information, not from new combos of the same.

## Five fixes for K6 (Dec 29, 2026, 8:50pm, Kaleb: "lets try all 5")

`five_fixes.py`, plan saved before the run; one version each, all 32 mixes, luck, neighbors. Base: K6, no new jumps while hot (+13.1, 4.9, 10 behind, deepest fall 14; deepest loss of money -31%, SPY -34%).

| Fix | Points | Score (2012-18 / 2019-26) | Worst 12 months | Verdict |
|---|---|---|---|---|
| none | +13.1 | 4.9 (3.6 / 3.5) | 10 | |
| 1 tech trailing SPY: recipe and votes money to the third account | +12.1 | 4.4 (3.7 / 3.1) | 12 | no |
| 2 half in cash while SPY is below its 200-day average | +9.8 | 4.1 (3.1 / 2.4) | 12 | no |
| 3 votes may not hold the recipe's ten | +12.0 | 4.3 (2.8 / 3.5) | 9 | no |
| 4 jumps: sold 15 behind, kept past 6 months while climbing | +13.0 | 5.0 (3.6 / 3.6) | 9 | passes by a hair, no real gain |
| 5 10% when a third of the industry confirms | +12.7 | 4.7 (3.6 / 3.3) | 12 | no |

- No mix of the five beats fix 4 alone. All five together: +8.1, 3.3. Best of 2012-18 (1+4+5) made 3.1 in 2019-26, less than the base (3.5).
- **1:** softens 2022 (-22% for -26%) but comes too late and too often: it was on 31% of the time. The same switch on other dates did as well.
- **2:** the deepest loss of money shrinks from -31% to -25%, for 3.3 points a year. Markets turn up while it is still in cash. All in cash: +6.4, 2.5.
- **3:** the overlap is not a flaw. Where both agree are the best picks; banning ten random stocks costs nothing (4.9), banning the shared ones does (4.3).
- **4:** all of it comes from letting winners run; the early sale adds nothing (never cut: 5.0). Better than 84% of dealt holding times: could be luck. The deepest fall gets deeper (18 for 14).
- **5:** only 18 of 66 jumps had the group behind them; doubling 18 others did as well (54%). 15% gives 5.0, 7.5% gives 4.7, a quarter of the industry 4.6: noise.
- **So: K6 stays as it is.** With today's ingredients it can hardly be tuned further. The weak spot (falls together with the market) is what being fully in stocks costs.

## Report card of K6: good at, bad at (Dec 29, 2026, 8:15pm, Kaleb's question)

`report_card_k6.py`, only looking. K6 with no new jumps while hot: +13.1, 4.9, 10 behind. Lead over SPY a quarter: +2.9, ahead in 78%.

- **Good:** rising markets (SPY up 6% or more in the quarter: +4.9, ahead 86%), tech ahead of SPY by 2 or more (+5.0, ahead 91%). Big winners: jumps that work make +42 on average, the others lose 12; ten stocks make 64% of the lead of the rest (Nvidia, Micron, Palantir, AMD, AppLovin first), only 45% of all stocks help.
- **Bad:** tech 2 or more behind SPY (-0.5, ahead 55%). No shelter in falls: late 2018 -24% (SPY -19%), 2022 -26% (-24%), spring 2025 -26% (-19%), summer 2026 -16% (-3%). In 2022 the third account lost 15%, recipe and votes 33 to 36%. Up to 584 trading days below an old high against SPY.
- **Why:** 62% tech; recipe and votes are largely one bet (alike 0.73, 6 of 10 stocks the same). When the recipe is hot its ten stocks make +0.2 against SPY in the next month (otherwise +1.0), the waiting room +0.8 (otherwise -0.2): the brake does its job.
- **Ideas, not tested:** tech trailing SPY moves recipe and vote money to the third account | cash (short government bonds) as a waiting room when the whole market falls; so far every waiting room was stocks | votes that may not hold what the recipe holds | jumps: sell losers early, keep winners past 6 months | 10% in place of 5% when a third of the industry confirms.

## Margin jumps, and waiting for the whole group (Dec 29, 2026, 7:30pm, Kaleb's idea)

Kaleb: add big jumps of the profit margin (18% to 50%) to forecasts and real sales, and wait until a chunk of the sector (memory, chips, software) shows it instead of buying the first signal.

### Corrections first
Two mistakes were found because the first run looked odd (Nvidia "outside tech", Micron's forecasts missing). That run was thrown out.
1. **Cut industry codes.** Several scripts of today used 2 digits of the SIC code where 4 were meant, so every company fell into one big area. Fixed and run again: `neighbors.py`, `autopsy.py`, `autopsy2.py`, `fresh_combos.py`, `two_scores.py`. No conclusion changed (many of one industry is still no repeating problem; one rule for everything outside tech still doesn't help, +9.2 / 4.2 against +9.8 / 4.5; real neighbors still beat 40 of 40 random ones of their own area in tech).
2. **The script couldn't read some forecasts** (amounts with "plus or minus", tables with low, mid, high; Micron, NXP, Motorola, part of Qualcomm). Now 2,157 of 2,678 of the forecasts read by hand come out the same (before about 1,940). Snowflake and others that only forecast a part of their sales are still missing.
   - Good: the recipe by script goes from +9.5 / 3.3 to **+10.1 / 3.5**.
   - **Bad: K6 (K5 + forecast jumps at good companies) shrinks from score 5.3 and 10 behind to +12.4, 4.8, 13 behind, deepest fall 24.** It now has 78 cases, among them bad ones it had missed; 53% ahead of SPY. K5 stays +10.4, 4.8, 12 behind. The table in "Sales jumps crossed with everything" is from before the fix.

### Results (`margins.py`, plan saved before; all 1,000 companies, numbers of the SEC; lead over the average company of the same place, next 6 months, 2012-18 / 2019-26)

| In tech | No waiting | A third of its industry too |
|---|---|---|
| Sales jump | +4.5 / +4.4 | **+9.5 / +9.4** |
| Margin up 5 points or more | -1.0 / +3.7 | +0.2 / +6.4 |
| Margin up 15 points or more | +0.3 / +15.6 | too few |
| Sales and margin | +5.1 / +8.0 | too few |
| Forecast jump | +2.0 / +16.8 | too few |

- **Margin jumps:** alone no rule. Big ones (15 points) did very well in 2019-26 (+15.6) and nothing in 2012-18 (+0.3). Next to a sales jump the margin helps a little (+4.5 / +4.4 becomes +5.1 / +8.0). Outside tech nothing.
- **Margin forecasts (`margin_forecast.py`):** 49 tech companies give one. Micron: 41% (June 2025), 67% (December), 81%, 86%. Jumps of 5 points or more: 32 in all years, 8 of them Micron. Too few to test.
- **Waiting for the group, in tech: better in 9 of 9 mixes in both halves** (+2.7, +3.5), when the group is the companies with the same 3 SIC digits. A company alone with its jump is the weak case. For memory the group signal came on May 29 (Micron) and June 3, 2025 (Western Digital, Seagate), before the big run.
- But not proven (`group_final.py`): a fifth or a quarter of the industry instead of a third gives less in 2012-18 (+2.6, +4.0), two fifths too (+2.7). In 2019-26 it is clean: any jump +1.6 below a third, +6.9 at a fifth, +11.3 at a third, +12.8 at a half. Dealt to other industries, 3% are as good in both halves.
- **Outside tech waiting hurts** (2012-18: -1.7 to -8.2, never better in both halves). There, when everybody shows it, it is late in the cycle (oil, metals). And no jump outside tech beats its own area: the hoped for second winner is not here.
- **In the plate:** none of the 204 mixes makes K6 clearly better. Group waiting in place of "good money": +10.7 / 4.7 / 11 behind.
- **What does help K6 is the brake we had: no new jump bought while the recipe's ten stocks are hot.** +13.1, score 4.9, **10 behind, deepest fall 14** (3.6 / 3.5 in the halves; up to May 2026 4.7). In the slightly different version of `jumps_final.py`: +11.7, 5.1, 10 behind, 13. Best so far next to K5, picked with all years known.

## Sales jumps crossed with everything we have (Dec 29, 2026, 6:30pm, Kaleb's idea)

**The numbers of part 4 are from before the forecast reader was fixed: now K6 is +12.4, score 4.8, 13 behind. See the section above.**

Kaleb: "What if they had to hit other metrics as well? ... find where the best of it overlaps with existing stuff." Plans saved before every run. Reports of 240 tech companies, all read by the script. Jump = growth of sales (or the growth its own forecast means) at least 10 points above the growth before, and 15% or more. Takeovers out (assets up more than 60% in a year).

**1. With which clues does a jump work best? (`jumps.py`, 762 mixes of 3 kinds of jump and 22 clues.)** Average lead over the average tech company, next 6 months, 2012-18 / 2019-26:
- sales jump alone +5.9 / +5.5; **with profit going up +9.3 / +11.5**; on the recipe's list +11.9 / +9.0; clues that help in both halves: hot already, profit up, on the recipe's list, above the 200-day line, makes good money.
- forecast jump alone +2.9 / +17.8; helped by: above the 200-day line, ahead of SPY, makes good money.
- Careful: choosing the best PAIR on one half and judging it on the other (+6.3, +2.1) is no better than with results dealt at random. Only the single clues are worth something.

**2. Inside K5 (`jumps2.py`).** Every case gets 5% of the money for a fixed time, at most 6 at once, taken from K5. The first result, sales jump + profit up, looked huge: +15.0, score 5.1.

**3. Breaking it (`jumps_break.py`) found a mistake.** The 240 companies were read because they were among the 100 biggest tech companies at SOME time; one in six cases was still smaller on its day, so it was there only because it grew later (Lumentum 2025, Vertiv and Super Micro 2023). Honest = only companies among the 100 biggest tech that day, bought 5 trading days later: **+12.4, score 4.5, worst 17 behind.** Slow prices were no problem: 1 to 21 days later gives about the same.
- All 44 plates again, honest: more points than K5 in both halves in 41 of 44 (average +11.9), but a better score in both in only 4, and usually a worse worst year (15 behind on average).

**4. The best honest one (`jumps_final.py`): A = a forecast jump at a company that already makes good money (upper half of the 1,000 in operating profit on assets), held 126 trading days.**

| 2012 to 2026 against SPY | Points | Score | 2012-18 / 2019-26 | Worst 12 months | Deepest fall |
|---|---|---|---|---|---|
| K5 | +10.4 | 4.8 | 3.6 / 3.4 | 12 behind | 15 |
| **K5 + A** | **+12.4** | **5.3** | 3.8 / 3.8 | **10 behind** | 19 |
| K5 + B (sales jump on the recipe's list, 252 days) | +12.7 | 4.5 | 3.5 / 3.3 | 12 behind | 15 |
| K5 + A and B, up to 5 cases each | +14.4 | 4.9 | 3.9 / 3.5 | 11 behind | 18 |

- A has 62 cases, 56% ahead of SPY, middle +5.5, average +17.9 in half a year (Dell, Super Micro, Nvidia, Seagate, Teradyne; worst: Dell -41). On average only a tenth of the money is in it.
- **A held in every check:** without its 3 or 5 best cases 5.3, 5.3; without any single year 5.1 to 5.4; bought 1 to 21 days later 5.3; good money cut at 40 or 60% 5.3, 5.3; jump of 15 or 20 points 5.4, 5.1; held 63 or 189 days 5.0, 5.0; 3 or 10% a case 5.2, 5.3. Better than all 100 plates with random companies of the list on the same days. Ahead of SPY in all 15 calendar years.
- Weak spots: picked as the best of 44 with all years known; most cases are from 2019 on, in 2012-18 it adds little (+0.4 a year); K5 under it is flattered too; all tech; the deepest fall is a little deeper than K5's.
- It fits Kaleb's idea: a good company, and then something changes. "Good" alone was worth nothing, the jump alone was risky, together they work.

## Two scores: a good company, and a world turning its way (Dec 29, 2026, 5:45pm, Kaleb's idea)

Plans saved before each run. **Small areas without labels (`neighbors.py`):** each company's 8 neighbors are the ones whose 10-day moves went most alike in the last year, after taking out the market and its big area. (Daily moves didn't work: our free long prices are not fresh every day.) It finds Micron, Western Digital, Seagate; the airlines; the oil companies; and Vertiv, Eaton, nVent, Vistra, Constellation, the AI power boom, across four industries.

**Scores (`two_scores.py`).** Company = good (profit on assets, margin, cash, few new shares) and getting better (profit, margin, sales speeding up, report well taken). Tailwind = the neighbors getting better, climbing, and in the news. Both = the lower of the two.

| Ten tech stocks by, against SPY | 2012-18 | 2019-26 | All, score |
|---|---|---|---|
| good (level) | +0.9 | +4.0 | +2.5, 0.9 |
| **getting better** | +11.1 | +6.1 | **+8.5, 2.3** |
| company (both of these) | -0.3 | +3.0 | +1.4, 0.5 |
| **tailwind** | +3.0 | +14.0 | **+8.6, 2.1** |
| both scores high | +0.4 | +5.5 | +3.1, 1.2 |

- **The idea as a rule: not passed.** Needing both is worse than either "getting better" or "tailwind" alone. Among all 1,000 companies nothing works (-3.2 to +0.3 a year).
- **The neighbors are real:** in tech the tailwind beats 40 of 40 versions with random neighbors in both halves (random: 0.0 a year).
- **Every boom, also the fizzled ones:** 2,885 signals since 2012. It lit up on Western Digital (July 17, 2025, then +497 against SPY in a year), Micron (Aug 12, +528) and Seagate (Aug 15, +422), Nvidia (2016, 2024), Vistra (2023), Palantir (2024). But over all signals the next 12 months were ahead of SPY in only 45% and 39%, no better than any company; doubled as rarely as the rest (1%).
- The other way round: of 217 runs of 2.5 times SPY within a year, 16% were in the top tenth of "getting better" at the start and 17% of the stock's own climb (10% by chance), only 4 to 5% in "good" or "both". **Future giants usually don't look like good companies at the start.**
- **Clusters (`two_scores_more.py`):** signals where 2 or more neighbors lit up within 63 days are no better either (tech 2019-26: middle -6.7, average -0.3). So "three at once" was memory's story, not a rule.
- **As ingredient:** a quarter of the money in any of these teams next to K5, the tailwind as eleventh list in the votes, or as fifth ingredient of the recipe: none beats K5 (+10.4, 4.8) in both halves; best +10.1, 4.7. K5 holds most of what they know already: climb, sales speeding up, profit up and news are among its lists.

## Looking back: could we see memory chips coming? (Dec 29, 2026, 5pm, Kaleb's question)

Kaleb: the best stocks are companies that are great at something, and then the world changes so that it is suddenly worth far more. Can our data show that? `lookback_memory.py`; one case picked because it went up, so it teaches, it proves nothing.

Times SPY since January 2025: Micron 1.4 in June 2025, 2.3 in October, 10.6 at the top in June 2026, 6.1 in November. Western Digital 1.3, 2.8, 10.6, 5.0. Seagate 1.6, 2.6, 8.2, 4.4.

| When | What our data said |
|---|---|
| 2024 to mid 2025 | Business getting better every quarter: place in profit on assets among the 1,000 biggest, Western Digital 8 -> 28 -> 62, Seagate 18 -> 73 -> 92, Micron 7 -> 18 -> 52 (June 2024, December 2024, June 2025). Quiet, nobody in the news |
| June, July 2025 | All three among the strongest against their own 200-day line, together |
| August, September 2025 | Our climb list buys Western Digital, then Micron |
| October 2025 | News about all three far above their usual (96 to 99 of 100) |
| Nov, Dec 2025 | People on Hacker News talk about RAM and DRAM about twice as much. Micron forecasts +132% sales after +57% (Dec 17): from the next day it still did 4.2 times SPY to the top. Kaleb's recipe buys Micron |
| 2026 | Big managers pile in. Other companies' reports complain of memory being short or dear: 2% of them until the end of 2025, 9% at the end of 2026. Too late |

- **What came early: the business getting better, then several companies of one kind climbing together. Late: managers, other companies' complaints. Never: funds (they were cutting), company insiders (they sold).**
- **"Great company" by today's numbers would have missed it:** in 2024 Micron and Western Digital were among the worst tenth in profit on assets and margins. The change counts more than the level.
- **SanDisk was missed for a year:** our list wants a year of prices after a spin-off (Feb 2025), so it came in February 2026, after 11 times SPY.
- **How common is such a take-off?** A company's own forecast of +30% or more, at least 20 points above the growth just reported: 66 times in all read tech reports since 2010, 38 companies (`lookback_takeoffs.csv`). Next 12 months against SPY: ahead in 61%, middle +9, average +33, 7 of 54 more than doubled against it, all from four companies (AMD and Nvidia late 2019, Nvidia three times in 2023, Lumentum May 2025, Credo June 2025). Some are only takeovers (Synopsys, Synnex). The bars were set after looking at Micron, so this is a lead, not a test. The five since June 2026 all fell: late in a boom it does not help.

## Eleven new combos from what we learned (Dec 29, 2026, 4:45pm, Kaleb's idea)

One version each, plan saved before the run (`fresh_combos.py`, `fresh_combos.csv`). Base = K4: half third account's rules, half Kaleb's recipe (reports read by script) with the hot stocks brake. Against SPY 2012 to 2026, points / score / worst 12 months / deepest fall (log points).

| Combo | Result | |
|---|---|---|
| Base (K4) | +9.5 / 4.4 / 12 / 16 | |
| **Votes: a quarter in the ten tech stocks most of our ten lists hold at once** (climb, research, recipe, seven small teams), own brake | **+10.4 / 4.8 / 12 / 15** | **kept**, better in both halves, by script and by hand |
| Brake that slides: nothing at 15 ahead, all at 45 | +9.6 / 4.4 / 11 / 14 | a little smoother, both halves; no better score by hand |
| Every tech team with its own brake (K2) | +9.6 / 4.4 / 12 / 15 | same |
| Fresh reports as fifth ingredient | +9.7 / 4.2 / 12 / 17 | no |
| Brake also in a narrow market | +9.3 / 4.3 / 13 / 16 | no |
| Brake only once it turns | +9.2 / 3.9 / 15 / 21 | no, too late |
| Waiting in one rule for everything outside tech | +8.9 / 4.0 / 12 / 16 | no |
| Waiting in cheap tech (cash, buybacks) | +8.9 / 3.9 / 12 / 16 | no |
| Waiting in cooler stocks of the same list | +8.1 / 3.7 / 14 / 18 | no: when the leaders fall the next in line fall too |
| Cheap tech always | +7.7 / 3.4 / 17 / 20 | no: alone -1.7 a year in 2012-18 |
| Equal risk among the teams | +6.5 / 3.0 / 12 / 17 | no |

**Breaking the votes (`votes_break.py`, plan saved before).**
- Alone with brake +13.8, score 4.5, worst 21 behind. 63% the same stocks as the recipe. Usually 4 of 10 lists agree.
- Held: each of the ten lists left out in turn, score 4.7 to 4.9 every time; every year left out, always better than the base; brake at 20 or 30: 4.7, 4.8; the seven small lists handed to other companies: ours beats all 60 in score.
- **Did not hold: voting by itself is no magic.** Ten random lists out of the kitchen's 4,095: the stocks with the most votes had a better score than simply holding all ten lists in 53% (2012-18) and 7% (2019-26). So the gain comes from THESE lists, which were picked with all years known, or from each list being one different ingredient. That can't be told apart on these years.
- 15 stocks 4.5, 20 stocks 4.3. Without its five best stocks (Nvidia, Micron, AMD, AppLovin, Square) the plate is +8.8, 4.1.
- Votes + sliding brake: +10.2 / 4.6 / 11 / 13. The fair stack (only what helped in 2012-18 goes in: votes, sliding brake, equal risk, braked small teams): 2019-26 +8.7, 2.5, worse than the base (+10.9, 3.2). Piling up more pieces doesn't help.

## Autopsy: where do our strategies break, and what repairs them? (Dec 29, 2026, 4:30pm, Kaleb's idea)

"Do a couple rounds of reviews to see exactly where our strategies have been breaking." `autopsy.py` rebuilds every stock held on every day (day by day alike with the real accounts: 0.997+). New: **recipe by script** = Kaleb's recipe with the first 96 companies' reports read by the script, the way it would really run without anybody reading: +9.5, score 3.3, worst 12 months 21 behind, deepest fall 43 (by hand: +10.7, 3.7, 15, 51; falls in log points, 43 = 35% behind the high).

**Round 1, every fall of 10+ against SPY (39 in 4 strategies).**
- Three stocks make half of a usual fall of the recipe (10 stocks); 4 to 17 in the third account (60 stocks). 70 to 80% of all stocks held lose.
- Only a small part is the tech area. Most is the stocks' own small industry (2014, 2015-16, 2021-22) or the stocks themselves (2012-13, 2024, 2025, 2026).
- Summer 2026: Intel, SanDisk, Western Digital, Seagate and Micron made about 34 of the recipe's 51 points. In May its ten stocks had been 127 points ahead of SPY over 6 months.

**Round 2, 15 warning signs, every stock in every month (`autopsy2.py`, `autopsy_traits.csv`).** In falls against normal months, both halves, all four strategies:
- **Wild stocks** (biggest daily swings): 2 to 4% a month worse in falls, 1.4 to 2.1% better in other months, over all hardly anything (+0.2 to +0.8). Three times as many months of -15% as the calm ones. The most shorted look alike.
- No repeating sign: many stocks of one industry, held long, expensive, just jumped, debt.

**Round 3, the account as a whole.** The third account: no sign works in both halves. The recipe: when its own ten stocks are far ahead of SPY over 6 months (hottest fifth, from about 26 to 29 points), the next 3 months were -0.4 and -0.5 (by script +0.1 and -0.5), otherwise mostly +2 to +5; its worst tenth -10 and -11.

**Round 4, ten repairs, plan saved before (`repair.py`, `repair.csv`).** Against SPY 2012 to 2026, points / score / worst 12 months / deepest fall:

| | Recipe by script | Half and half with the third account | The same, recipe read by hand |
|---|---|---|---|
| as it is | +9.5 / 3.3 / 21 / 43 | +9.0 / 3.9 / 16 / 25 | +9.6 / 4.1 / 14 / 29 |
| **hot stocks brake: half of the recipe's money waits in banks + industry while its ten stocks are 25+ ahead over 6 months** | **+10.6 / 4.0 / 16 / 22** | **+9.5 / 4.4 / 12 / 16** | **+10.2 / 4.7 / 11 / 16** |
| all of it waits | +11.0 / 3.5 / 16 / 22 | +9.8 / 4.4 / 12 / 16 | +10.7 / 4.9 / 11 / 15 |
| smaller stakes in wild stocks | +6.8 / 3.1 / 16 / 35 | +7.7 / 3.7 / 13 / 21 | +8.1 / 4.0 / 11 / 24 |
| 15 stocks instead of 10 | +8.0 / 2.9 / 21 / 33 | +8.3 / 3.5 / 15 / 21 | +8.5 / 3.7 / 15 / 20 |
| brake + 15% always in banks + industry | | +8.6 / 4.2 / 10 / 14 | +9.2 / 4.6 / 9 / 14 |

- **The hot stocks brake is much sturdier than the first brake** (which watched the account's own lead). By the saved rule it is kept for the recipe by script and misses by 0.1 point (worst 12 months 2012-18) by hand; two relatives (waiting in the third account; with calm stakes) are kept for both. Up to May 2026, so without the summer: score 3.0 -> 3.8, but points +12.5 -> +11.7. Moved to other dates it is beaten by the real one in 99 to 100% (points and score).
- Neighbours (`repair_near.py`): at 20 to 30 points the score is better in both halves in about 9 of 10; at 35 and 40 rarely. All 144 have a shallower deepest fall. Two weeks late: the same.
- 300 other tech mixes that had no say: score better in 66% (2012-18), 61% (2019-26), 73% (2019 to May 2026); needed two thirds in both, so a near miss. Deepest fall shallower in 83%.
- **Smaller stakes in wild stocks and more stocks: no.** They cost as much as they save. The wild ones are also the big winners.
- It is on about a third of the time. The last look, Nov 24, 2026: 31 ahead, so on.

## The shock absorber: when do we fall behind, and can we brake? (Dec 29, 2026, 4pm)

Kaleb: "keep trying different combos". Start: our tech mix (half third account's rules, half Kaleb's recipe) has the lead (+9.6) and the score (4.1) of the dream, only the worst 12 months (14 behind) are too deep. Plans saved before every run. In all 756 + 1,440 + 48 versions, so everything here is seen with hindsight.

**When (`when_behind.py`).** Seven big falls against SPY since 2012 (-10 to -29), each after a hot half year (+7 to +34, 16 on average). Banks, utilities, food, health and calm companies led in them. The newest, June 22 to Nov 25, 2026, is the deepest: the mix lost 25% against SPY from its high, the recipe alone 39%, the third account's rules 8%. "Worst 12 months" hides that, because the half year before was so good.

**The brake (`shock.py`, 756 versions).** Best kind: when the mix is more than 10 points ahead of SPY over 126 days, part of its money waits in the bank and industry rules of the hunt. 50%: +11.2, score 4.6, worst 11 behind (without: +9.6, 4.1, 14). Other brakes (big swings, tech stretched, trend cracked, weak market) help in one half only.

**Trying to break it (`shock_break.py`), rule saved before: it passed 2 of 4.**

| Test | Result | |
|---|---|---|
| Each year left out | score better by 0.3 to 0.6 every time. Up to May 2026: +0.6 score, but only +0.4 points a year | held |
| 1,440 neighbours (needed two thirds better) | 20%. Near ones (8 to 12 ahead, 3 to 6 months back, looked at every 2 to 4 weeks) 77%, but that cut was made afterwards | **failed** |
| 300 other tech mixes | 2012-18 better in 45%, 2019 to May 2026 in 79% (needed two thirds in both) | **failed** |
| Climbing stocks 1928 to 2011, never looked at before | after a half year of 10+ ahead, the next half year was -0.6 to -3.7, otherwise +1.4 to +3.7. Score a little better in at least 3 of 4 periods. With research next to it: no clear help | held, small |

So it is a real but small safety belt. It takes off risk; most of the extra points come from the summer of 2026.

**Stacking what held (`shock_stack.py`, 48 versions).** Always a little in banks and industry, plus the brake:

| 2012 to 2026 against SPY | Points | Score | Worst 12 months | Deepest fall from a high |
|---|---|---|---|---|
| Tech mix alone | +9.6 | 4.1 | 14 behind | 29 |
| **15% always in banks + industry, brake 50%** | **+10.0** | **4.4** | **9 behind** | 14 |
| the same up to May 2026 (tech mix then: +11.7, 3.8, 14) | +10.4 | 4.2 | 9 behind | |
| 25% always, brake 75% | +9.6 | 4.0 | 8 behind | 13 |
| K2 (three teams), brake 75% | +13.2 | 4.8 | 11 behind | 15 |

- 25% always, brake 75% was ahead of SPY in every one of the 15 calendar years (closest: 2015, +1). Random bank and industry teams in its place: +6.4, 3.1, 9 behind.
- Fairer: chosen on 2012-18 only, then 2019-26: +11.6, 2.8, 11 behind. Chosen on 2019-26, then 2012-18: +9.1, 3.4, 11 behind. So expect worst years of 11 rather than 9, and less if the recipe itself was lucky (see the 144 companies).

## The hunt outside tech: five helpers (Dec 29, 2026, Kaleb's idea to swarm it)

Five helpers, one area each, saw only 2012 to 2019 and had 20 looks each (94 used, all saved in `swarm/*_looks.csv`). Each handed in one rule. Plan, last test and rules were saved to GitHub before the last test on 2020 to 2026, which ran once. 10 stocks an area, 0.15% a trade, against the area's own ETFs.

| Area and rule | 2012-19, seen | 2020-26, not seen | Beats random teams there | Passed? |
|---|---|---|---|---|
| **Industry:** lasting cash returns, free cash for the price, buybacks, fewer shares | +6.9 | **+3.5** | 98% | **yes** |
| **Finance:** return on owners' money that lasts, cheap for its profit, fewer shares, inside its kind | +2.6 | +2.2 | 91% | just short (95% needed) |
| Energy: assets, spending and shares grow least | +4.1 | -0.4 | 58% | no |
| Consumer: cash, profit and margin up, report well taken, insiders | +6.2 | -2.2 | 66% | no |
| Health: new sales and profit dollars, report well taken | +13.3 | -6.6 | 22% | no |
| All five, equal money | +6.9 | -0.2 | | no edge |

- **None is "useful" by the saved rule** (a higher score next to our tech accounts in both periods). Industry against SPY itself is only +1.2 a year in 2020-26, finance -1.9.
- **They do soften the ride a little.** After the test, for information (`swarm_after.py`), 2012-26 against SPY: tech accounts alone +9.6, score 4.1, worst 12 months 14 behind | a quarter in industry and finance, half each: +8.1, 4.0, **8 behind** | the same quarter just left in SPY: +7.3, 4.1, 10 behind.
- **What the two that held have in common:** good, not dear, and buying back their own shares. The three that failed leaned on what was growing, on the newest report, or on holding back. It fits the older finding that buybacks were the one number that worked outside tech.
- **The biggest result in the seen years (health, +13.3, better than all random teams) was the worst afterwards.** That is what luck from many looks looks like.
- Careful: with five rules, about 1 in 4 that a useless one beats 95% of random teams. About 40% of the industry picks are business services and software (SIC 73), hardly any utilities. Single years swing from -13 to +27.

Scripts: `swarm_bench.py` (plan, bench, last test), `swarm/` (the five rules, `judge.csv`), `swarm_after.py`.

## The other 144 tech companies: only the three numbers (Dec 29, 2026, 4pm, Kaleb's idea)

Question: is it worth doing for everybody what we did for the first 96 tech companies? Rule and plan saved before any reading, numbers saved before any test. 144 companies, 5,565 reports, read by script and spot-checked by eye (no words, no scores). With them, 99% of the 100 biggest tech companies of a usual day are read (65% before).

| Kaleb's recipe with | Lead a year | Score | 2012-18 / 2019-26 score | Worst 12 months |
|---|---|---|---|---|
| no reports | +10.0 | 2.9 | 2.0 / 2.1 | 30 behind |
| the first 96 (by hand) | +10.7 | 3.7 | 2.5 / 2.4 | 15 behind |
| **all 240** | **+9.8** | **3.7** | 2.3 / 2.4 | 17 behind |
| **only the new 144** (the fair test) | **+10.1** | **3.0** | 2.2 / 2.1 | 30 behind |

- **Verdict by the saved rule: not passed.** All together: 3.66, needed above 3.7, and 2012-18 is lower than before. Only the new ones: 2.98 against 2.90, but 2019-26 is a hair lower (2.09 against 2.13). They do beat 96 of 100 shuffles of the same numbers, so there is a small real signal, too small to matter.
- **Why:** the recipe hardly ever buys the new ones. They get 8% of the ten places; trend, news and fund money already pick the big names, and those were read by hand. (With all 240, 11%.)
- **The first result was probably a bit lucky.** The same first 96 read by the script instead of by hand: +9.5, score 3.3, worst 21 behind (83% of the forecasts the same within 1%, 97% of the growth numbers). Expect about 3.3 from the recipe, not 3.7.
- With the third account, half and half: all 240 +9.2, 4.1, 15 behind; first 96 +9.6, 4.1, 14 behind. No change.
- **So: don't read all 3,000+ companies.** More companies is not what is missing.

Scripts: `tech_numbers.py` (`read`, `test`), `tech_numbers_why.py` (the checks after the test, only to understand). Results: `tech_numbers_test.csv`, `../data/labels/report_numbers/`.

## The kitchen: every data bucket as an ingredient (Dec 29, 2026, 3:30pm, Kaleb's idea)
The dream: +10 points a year over SPY, score above 3.5, never more than 5 points behind over 12 months. `kitchen.py` (plan saved before any run), `kitchen2.py` and `kitchen_more.py` (written after the searches). No visas, no contracts. 8,190 mixes. Tech = the 100 biggest tech companies of that day, 10 stocks; big = the 1,000 biggest, 30 stocks.

**1. Are the hand-read reports worth it? In tech yes, for all 3,000 no.**
- Kaleb's recipe without reports +10.0 (2.9), worst 12 months -30; with a quarter of the read companies +10.0 (2.9), -27; half +9.6 (3.1), -23; three quarters +10.3 (3.4), -19; all +10.7 (3.7), -15. More reading, better every step.
- It is the three NUMBERS together (last beat, growth speeding up, what the forecast asks for). Each alone: 2.7 to 3.1. The words alone: 2.7. So the mood reading can be dropped.
- Numbers a script has for everyone (sales speeding up, sales growth, profit up, how the stock took the report) don't replace them: 2.3 to 2.8. The difference is the company's own forecast, which is only in the release.
- In the 1,000 biggest the script's report numbers add nothing (2.1 without, 1.1 to 2.2 with). Not tested outside tech: numbers from the releases themselves.
- 35% of the fair tech list is still unread.

**2. The cusp: no edge in being early.** A tech stock above its 200-day average for under a month, 1 to 3, 3 to 6, 6 to 12 months or over a year: next 3 months against XLK between -2 and +1 in every group. Young trends with sales speeding up, funds buying, a well-taken report or more news than usual did no better in both halves. What helped in both halves: old trends (over 6 months) whose neighbours are up too (+0.5 / +2.6 over the next year against -3.2 / -2.5 without).

**3. Which ingredients earn their place (average change in score, 2012-18 / 2019-26):**

| | Tech | Big |
|---|---|---|
| trend (200-day average) | +0.47 / +0.20 | +0.26 / +0.15 |
| climb | +0.40 / +0.08 | +0.18 / +0.25 |
| sales speeding up | +0.50 / +0.13 | +0.47 / +0.31 |
| operating profit up | +0.54 / +0.09 | +0.33 / +0.43 |
| research spending | +0.37 / +0.12 | +0.77 / +0.14 |
| news | +0.24 / +0.30 | +0.32 / +0.51 |
| developers talking | +0.45 / +0.19 | +0.76 / +0.14 |
| funds | +0.08 / -0.03 | +0.30 / +0.27 |
| how it took its report | -0.03 / -0.09 | +0.17 / -0.43 |
| shares, buybacks | -0.42 / +0.03 | -0.20 / -0.13 |
| insiders | -0.09 / +0.02 | -0.60 / -0.22 |
| calm stocks | -0.72 / -0.58 | -0.08 / -1.87 |

- Seven of twelve help in both kitchens and both halves. Picking the single best mix is worth little: the best 20 of 2012-18 made +10.1 later (all mixes +6.7), the best 20 of 2019-26 had made +4.6 (all +5.3).
- Highest of 4,095: trend + speeding + profit + research + shares + insiders, +15.5, score 3.9, worst -11. That is the winner of 4,095 tries, so not a forecast. Made-up ingredients (4 full searches): best score 2.8 to 3.4, best points 11.9 to 13.0. High points alone come easily by luck, a high score doesn't.

**4. Dishes (points, score, worst 12 months):**

| | No valve | Swing limit 8% |
|---|---|---|
| Third account's rules | +8.2 (3.3), -13 | +6.4 (3.6), -10 |
| Kaleb's recipe | +10.7 (3.7), -15 | +7.6 (3.8), -11 |
| Third + Kaleb's | +9.6 (4.1), -14 | +7.6 (4.1), -11 |
| **Third + Kaleb's + seven small tech teams, one per ingredient** | **+10.2 (4.1), -16** | +7.9 (4.0), -10 |
| Third + Kaleb's + 50 mixes chosen on the other half | +9.2 (4.0), -12 | +7.6 (4.1), -8 |
| Third + 50 mixes chosen on the other half | +8.3 (3.6), -11 | +6.8 (3.7), **-7** |
| Pure hindsight: third + the best 50 mixes | +10.4 (4.3), -11 | +8.3 (4.4), -8 |

- **Two of the three wishes are met on paper, all three at once are not,** not even with hindsight. +10 a year with a score of 3.5 normally means a worst 12 months of about -17; for -5 the score has to be about 6.
- Swing limit (put part in SPY when the dish swings more than 8% a year around it): takes 3 to 6 points off the worst year and 2 to 3 off the return, score about the same. It did not lift the score in both halves, so by the saved rule it is a trade, not an improvement. Leaving when the dish itself trails: worse.
- To get closer: an ingredient that works OUTSIDE tech or at other times. Everything good so far fails together.

## Kaleb's recipe: trend + news + funds + report scores (Dec 29, 2026, 3pm)
No visas, no contracts. Kaleb doesn't trust the visa edge: it won't last, it is mostly big tech, and it is a link, not a cause. Our own test agrees in part: filings a year old work as well, so it says what kind of company it is, not what is happening. Every plan was saved before its run.

**1. In the 1,000 biggest companies: no (`trend_news_funds.py`, 354 versions).** The best made +5.1 a year (score 1.9 at most); none came near the third account's rules.
**2. Inside the hand-read tech companies: +20 a year, but not believable:** random tens of them make +6.6, because they were chosen as the biggest of 16 years.
**3. In a fair tech list, the 100 biggest tech companies of THAT day, living and gone (`tech_today.py`, 354 versions, decided after 1 and 2):** 38 beat 95 of 100 random tens in both halves.
**4. His recipe word for word, one version (`kaleb_recipe.py`):** equal say for four things: how far above the 200-day average | how often named in the news | what managers own and are buying (more buying than selling) | the report mix (last beat, growth speeding up, what the forecast asks for; it only decides which read company gets a read company's place). 10 stocks.

| Points a year over SPY (score) | 2012-18 | 2019-26 | All | Ahead in | Worst 12 months |
|---|---|---|---|---|---|
| Third account's rules | +5.8 (2.4) | +10.4 (2.9) | +8.2 (3.3) | 14 of 15 | -13 |
| **All four** | +10.0 (2.5) | +11.4 (2.4) | **+10.7 (3.7)** | 12 | -15 |
| without the moving average | +4.4 | +11.4 | +8.0 (2.9) | 11 | -19 |
| without news | +12.8 | +8.7 | +10.7 (3.0) | 12 | -31 |
| without funds | +11.1 | +9.9 | +10.5 (3.2) | 13 | -24 |
| without reports | +7.3 | +12.5 | +10.0 (2.9) | 12 | -30 |
| **Half third account, half all four** | +8.0 (2.9) | +11.2 (3.0) | **+9.6 (4.1)** | 14 | -14 |
| The tech ETF XLK | +3.0 | +8.0 | +5.6 (2.7) | | |

- **Every part earns its place:** the moving average brings the return, the other three mostly take away the worst stretches (-30 becomes -15).
- **The half and half is the first thing that beat the third account's rules in both halves by points and score.** But the list was built after seeing 1 to 3, so it doesn't count as passed.
- **Luck:** the whole search of 354 with made-up trend, news and funds numbers, 18 times: best score 2.3 to 3.5, best points 7.9 to 10.6, and 0 to 2 versions with a score above 3 and above 2 in both halves (real search: 16). Beats 98 of 100 random tens by points, 100 by score. Reports of another company: +9.0 (2.8), beaten 100 of 100 by score, 87 by points.
- **Main weakness, a few huge winners** (Nvidia, Micron, Block, Palantir, AMD): without its best 5 stocks +2.8 (1.4), without 10 +1.4. The half and half without its best 5: +4.7 (2.3); the third account's rules without their own best 5: +6.3 (2.6).
- **Still a bet on tech**, now on purpose. 20 stocks +8.0 (3.1), 30 stocks +6.8 (3.0). 0.4% a trade +9.6 (3.4), half and half +8.6 (3.7). Start days +9.4 to +11.3. 2026 so far: 7 behind SPY alone, the half and half 6 ahead.
- What didn't help: "more news than usual", the 50-day average, asking that everything says yes at once.

## The first bucket test: does a bucket move together? (Dec 29, 2026, Kaleb's idea)
`bucket_test.py`, plan in `two_part_score.md`; the small open choices were saved before the first run. 8 versions, all here. 96 tech companies; only buckets with 4 or more companies at the time.

| Signal from the bucket's others in the 45 days before | What it should call | Right | Same signal from outside the bucket | Better than random buckets | Before mid 2015 / since | Real? |
|---|---|---|---|---|---|---|
| they beat by more than usual | it beats by more than usual | 58.3% of 1,204 | 60.9% | 90 of 100 | 59.0 / 58.2 | no |
| they beat by more than usual | its growth speeds up | 58.7% of 2,108 | 57.8% | 100 of 100 | 56.0 / 59.4 | **passed** |
| they beat by more than usual | its stock until its own report | 49.1% of 2,051 | 47.8% | 43 of 100 | 50.2 / 48.9 | no |
| they beat by more than usual | the bucket's next 3 months | 52.0% of 690 | 53.4% | 16 of 100 | 47.5 / 53.2 | no |
| their growth speeds up | it beats by more than usual | 57.4% of 1,672 | 56.7% | 98 of 100 | 60.6 / 56.7 | **passed** |
| their growth speeds up | its growth speeds up | 59.1% of 3,263 | 57.7% | 100 of 100 | 57.9 / 59.7 | **passed** |
| their growth speeds up | its stock until its own report | 49.6% of 3,114 | 49.1% | 44 of 100 | 50.5 / 49.1 | no |
| their growth speeds up | the bucket's next 3 months | 50.0% of 1,068 | 52.0% | 6 of 100 | 51.4 / 49.4 | no |

- **Yes, tech moves together as a business.** When the first ones to report speed up, the next one does too, 59 times out of 100. Most of that is ALL of tech: companies from outside the bucket call it nearly as well (58). The own bucket adds about one point.
- **No, it does not call the stock.** All four stock questions are coin flips, for one company and for the whole bucket. By the time the others have reported, the price has it.
- Seen afterwards, not tested: the growth link is strongest in consumer internet (64%), storage and computers (63%) and chips (62%), and weakest in network gear (54%), business software (57%) and chip machines (45%).
- By the plan the three passes are leads until they hold on the next 50 companies.

## How well can we call the next earnings report? (Dec 29, 2026, Kaleb's idea)
`predict_report.py`, plan saved before the run, only facts from before each report. No Wall Street estimates: beat = sales against the company's own forecast from three months earlier.
- **Beating the forecast:** 14 companies, 536 reports. They beat it 88% of the time, usually by 2.4%. So "will it beat" is answered best by always saying yes (91% in the test years; our formula 87%).
- **By how much:** off by 2.6 points on average, against 2.9 for "the same as usual".
- **More or less than its usual:** right 67% of the time (392 reports, 2014 to 2026; 60% before 2020, 70% since; 500 shuffles never did as well). In the surest quarter of the guesses: 80%. The best facts: how it did last time, the stock's last year and last 3 months, what the forecast asks for, and how the companies that reported just before it did.
- **The first day's jump:** right 49% of the time (2,828 reports): nothing. Reports that really beat by more than usual jumped +2.5, the others -1.0, but our guess of the beat has no link with the jump (+0.02): what we can see coming, the price already knows.
- How BIG the jump will be can be called a little (link +0.45 with the size of its last 8), not which way.
- Three months after the best quarter of our guesses +10, after the worst +4. Seen afterwards, not planned, not tested for luck.
- **Tested on companies it was not built on (`predict_new_companies.py`: learns only from the companies read before a batch): weak in one batch, good in the next.** This replaces what batch 2 alone said ("failed").

| | More or less than usual, right | Luck does as well | Its surest quarter | Off by | "Same as usual" is off by |
|---|---|---|---|---|---|
| Batch 2 (5 companies, 173 reports) | 55% | 9% of the time | 68% of 44 | 2.6 points | 2.4 |
| Batch 3 (7 companies, 164 reports) | 69% | never in 500 | 78% of 41 | 2.4 | 2.7 |
| Batch 4 (8 companies, 237 reports) | 63% | never in 500 | 83% of 60 | 2.4 | 2.6 |
| Batch 5 (9 companies, 295 reports) | 60% | never in 500 | 64% of 74 | 2.0 | 2.0 |
| Batch 6 (9 companies, 274 reports) | 62% | never in 500 | 72% of 69 | 1.7 | 1.7 |
| Batch 7 (7 companies, 274 reports) | 62% | never in 500 | 71% of 69 | 1.7 | 1.8 |
| Batch 8 (7 companies, 186 reports) | 65% | never in 500 | 77% of 47 | 2.2 | 2.4 |
| Batch 9 (4 companies, 142 reports) | 66% | never in 500 | 78% of 36 | 2.6 | 2.8 |
| **All 56 new companies (1,745 reports)** | **62%** | never in 500 | **75% of 437** | 2.1 | 2.2 |

  (The older batches move a little each time, because more companies now report just before each of them.) So the direction is real, most of all when it is sure, and it held on seven of the eight batches it had never seen (batch 2 is the weak one). It hardly helps to say by HOW MUCH. A bigger beat than usual has a small link (+0.2) with the first day's move, and the direction of that move stays a coin flip.
- All 70 companies that give forecasts: they beat them 85% of the time (2,502 reports), usually by 1.9%. Fitted on all of them, year by year from the past only: right 64% of 2,137 reports (61% before 2020, 66% since), 78% in its surest quarter.
- Missing: the estimates of Wall Street, the usual meaning of "beat". That would be a new source.

