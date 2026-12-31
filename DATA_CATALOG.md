# Data catalog

What is saved, where, since when, and how to read it. Start here when testing a new idea.

**The rule for honest tests:** use only what was known at the time. `collected_at` (or `first_seen`, `at`, `noticed`, `date` in the label logs) says when this project got something. A date like `as_of` says which day it describes, which is earlier.

**How to join things:** `fund` is the ETF ticker. `security_id` (called `id` in some files) is one ID per stock across every company's files. Look up a stock in `data/securities.csv`.

## Can't be found again later

| What | Where | Since | Notes |
|---|---|---|---|
| Daily holdings of every fund | `data/holdings/{fund}/{date}.csv` | Mid-December 2026 | One line per holding: shares, value, weight, price, IDs. Columns are in `DATA_STANDARD.md` |
| Holdings a company changed after posting | `data/holdings_revised/{fund}/{date}__vN.csv` | Dec 21, 2026 | The first version stays in `holdings`. Eight files from Dec 21 (AIFD, ATFV, FRTY, INVN, TDNA, TMSL, TNXT, TTEQ) are the same as the originals: ignore them |
| The companies' own files | `data/raw/{company}/{date}/`, listed in `data/raw/manifest.csv` | Mid-December 2026 | |
| Full text of fund pages and data answers | `data/pages/{date}_{time}.jsonl.xz`, one file per run (until Dec 24, 2026: `{date}.jsonl.gz`) | Dec 21, 2026 | Read with `archive.pages(day)` in `collector/archive.py`. One JSON line per page: `at`, `url`, `text`. Saved when a page changes, up to twice a day. Has whatever the page showed: price, premium, spread, fees, sector split, notices |
| When each file was posted | `data/raw/responses.csv` | Dec 21, 2026 | `posted_at` is the company's own server time, when it gives one |
| Shares outstanding, fund size, NAV | `data/fund_stats.csv` | Mid-December 2026; State Street and VanEck back to each fund's start | Change in shares outstanding = investors' money in or out. `shares_method` says if it is reported or estimated |
| Fund numbers a company later corrected | `data/fund_stats_changes.csv`, `data/status/restatements.csv` | December 2026 | |
| Fund labels over time | `data/labels/funds.csv` | Dec 21, 2026 | Every fund added or removed, and every change of name, bucket, style or theme. `group` in `funds.csv` marks the funds for the rest of the market (`wide`), which the paper trading leaves out |
| Stock theme labels over time | `data/labels/stock_themes.csv` | Dec 21, 2026 | The label on a day is the last row on or before it |
| New and closing theme ETFs | `data/status/launches.csv` | December 2026 | |
| Every US-listed security, daily | `data/raw/Nasdaq/`, ticker and name changes in `data/status/symbol_changes.csv` | December 2026 | A full copy each month, then only each day's changes. `archive.nasdaq(day)` in `collector/archive.py` rebuilds any day exactly |
| Lost days | `data/status/alarms.csv` | Dec 21, 2026 | Check it before trusting a gap |
| Fund prices and sizes corrected later | `data/fund_stats_changes.csv` | Dec 24, 2026 | First entries: Invesco, Dec 17, 2026 (Dec 16 numbers had been saved under Dec 17; corrected in `fund_stats.csv`) |

## Market data

