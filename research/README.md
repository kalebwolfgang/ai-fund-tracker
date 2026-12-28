# Research: testing ideas against the past

Everything needed to test a new idea is in this folder. Nothing here runs on a schedule or touches the live pretend account (`collector/votes.py`).

| File | What it is |
|---|---|
| `kit.py` | **Start here.** Runs the live three-team account on Feb 2020 to Dec 2026 and tries a new signal against it |
| `example_wikipedia.py` | A complete example of testing a new data source |
| `government_names.py` | Matches names in federal contract files to stocks |
| `data/prices.npz.xz` | Daily returns, closes and dollars traded for 3,037 US stocks, 2018 to Dec 24, 2026, many of them gone now |
| `data/open_high_low.npz.xz` | The day's open, high and low as log(price / close) x 20,000, same rows and columns |
| `data/signals.npz.xz` | Which stocks could be bought each day, and the strength and news ranks |
| `data/managers.npz.xz` | Monthly manager counts per stock from SEC fund reports, Oct 2019 on |
| `data/news_mentions.npz.xz` | Daily counts of headlines and name drops per stock (GDELT) |
| `data/news_counts.pkl.xz` | The fuller GDELT counts by outlet, trend and company |
| `data/cusip_to_stock.pkl` | CUSIP numbers matched to stocks |
| `past_scripts/` | Every script behind past tests, kept as a record. They use folders that no longer exist and won't run as they are |

Outside data gathered so far is in `../data/outside/`: Wikipedia page views (2018 on) and federal contracts, grants and loans (fiscal 2018 to 2026).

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

## Next up (approved Dec 27, 2026, not started)

1. **Company results** from SEC filings: sales growth speeding up, profit, margins, share count.
2. **Insiders buying their own stock** (SEC Form 4, code P), above all several at once.
3. **Bets against a stock** (FINRA short interest), mostly to avoid bad picks.
4. **Trades by elected officials**, dated by the day they were disclosed.
