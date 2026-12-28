# Research: testing ideas against the past

Everything needed to test a new idea is in this folder. Nothing here runs on a schedule or touches the live pretend account (`collector/votes.py`).

| File | What it is |
|---|---|
| `kit.py` | **Start here.** Runs the live three-team account on Feb 2020 to Dec 2026 and tries a new signal against it |
| `example_wikipedia.py` | A complete example of testing a new data source |
| `gather/` | The scripts that gathered company results, insider trades and Congress trades, run by hand on GitHub (Actions > Research data) |
| `government_names.py` | Matches names in federal contract files to stocks |
| `data/prices.npz.xz` | Daily returns, closes and dollars traded for 3,037 US stocks, 2018 to Dec 24, 2026, many of them gone now |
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

## The live account, and an honest correction

First reported: 21.4% a year against 14.4% for SPY (+7.0). Re-run cleanly here it is **+6.5**. About 0.3 came from a filter that saw December 2019 manager reports a few weeks early in February 2020. The rest is rounding in the stored data. Read it as "roughly +6 to +7 in a test that knew those years". Always compare a new idea with the number `kit.py` prints, not with +7.0.

| | 2020 (from Feb 3) | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (to Dec 24) |
|---|---|---|---|---|---|---|---|
| Account | 22.5% | 31.6% | -12.9% | 26.1% | 36.7% | 30.7% | 16.4% |
| SPY | 17.5% | 28.7% | -18.2% | 26.2% | 24.9% | 17.7% | 9.8% |

If manager reports ran 5 months late instead of 3, the edge was about +4 (original run). Its worst drop was a little deeper than SPY's.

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

## The four new sources (gathered Dec 27, 2026, NOT TESTED YET)

Plan: gather all of them first, then test them together as combos. The bar stays the same (see "Rules for a fair test"). Versions tried so far: none.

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

**Source 3 is a stand-in.** The number of shares sold short belongs to FINRA. Its files have exchange-listed stocks only since June 2021, and its terms don't allow keeping them in a public project. Nasdaq and NYSE sell theirs. Copies of FINRA's numbers on Hugging Face were left alone for the same reason. The three sets above are public domain SEC records instead, read from open copies (XOOMAR for failed deliveries, ZipLime for the other two). None of them counts all the bets against a stock, so say "signs of bets against", never "short interest".