| What | Where | Since | Notes |
|---|---|---|---|
| Open, high, low, close, volume for every tracked fund and 37 market gauges | `data/market/etf/{year}.csv` | About two years back | Gauges: SPY, QQQ, small companies, 11 sectors, momentum, growth, value, regions, bonds, gold, oil, copper, dollar, VIX, 10-year rate, Bitcoin (the list with names is in `collector/market.py`) |
| High, low, close, volume for held stocks | `data/market/stocks/{year-month}.csv` | Late November 2026 | In the stock's own currency. US stocks are fetched every day since Dec 24, 2026; stocks abroad about once a week, a month at a time, so the newest days can be up to a week behind |
| Two years of prices for the US stocks held in Dec 2026 | `data/market/history/us_stocks_2y.csv.xz` | Dec 2024 | One-time download (`collector/price_history.py`). Only stocks funds own now, so past winners are over-represented: compare with the average of all of them |
| The same for 466 stocks that joined later (banks, stores, utilities and so on) | `data/market/history/us_stocks_2y_more.csv.xz` | Dec 2024 | One-time download on Dec 27, 2026 (`python -m collector.price_history more`) |
| Seven years of what every US mutual fund and ETF bought and sold, boiled down (stocks, areas, prices that include failed companies). From SEC Form N-PORT by way of an open copy | `data/sec_funds/*.csv.xz` | Late 2019 to mid 2026 | One-time, for testing ideas; rerun by hand (Actions > SEC fund history). Columns and rules are at the top of `collector/sec_funds.py`. `month` is when a report became public, so tests stay honest |
| Company results (sales, profit, assets, shares) from SEC reports, with the minute each became public | `data/outside/results_*.csv.xz`, `results_companies.csv` | Published 2017 to Sep 30, 2026; announcement times to Dec 18, 2026 | One-time, for testing ideas (Actions > Research data: `company_results`, `results_foreign`, `results_dates`). Columns are at the top of each script in `research/gather/` |
| What company insiders bought and sold on the open market (SEC Form 4) | `data/outside/insider_*.csv.xz` | 2017 to Dec 23, 2026 | Same, script `insiders` |
| Signs of bets against stocks: failed deliveries, funds' own short positions, put and call options of big managers | `data/outside/bets_*.csv.xz` | 2017 to Nov 30, 2026; Oct 2019 to Sep 2026; 2017 to Dec 17, 2026 | Same, script `bets_against` |
| Daily prices of about 2,900 companies that failed, were bought or changed their number; 120 industry ETFs; the Fed's rate | `data/outside/gone_*`, `etf_prices.csv.xz`, `fed_rate.csv` | 2018, 2017 and 2017 on | Same, scripts `gone_prices`, `etf_prices`, `fed_rate` |
| Trades reported by members of Congress | `data/outside/officials_*.csv.xz` | 2014 to Dec 23, 2026 | Same, script `officials`. No commercial use: see `research/README.md` |
| Stocks the price source can't match | `data/market/stocks_state.csv` | Dec 21, 2026 | Their prices are still in the holdings files |
| Dividends and splits | `data/market/events.csv` | Same as the prices | |
| Closes that changed after being saved | `data/market/adjustments.csv` | Dec 21, 2026 | Usually a split |
| Prices from the funds' own files | `price_usd` in the holdings | Mid-December 2026 | |

Prices come from Yahoo Finance and could be downloaded again, but closed funds and renamed stocks often disappear there.

## Worked out from the above

These can be rebuilt from the saved files at any time, except the three trade logs, which are the record of what fired when.

| What | Where |
|---|---|
| Paper trades, single stocks and areas. Some signals from before Dec 25, 2026 are in here two or three times (a late file changed their wording): count only the first per signal and stock or area in 20 days | `data/paper/signals.csv` |
| **The three-team pretend account, the one being tested (since Dec 27, 2026)**: one row per mini-account and check, with its stocks | `data/paper/teams.csv` |
| The second pretend account, two teams side by side, for comparison (since Dec 28, 2026): one row per small account and check, with its stocks | `data/paper/pair.csv` |
| K8's extra stakes (since Dec 30, 2026), one row per small extra account and check: the stocks doubled and all that agreed. Everything else of K8 is in K7's ledgers | `data/paper/k8.csv`, `data/paper/k8_continued.csv` |
| Shares and research spending of each owned US stock, from SEC reports. Made by itself every Saturday: `collector/slow.py` | `data/labels/company_size.csv` |
| The third pretend account, the two teams with news and managers as helpers (since Dec 28, 2026): one row per small account and check, with its stocks | `data/paper/trio.csv` |
| How often big outlets name each owned US stock, and its place in the funds of managers who pick. Made by itself every Saturday: `collector/slow.py` | `data/labels/company_fame.csv` |
| Every stock of our list that trades on the NYSE or Nasdaq, with its price, size, sales, profit, research, news and managers. Every Saturday: `collector/coverage.py` | `data/labels/all_companies.csv` |
| Who is missing what, and why. Every Saturday | `data/status/missing.csv`, counts in `data/status/coverage.json` |
| Numbers that moved a lot in a week without a second number that says so: not bought on until they are right | `data/labels/odd_numbers.csv` |
| The official sales of every tech quarter, to check what was read in the press releases | `data/labels/sec_quarters.csv` |
| Prices from Yahoo that don't match the fund companies' own files. Every day: `collector/pricecheck.py` | `data/status/price_differences.csv`, `price_check.json` |
| Picks that were passed over because of an odd number: `collector/pickcheck.py` | `data/status/held_back.csv` |
| Where every number behind a pick came from: source, day, link, and for sales and forecasts the words it was read from | `data/paper/picks_sources.csv` |
| Numbers a person looked at and found right (ticker, what, until, why): they count as fine until that day | `data/labels/checked_by_hand.csv` |
| The four accounts worked out a second time, and the last decisions made again. Every Saturday: `collector/rebuild.py` | `data/status/rebuild.json` |
| Which company reports are in, and up to which day: `collector/filings.py` | `data/status/filings.json` |
| How its money was split between the teams, one row each time | `data/paper/team_money.csv` |
| The first orders of K7 and K8 replaced on the evening of Dec 30, 2026, when the news counts were put right | `data/paper/k7_replaced.csv` |
| The 24-vote account it grew out of: first orders, replaced before they filled | `data/paper/votes_never_filled.csv` |
| How often each company is named inside big outlets' articles, per day (from Nov 1, 2026). The row with no ticker is the day's number of stories | `data/headlines/companies/{month}.csv` |
| What active managers do with each US stock, from SEC reports: how many own it, first-time buyers, bigger bets and conviction against what is usual. Refreshed every month | `data/sec_funds/managers.csv` |
| Company names to look for in the news, and which SEC stock number is which ticker | `data/labels/company_names.csv`, `data/labels/sec_numbers.csv` |
| First orders of the two trend accounts, which were paused before they filled | `data/paper/never_filled.csv` |
| Paper trades, baskets (since Dec 24, 2026): one row per rule and day with what it bought, when the data was in, and the VIX. A count of 0 means nothing fit that day | `data/paper/baskets.csv` |
| Every stock the funds own right now, by trend (315 trends and Other). For US prices use the `us_ticker` column, never `ticker` | `data/labels/trend_stocks.csv` |
| Every stock added, sold out or moved between trends, from Dec 26, 2026 | `data/labels/trend_log.csv` |
| Where each stock belongs, kept by hand, and how it was checked | `data/labels/trend_homes.csv`, `data/labels/trends.csv` |
| The 100 topics and their stocks | `data/labels/topics.csv` |
| Every topic's trend score, every trading day from Dec 24, 2026 | `data/trends/scores/{month}.csv` |
| Pretend account that owns the 12 best topics, every order | `data/paper/trends.csv` |
| Score of each of the 315 trends that has at least 3 priced US stocks, every trading day from Dec 24, 2026, and how many of the other trends in its area were ahead of SPY (`others_up` of `others`) | `data/trends/niche_scores/{month}.csv` |
| Second pretend account: the 315 trends, no loners, every order | `data/paper/niches.csv` |
| Paper trades, combos | `data/paper/combos.csv` |
| Combo trades set aside because of a tracker mistake, with the reason (they stay in `combos.csv` but aren't scored) | `data/paper/voided.csv` |
| Companies bought with stock, found from the holdings: old stock, new stock, new shares per old share | `data/status/mergers.csv` |
| Headlines from the main publications that fit a trend, one file a day, all of 2026 on: outlet, headline, link, trends, companies | `data/headlines/stories/{month}/{day}.csv` |
| Headline counts per outlet and trend, split into trend headlines, company headlines and name drops, with each outlet's total for the day | `data/headlines/counts/{month}/{day}.csv` |
| Everything the website shows | `docs/data/` |

## Not collected

- Prices during the day, options, and short interest. FINRA's terms don't allow keeping short interest in a public project (see `research/README.md`).
- Analyst estimates and price targets. No free source keeps their history, so these can't be recovered later.
- Social media, and the text of news articles. Headlines are collected (see above). Story counts back to 2018 were tested once, on Dec 26, 2026, and did not help the buys or the sells; `collector/news_history.py` can pull them again (run by hand: News history).
- Funds from companies that aren't on the list in `funds.csv`.

### `data/long/` (17 years, for testing only)

| File | What | From |
|---|---|---|
| `prices_{year}.csv.xz` | prices of about 2,800 stocks a day, 2010 on, gone companies included; splits not taken out | SEC failed-delivery files |
| `companies.csv` | which share belongs to which company | the same, and SEC company lists |
| `numbers_*.csv.xz` | company results with the time they were public, 2009 on (good from 2012) | SEC reports |
| `insiders.csv.xz` | insider buys and sales, 2009 on | SEC Form 4 |
| `holders.csv.xz` | managers in and out of each stock by quarter, usable from mid-2013 | SEC 13F |
| `etfs.csv` | 12 big funds by day with dividends, 2009 on | Yahoo |
| `reports/old_tech_2003_2012.csv.xz` | results releases of 123 tech companies in the busy weeks, 2003 to 2012; numbers read from them in `data/labels/old_reports.csv.gz` | open copy of the SEC's feed |

3-month VIX (VIX3M), daily close since Sep 18, 2009: `data/outside/vix3m.csv`, one-time download from Cboe on Dec 30, 2026 (`research/gather/vix3m.py`). Only used in `research/mood`.

New quarterly reports of the tech companies, read every day since Dec 30, 2026: sales, growth, own forecast, link: `data/labels/k7_reports.csv` (`collector/reports.py`, source huggingface.co/datasets/ZipLime/sec-8k-events, Apache-2.0). Only numbers, no texts.
