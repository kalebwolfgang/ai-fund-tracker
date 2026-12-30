# AI Fund Tracker

A daily record of what AI and theme-focused ETFs are actually buying and selling.

Many fund companies post their full holdings on their websites every day. This project collects those files each day, keeps a dated copy, and shows what changed. The goal is to see when professional money is moving **into** or **out of** an area, and to spot it early.

> This is a research and data project. Nothing here is investment advice.
>
> **Working on the strategies? Start with [`WHERE_WE_ARE.md`](WHERE_WE_ARE.md)**: the best rules so far, what we learned, what is open.

## The core idea

One fund changing its mind means little. Funds have different ideas all the time.

The signal is **overlap**: when about **5 different fund companies** add a theme (or meaningfully raise its weight) around the same time, something real is probably happening.

That is why the list is wide (204 funds) and spread across 39 companies, instead of following one or two funds closely.

## The fund list

The full approved list is in [`funds.csv`](funds.csv): 204 funds from 39 companies.

**AI funds and the rest of the market.** The first 159 funds cover AI and tech. Since Dec 26, 2026 more funds are being added for everything else (banks, energy, homes and stores, everyday goods, real estate, utilities, transportation), so the site can show where money goes when it leaves tech. Those have `wide` in the `group` column of `funds.csv`. The website uses every fund. The paper trading (signals, combos, baskets, the trend account) uses only the funds without `wide`, so adding coverage never changes a test that is already running. Clear the column to bring a fund into the tests, best done when new tests start.

Selection rules:

- **Real, established financial companies only.** Long-history firms, not grifters. The funds themselves can be new.
- **Prefer manager-picked (active) funds** over rules-based index funds, but keep some of both.
- **Include each company's specific theme funds**, not just its AI fund.
- **At least 15 to 20 different companies**, so the "5 companies" rule has room to work.
- **Skipped:** rare earth and metals funds, ARK, Harbor, Columbia Threadneedle, Themes ETFs, Range, Defiance, Corgi, Xtrackers, Pacer.

### Styles

The `style` column in [`funds.csv`](funds.csv) says who picks the stocks: `active` (a manager), `index` (follows an index), `guided` (called active, but built around a reference index) or blank (a Confirmer fund, always treated as an index fund). Only `active` funds count as managers in the paper trades and build-ups. Checked Dec 21, 2026 on fund pages, filings and fund data sites, and otherwise by the fund company's usual approach. `guided` is also used where it wasn't clear (TORK, MLCC). Fix a label by editing the column.

### Buckets

Each company is sorted by the kind of signal it gives:

| Bucket | What it tells us | Companies |
|---|---|---|
| **Scouts** | Niche specialists. Usually first to a new theme. | Roundhill, WisdomTree, Global X, KraneShares, Amplify, Tema |
| **Pickers** | Managers using judgment. Shows conviction. | Alger, Franklin Templeton, Janus Henderson, TCW, T. Rowe Price, Baron, Goldman Sachs, JPMorgan, Neuberger Berman, Matthews, U.S. Global |
| **Hybrids** | Mix of picked and rules-based funds. | BlackRock, Fidelity |
| **Confirmers** | Big rules-based or mainstream funds. Shows when a theme has gone mainstream and where investor money is flowing. | First Trust, Invesco, State Street, VanEck |

The sweet spot to watch for: **2 or 3 Scouts plus at least 1 Picker** moving into a theme before most of the Confirmers do.

## How it works

**Rule: no AI in the daily process.** Everything runs on plain Python scripts. The scripts download public files, save them, and compare them with simple math. AI was only used once, to find where each company posts its data.

1. **Collect (every day).** A GitHub Action downloads each company's daily holdings file and saves a dated copy in this repo.
2. **Compare.** Each day is compared to the day before:
   - new stocks added
   - stocks dropped
   - big weight changes
   - shares outstanding and total fund size (money flowing in or out of the fund)
3. **Spot overlap.** Flag when several companies move into or out of the same stock or theme.
4. **Show it.** A simple web page with daily trackers:
   - stock prices
   - new adds and no longer held
   - compare any two dates
   - theme alerts when the "5 companies" rule triggers

Older history can be filled in later from the quarterly holdings reports funds file with the SEC (Form N-PORT).

## Status

| Step | Status |
|---|---|
| Build the fund list | Done (204 funds, 39 companies; more market areas to come) |
| Test each company's daily data source | Done: all 39 companies (see [`DATA_SOURCES.md`](DATA_SOURCES.md)) |
| One data standard for every fund | Done (see [`DATA_STANDARD.md`](DATA_STANDARD.md)) |
| Daily collector + GitHub Action | 39 of 39 companies live (WisdomTree, Global X, Invesco and Neuberger Berman through the Chrome add-on in Kaleb's browser; Roundhill, KraneShares, Amplify, Alger, Franklin Templeton, Janus Henderson, TCW, T. Rowe Price, Baron, Goldman Sachs, JPMorgan, Matthews, BlackRock, Fidelity, First Trust, State Street, VanEck, U.S. Global, Tema, Capital Group, Davis, Cohen & Steers, Virtus, Oakmark, MFS, Madison, Guinness Atkinson, Federated Hermes, Thrivent, Touchstone, American Beacon, Harbor, Hotchkis & Wiley, Sound Income and Dana directly). WisdomTree, Global X and Neuberger Berman block scripts with bot checks, and Invesco's feed refuses GitHub; all four are collected by the Chrome add-on. Invesco's data feed refuses requests from GitHub (reader written, paused). Per-company status in [`DATA_SOURCES.md`](DATA_SOURCES.md). |
| Daily change reports | Done: the Buys and sells, Overlap and Changes pages |
| Web interface | Live at https://kalebwolfgang.github.io/ai-fund-tracker/ (overlap alerts, daily changes, stock lookup, fund pages) |

## The collector

- **Schedule:** `.github/workflows/daily.yml` runs at 02:00 and 12:30 UTC (about 9pm and 7:30am Eastern in winter, an hour later in summer), every day including weekends, since some companies post Friday's holdings on Saturday and each site only shows its latest day. It can also be run by hand from the Actions tab, with an optional `company` name to run just one.
- **Code:** `collector/main.py` runs every company listed in `ACTIVE`, one reader per company in `collector/readers/`. A failure in one company never stops the others. Shared tools are in `collector/common.py`.
- **Browser routine (blocked companies):** on a WisdomTree, Global X, Invesco or Neuberger Berman page, the "Fund holdings" bookmark runs `routine/collect.js`, reads every fund of that company inside the page, keeps it in the tab and offers a "Go to" button for the next company's site (click the bookmark again there). After all four, "Save file" saves one file, `Fund-holdings-{date}.txt`. Uploading it anywhere under `data/inbox/` starts a full run of every company (so the add-on's on-time 8am and 8pm uploads also catch funds that post late, like four BlackRock funds on Dec 18, 2026, when GitHub's own schedules run hours behind); `collector/readers/inbox.py` reads each fund in the file, saves it the standard way and removes the file (a file with a failed fund is kept for checking).
- **Chrome add-on:** `extension/` is a private Chrome add-on in Kaleb's browser. Every day at 8am and 8pm (weekends too, since Dec 18, 2026) (a missed run happens the next time Chrome is running that day; the wake-up task in `routine/wake-task.xml` wakes the computer and starts Chrome for these runs), or with "Collect now", it opens each of the four blocked companies' sites in a background tab, reads them with the same code as the bookmark (`extension/collect.js`, a copy of `routine/collect.js`) and uploads `Fund-holdings-{date}.txt` to `data/inbox/` with a GitHub key limited to this repo's contents. If there is no key or the upload fails, it saves the file to Downloads and shows a Chrome notification. Installed with "Load unpacked" on Chrome's extensions page.
- **Stock IDs:** `collector/ids.py` gives every line one master ID using OpenFIGI, a free public lookup (no AI). Answers are cached in `data/securities.csv`. Lines it can't match get a clear made-up label (`CASH:USD`, `SWAP:...`, `PRIVATE:...`, `UNMATCHED:...`). [`company_links.csv`](company_links.csv) is a short hand-kept list that fixes the rest: companies that went public (Anthropic, SpaceX) and stocks a company lists only with an internal code.
- **Output:** `data/holdings/{fund}/{date}.csv`, `data/fund_stats.csv` (shares outstanding, net assets, NAV), `data/raw/` (copies of what was downloaded) and `data/status/` (what happened on each run).
- **Format:** every company is saved the same way so they can be compared. See [`DATA_STANDARD.md`](DATA_STANDARD.md).
- **OpenFIGI key (optional):** without a key, each run looks up at most about 3,000 new IDs; anything left over is finished on the next run. A free key from openfigi.com, added in GitHub under Settings > Secrets and variables > Actions as `OPENFIGI_API_KEY`, makes lookups much faster. The workflow already passes it in if it exists.

## The website

`docs/` is the website, served by GitHub Pages from the `main` branch's `docs` folder. When `app.js` or `style.css` changes, bump the `?v=` number on their links in `docs/index.html`, so browsers don't mix a new page with an old cached script. It is plain HTML, CSS and JavaScript with no libraries, and it only reads the small files in `docs/data/`, which `collector/site_data.py` rebuilds after every daily run (also plain Python, no AI).

- **Today (home page):** the latest day at a glance: how many funds changed, new buys, stocks sold out, alerts, then cards for stocks moving together, the biggest new buys, stocks not in index funds yet, where money is going by theme, and private company price changes, each linking to its full page. A search box in the header finds any stock or fund. Stock and fund pages open with a plain-language summary and links to each section.
- **Overlap:** stocks that 3 or more fund companies added or bought more of over the last 5 collection days; 5 or more, with at least one Scout or Picker, is an alert ("Index funds only" when only Hybrids and Confirmers move, since index funds often rebalance together). Same for selling. Funds more than 2 collection days behind are listed at the top.
- **Changes:** each fund against its own previous file: added, bought more, sold some, sold out.
- **Stocks:** every stock held in the funds' latest files, searchable, with every fund that holds it.
- **Funds:** size, shares out change (money in or out), holdings and history. Each fund page has a **performance chart against SPY and QQQ** (price change from the start of the chosen period; price only, no dividends) and a **holding history chart**: pick a stock (for example ANT) and see its weight, shares or value in that fund day by day (`docs/data/history/{FUND}.json`).
- **Compare:** up to five funds on one chart against SPY and QQQ (`docs/data/perf.json`).
- **Maps:** the same data as pictures (plain SVG drawn in the browser, no libraries): a **money map** (treemap: every stock as a tile sized by dollars held or companies holding, grouped by theme, blue where more companies bought, red where more sold), a **theme heat map** (themes or buckets by day, colored by money in or out as a share of size), **company look-alikes** (a grid of every company against every other: share of two companies' money in the same stocks), and a **stock network** (the 160 stocks held by the most Scout, Picker and Hybrid companies, linked when mostly the same companies own both; pick a theme to light it up). Stock pages also have a dot chart of when each company first held the stock, and the private company prices tab a dot chart of how far apart the companies' prices are. Each stock's theme is the theme of the funds holding most of its dollars, leaving out the broad themes when a narrower one applies. The AI and tech specialists keep a stock that averages 0.5%+ of their theme's funds; otherwise the funds for the rest of the market decide (JPMorgan is a bank, a data center landlord stays with data centers).
- **Signals:** ten more readings of the same files, built by `collector/insights.py` into `docs/data/signals/` (plain arithmetic, no AI). Each comes from published research on fund holdings:
  1. **Who got there first:** the first day each company held each stock. Lists stocks 3+ Scout and Picker companies hold that no index fund (Confirmer) holds yet, and stocks where an index fund arrived later, with the days between. Positions held when tracking began (Dec 14, 2026) are marked "from the start", not counted as moves.
  2. **Shared big bets:** each fund's weight in a stock minus the index funds' average weight. Stocks that are a top-3 bet in funds from 2+ companies. Each fund page lists its own top bets.
  3. **Herding:** the Lakonishok-Shleifer-Vishny score over 5 and 20 days: how far the share of buying companies is from the usual share, minus what chance gives. Only chosen trades count (no flow-driven or rebalance days); each company counts once.
  4. **Exits:** stocks 2+ companies dropped from every fund they run in the last 10 collection days.
  5. **Private company prices:** value ÷ shares for each private or locked-up line, by company, with every price change and how each compares with the public price once a company lists.
  6. **Money flows:** change in shares outstanding × price, summed by theme and bucket over 5 and 20 days, with "hot"/"cold" once 30 days are saved, next to how many more buys than sells the Pickers in that theme made.
  7. **New theme funds:** `collector/launches.py` checks the Nasdaq symbol directory daily for theme ETFs that list or close (`data/status/etf_directory.csv`, `data/status/launches.csv`), including leveraged and single-stock funds. Counting starts from the first check.
  8. **New buys scorecard:** each company's brand-new buys, with the price that day and the return against SPY after 20, 60 and 120 collection days. Hit rates show after 10 finished buys.
  9. **Crowding:** the share of each US company the tracked funds own, using SEC share counts (`collector/sec_shares.py`, refreshed weekly into `data/status/sec_shares.csv`; the SEC refused GitHub's servers with a 403 on Dec 17, 2026, even with its requested name-and-email header, so this part stays empty and is not worked around), and stocks held mostly by funds that shrank 5%+ over 5 files. Trading volume has no source that allows automated access, so "days to sell" is not shown.
  10. **Fund styles:** active share against the index funds' combined holdings (Pickers under 60% look like index funds), top-10 weight, 20-day turnover, typical days held, and each bucket's money by country.
  Stock pages also show who got there first, "often held with" (stocks whose Scout, Picker and Hybrid owners overlap most), private share prices and crowding. Each fund has a theme in `funds.csv` (`theme` column, set by hand).

Fund prices are each fund's NAV from its own daily file (or net assets / shares out). SPY's line is State Street's own NAV history file for SPY (fetched with the State Street run, back to 2023). QQQ's line is Invesco's daily NAV for QQQ, read by the Chrome add-on with the other Invesco funds (version 1.4 and later), so it starts Dec 17, 2026. Both are saved in `data/benchmarks/`. Free price sites (Stooq, Nasdaq) turn away GitHub's servers, so they are not used.

Other listings of the same company (TSM and 2330 TT, BABA and 9988 HK, Hong Kong H shares and mainland A shares) are counted as one company. The pairs are in [`listing_links.csv`](listing_links.csv). `collector/listings.py` keeps it up to date at every website build: clear matches (same name once "Inc", "ADR", "Class A" and similar are taken out, or an ADR whose name starts with the same two or more words as the home-market share) are added by themselves and marked "auto"; looser matches only go to `data/status/listing_suggestions.csv` for a person to check; look-alikes that are different companies (Oracle and Oracle Japan, Tencent and Tencent Music) are in [`listing_not_same.csv`](listing_not_same.csv) and are never linked. Tested Dec 16, 2026 from an empty list: 104 of the 185 hand-checked listings found automatically, no wrong links. Fund names in `funds.csv` come from the Nasdaq symbol directory (manual workflow "Fund names"; run it again when funds are added).

State Street's daily files have no dollar value per holding. The website works it out as the holding's weight times the fund's size that day (from State Street's own NAV file for the same date) and marks it as estimated with a dotted underline. Checked Dec 16, 2026: all 1,273 estimated State Street values were within 1% of the stock's price in other funds' files. Values that show as $0 are holdings the fund itself values at zero (Russian stocks since the 2022 sanctions, delisted stocks, unpaid deal rights).

"Bought more" and "sold some" mean the fund's share count of a stock moved 10% or more beyond the fund's own overall move that day. ETFs grow and shrink as investors buy and sell them, which moves every position by the same amount. That part is taken out using the fund's own change in shares outstanding, once a company's timing is known: `insights.learn_offsets` checks, per company, whether today's holdings match today's share change or one or two files back, and trusts it after 3+ days of real money moving with 70%+ matching. Until then the fund's median share move stands in, as before. A day when every holding moved together by 3+ points more than the money explains is shown once as "whole fund" instead of as a change in every stock; a day when a quarter or more of the holdings changed is marked "rebalance" (left out of herding). A day when 60%+ of the holdings moved the same way by 10% or more is also shown as "whole fund", even when the share count lags or the timing isn't learned yet. On such a day a stock that stayed put while the rest moved (often locked-up or private shares, which can't be handed back to a departing investor) is listed as "didn't move with the fund" and not counted as a buy or sale; it counts only if its share count really went the other way. (This came from Alger's ALAI on Dec 17, 2026: the fund shrank 23%, its locked-up Anthropic and private lines didn't, and 12 of them showed as false buys.) A buy while money was leaving the fund, or a sale while it was coming in, is marked "against the flow". The rules are at the top of `collector/site_data.py` and `collector/insights.py`.

## Build-ups and rotation

`collector/buildup.py` (plain Python, no AI) compares each manager-run fund with itself 5 and 20 trading days earlier, so steady buying is caught: going from 1% to 5% of a fund in a month is only about 8% a day, under the 10%-in-a-day rule used elsewhere. It counts **shares**, never value, and splits a position's growth into buying and price. A stock counts as bought only beyond its even share of new investor cash, and as sold only beyond its even share of money going out. Each build is marked by how it was paid for: **rotation** (sold other holdings), **new cash** (nothing much sold) or **own cash**. Rotation counts double cash in the ranking (a first guess), and the two are separate paper-trade signals so the results can settle it. Swap shares are added to the stock's own shares. Themes here go by which theme's funds hold a stock most on average, not by dollars.

Paper-trade signals from it: build-up paid by selling, build-up paid with cash (buying at least doubled the position and added 2%+ of the fund), trimmed down (sold half or more of a position, 2%+ of the fund), and theme build-up and theme sell-down (3+ companies each moved 1%+ of a fund the same way, at least twice as many as went the other way). They need a full 5 or 20 days of files.

### The pretend account being tested: three teams (since Dec 27, 2026)

`collector/votes.py` is the one strategy being tested. **Every other pretend strategy is paused** (`collector/paused.py`): the two trend accounts, combos, baskets and signals make no new pretend trades, but everything they use is still collected and scored every day, and nothing was deleted. Trades that were already open finish. It grew out of the 24-vote account, which was replaced on its first day, before it bought anything (`data/paper/votes_never_filled.csv`).

Three teams buy for three different reasons, because they tend to be good at different times:
- **Strength:** already climbing (beat SPY over a year and 6 months, above its 200-day average), plus half as much for news.
- **Fame:** big outlets keep naming it inside their articles.
- **Managers:** managers act out of character. More buyers than usual, more first-time buyers, bigger bets than usual, positions growing inside their funds.

All of them only buy stocks among the 60% with the most active managers. Each team runs 24 mini-accounts with different settings, so a stock most of them pick is a bigger position. Every 63 trading days the money is split again, and calmer teams get more.

Tested on Feb 2020 to Dec 2026 it beat SPY by about 6.5 points a year (first reported as 21.4% a year against 14.4%), and was ahead in six of the seven years (2023 was a tie). On Dec 28, 2026 the price history turned out to leave out nearly all companies that failed or were bought. With about 2,700 of them added back it was still about 6.3 points a year ahead, but only about 2.4 a year in 2021 to 2023. See [`research/`](research/README.md). Its three parts alone were less steady. 24 sets of random picks from the same stocks all lost to SPY. More than 2,300 mixes were tried and these rules were chosen knowing those years, so only what happens from here counts. If manager reports ran 5 months late, the edge was about half as big, so old reports set off an alarm. Buying a whole area because it was strong, in the news or being bought by managers lost to SPY, and so did buying dips, earnings reactions and heavy trading.

News comes from `collector/company_news.py`, manager numbers from `collector/managers.py` (refreshed every month), alarms from `collector/papercheck.py`, and `tests/stress_votes.py` works out every pick, money split and dollar a second time on made-up markets.

### Testing new ideas

**A second account for comparison** (`collector/pair.py`, since Dec 28, 2026): two teams with half of $12,000 each, evened out every 63 trading days. One owns the 30 stocks climbing most, the other the 30 big companies that spend the most on research for what they cost. In the test it was the best of many tries (7.2 points a year ahead of SPY in 2012 to 2026, ahead in 12 of 15 years), so only what happens from here counts. It doesn't touch the account above. `research/spend_list.py` has to be run about every three months with new company reports; after 8 months without, the account stops deciding and the check turns red.

**A third account** (`collector/trio.py`, since Dec 28, 2026): the same two teams with two helpers. Companies that big outlets write about a lot get a small boost, and the fifth of stocks that take the least place in managers' funds are left out. In the 2012 to 2026 test that gave 8.2 points a year ahead of SPY instead of about 7.1, and the worst 12 months were 13 points behind SPY instead of 31. The helpers were found by looking at those same years. Their list (`data/labels/company_fame.csv`) is made by `research/fame_list.py` about every three months, after new manager reports come in (mid February, May, August, November).

The testing tool, the price history behind it, and a record of everything tried are in [`research/`](research/README.md). Nothing there runs on a schedule or touches the pretend account.

## Trends

`collector/trends.py` (plain Python, no AI) scores 100 topics every trading day and runs one pretend account of $12,000 on them, started with prices of Dec 24, 2026. The topics and their stocks are in `data/labels/topics.csv`; only the `main` stocks count toward a score. **The score** is the share of 32 simple trend rules (8 ways in, 4 ways out, all on the topic against SPY) that say yes, averaged over 5 days. **The account** has 12 equal spots: it buys topics at 60% or more whose price is above its 100-day average and whose line against SPY is above its 50-day average, highest score first, at most 4 from one area, and sells under 40% or at +30%. Empty spots sit in SPY, a sold topic can't come back for 5 trading days, and buying and selling cost 0.15% each. Orders fill at the first close after the tracker had the prices.

It is compared with SPY, QQQ and the average of all 100 topics. That last one is the fair test, because the topics were picked knowing what had already gone up. The page counts **full days**: trading days with a file from every fund tracked by then. **The clock was reset on Dec 27, 2026 and is not running:** day 1 waits until every area of the market is covered, and then `DAY_ONE` in `collector/trends.py` is set to that date. At 90 it is time for the big review. Until then the pretend account keeps running as practice. Don't change the rules before then; add a second account with its own start date instead. `tests/stress_trends.py` runs the whole thing on made-up markets where things break.

### The second pretend account: the whole market, no loners

Added Dec 27, 2026 (`collector/niches.py`), played by the same code with the same score, rules and $12,000. Two things differ: it picks from the **315 trends** instead of the 100 topics, and it doesn't buy a **loner**, a trend that looks good while under 25% of the other trends in its area are ahead of SPY over 3 months. If all of cybersecurity is up, that is a trend; if one niche is up alone, it may be luck or one stock. From July 2025 to Dec 2026, trends with a buy signal were 4% behind SPY 3 months later when they were loners, and 7% ahead when at least 60% of their area was rising too. In the pretend account itself the rule changed little (+74% with it, +75% without), so it is on trial, and those numbers use stocks we already know funds own today. Because two things changed at once, the accounts alone can't say which one did it: `others` and `others_up` are saved for every trend and day in `data/trends/niche_scores`, so the same account can be replayed without the rule. A trend needs 3 US stocks with prices to get a score. The first account is untouched.

### Every owned stock, by trend

`collector/headlines.py` saves headlines from the main publications every 3 hours and matches them to the 315 trends (added Dec 26, 2026; all of 2026 is filled in, and was read again on Dec 27 when the trends went from 130 to 315). It counts three kinds apart: **trend headlines** ("memory chip prices jump"), **company headlines** ("Micron soars") and **name drops** (a company only named inside the article). Most come from GDELT, a free public news index; Bloomberg, FT, New York Times, Washington Post and The Economist come from their own public feeds, since Dec 26, 2026 (some Economist stories go back further). WSJ, Reuters, Barron's, MarketWatch and Axios don't allow automatic reading of their sites. **Reuters, WSJ, MarketWatch, Bloomberg and FT are also read from their own verified Bluesky accounts** (an open network that allows it; added Dec 27, 2026, with all of 2026 filled in). That is what each outlet chose to post, not everything it published, and MarketWatch only posts daily since Dec 11, 2026. Barron's has no working account there. In the counts, never add up one outlet's sources: the same story can be in more than one. The words for each trend are in `data/labels/trend_phrases.csv` and for each company in `data/labels/company_words.csv`; edit them there. It runs apart from the daily run and catches up by itself after a missed one. It doesn't touch the trend score or the pretend accounts.

`collector/trend_list.py` keeps every stock the funds own in one trend, and only stocks they own right now. Every run compares the newest fund files with the log: a stock nobody owned before is **added**, a stock the last fund sold is **sold out**. There are **315 trends in 28 areas**, and Other for one-offs. Until Dec 27, 2026 there were 130: the 100 above, plus 30 broad ones for everything else, so the AI side was split finely and the rest wasn't. That day every stock was read again and the whole market was split just as finely (banks and insurers, drugs, stores, metals and so on). Groups whose stocks move in lockstep were kept together. The typical trend now has 9 stocks. The old homes are in the log: about 2,860 rows that say "the whole market split". Those are left out of "Latest changes" on the page, so real changes aren't buried. Each placement was checked on Dec 26, 2026 against the company's current business description; the `checked` column in `data/labels/trend_homes.csv` says how, and which ones had no description. A second read the same day moved 114 stocks and took off 4 leftovers that weren't stocks. **Tickers:** funds often write a foreign stock's home ticker without its exchange, and the same letters can be a US company: DG is Vinci in Paris and Dollar General in the US. The list shows the exchange (DG FP), and `us_ticker` in `trend_stocks.csv` is the stock's own US ticker, blank when it has none. Use only that one for US prices. A shared ticker alone never places a stock: the official listing or the name has to match too, and the price tracker must not have found a different company under that ticker. A brand new stock with no known home waits under "Needs a trend" with suggestions, because guessing from who owns it was right only about 1 time in 4. To place or move a stock, edit `trend` in `trend_homes.csv` (or add a row). The first pretend account doesn't use this list; the second one does.

## Combos

`collector/combos.py` (plain Python, no AI) looks for several managers' moves pointing the same way, then pretends to buy what they point at for about a month (21 trading days). Twelve rules, fixed on Dec 21, 2026. Six buy the category's ETF: **same stock** (4+ companies bought it within 20 trading days), **same category, different stocks** (4+ buying, at least 3 for each seller), **quiet build** (3+ buying while the ETF is even with or behind SPY), **relay** (a niche company first, then 2+ bigger managers within 30 trading days), **rotation** (2+ companies sold one category to buy another) and **managers against the crowd** (3+ buying while investors pull 1%+ out of the category's funds). Three buy one stock: **same stock** (4+ companies bought it, buy the stock itself), **group favorite** (4+ companies are buying a category and more than half of them, 3 at least, bought the same stock) and **shared holding** (4+ are buying a category and at least 3 out of 4 of them own the same stock). Three test how to weigh a topic fund against a general one (next paragraph). The cutoffs are first guesses. Don't tune them on the results: add a new combo with its own name and start date instead.

**Short trades (since Dec 24, 2026).** Three short trades on one stock, in `collector/dips.py`: **dip buyer** (a manager added 10%+, the stock fell against its category that day, and it is one of the 500 most traded) and **breather** (a manager has 4%+ in it, it had been beating its category for 5 days, then had a down day), and **tug of war** (2 managers added 10%+, another cut it, and an index fund added it, within a month). Each is held 5 trading days and compared with SPY and QQQ. They count from the holdings of Dec 24, 2026. **Baskets** (`collector/baskets.py`) buy a whole group every trading day and hold it 5 days: snap-back, quiet laggard, small-fund favorites, team vote, look-alikes, quiet buying and twin funds. Trades are in `data/paper/baskets.csv`, only added to, with the VIX that day. Every idea, its exact rule and its status are in [`IDEAS.md`](IDEAS.md). `collector/papercheck.py` checks the paper trading on every run and turns the run red if a rule stops recording or a score can't be right. `tests/stress_paper.py` runs the real code on a made-up market where things break (GitHub does this whenever the collector's code changes).

**Topic funds and general funds.** A fund whose `theme` in `funds.csv` is AI and software, Broad tech or Growth and innovation is general; any other theme makes it a topic fund. A topic fund's buying says which stock in its topic is best, not whether the topic is worth owning, so only general funds count toward a category (except that a niche company can be the first mover in relay). For one stock, a topic fund buying in its topic is 1 point, a general fund 2, and a topic fund outside its topic 0; each company counts once per kind and sellers take points away. A stock is in a fund's topic if its label matches or at least 2 other tracked funds on that topic own it. Three groups buy the stock: **both together** (5+ points), **topic only** (3+ companies) and **general only** (3+ companies). The 1 and 2 are guesses; the gap between the groups' results is what should set them.

The ETF for each category is set ahead of time in [`category_etfs.csv`](category_etfs.csv). **Timing goes by when the tracker got the data, never the date on the holdings.** `known_at` is when the last file needed was in hand and the rule fired, and the pretend buy is the first close after that. Data has to be in by 3:30pm Eastern to count for the same day's close, and a stock abroad is bought on a later date, since Asia's day is already over in the US morning (`first_close` in `collector/prices.py`, used by the older signals too). A category trade is compared with SPY and with the average of all the category ETFs over the same days (what a random pick would have made); a stock trade with SPY and its own category's ETF. Dividends are included. A second score leaves early, once half of the companies behind it are selling. Trades are in `data/paper/combos.csv`, which is only added to; rows for holdings before Dec 21, 2026 are practice and not scored.

## Paper trading

`collector/paper.py` runs with the website build every day (plain Python, no AI, no real money). It works out which trading signals fired on each collection day, using only data up to that day, and adds them to `data/paper/signals.csv`. Old rows are never rewritten, so the file is an honest record of what fired at the time. A signal counts once per stock or area in 20 collection days, even if a late file changes its numbers. Each signal is then scored as a pretend buy at the first market close after its data was actually in hand (each holdings file's collected_at; some companies post days late, so there is no hindsight), checked 1, 5, 10 and 20 collection days later against QQQ (SPY before QQQ's prices start). A sell signal wins when the stock does worse than the benchmark. Prices come from the funds' own files; for a stock no fund holds anymore, `collector/prices.py` saves Yahoo Finance daily closes to `data/prices/outside.csv` (Yahoo's chart service answers GitHub; Stooq, Nasdaq, Google and MarketWatch don't, see `data/status/price_probe.json`), and a trade uses one source for both ends. Area signals use the area's theme funds. Index funds are left out of every signal, by each fund's `style` (until Dec 21, 2026 this went by company, and BlackRock's index funds made most of the new buys; those rows stay in the ledger but aren't scored). The Paper trades page shows the results.

Signals: five basic combos (2+ new buyers and no sellers; 3+ buying incl. a Picker; conviction money, net $ 5%+ of holdings from 2+ companies; steady buying on 2+ days; sell setup, 3+ selling and net $ down 5%+), herding (3+ companies buy new within 5 days), big new bet (new position at 2%+), buying against the flow, early before the crowd (3+ manager companies, no index fund), area turning (managers' net dollars flip to in), every new buy (scored by company), exit cluster (2+ companies sell out within 5 days), crowding (40%+ of dollars in funds losing money), and money in while managers sell (by area).

## Keeping good data from the start

Every dataset, its columns, start date and source are listed in [`DATA_CATALOG.md`](DATA_CATALOG.md). Read that first when testing a new idea.

Things the websites overwrite every day are saved as they come, since no free source can rebuild them later:

- **Raw files with fingerprints:** every downloaded file is kept in `data/raw/{company}/{date}/`, and `data/raw/manifest.csv` lists each one with its fetch time, size and SHA-256 fingerprint. A file identical to an earlier one under a newer date is marked as a repeat (the company re-posted an old file). Holdings are filed by the date inside the file, never the download date, and a date already saved is never overwritten.
- **Nasdaq symbol directory:** every day's list in `data/raw/Nasdaq/` (a full copy each month, then only what changed; `collector/archive.py` rebuilds any day exactly), and ticker and name changes against the day before in `data/status/symbol_changes.csv`, so a renamed stock doesn't look like a sale and a buy.
- **Full NAV and shares-out history** for State Street and VanEck funds, back to each fund's start, in `data/fund_stats.csv` (loaded Dec 17, 2026: years of daily money in and out right away). If a company later changes (restates) a past number by more than 0.1%, the old and new values go to `data/status/restatements.csv`.
- **Premium or discount to NAV** (an SEC Rule 6c-11 figure every ETF site must post): State Street's full history file is saved to `data/fund_trading.csv` and shown on fund pages. Other companies' pages still need to be checked one at a time (columns for market price and 30-day median bid-ask spread are ready).
- **Data health** (Signals page): expected days from the New York Stock Exchange calendar (worked out in `collector/health.py`, holidays included), missing days per fund, checks on each newest file (weights near 100%, shares x price vs value, NAV x shares out vs fund size, repeated lines, big jumps in the number of stocks), and each source's status. Problems are listed, never deleted.
- **Mergers** paid in stock are recognized from the holdings themselves ([`collector/mergers.py`](collector/mergers.py)): when a company a fund owns is bought with the buyer's stock, the shares it is handed are not a purchase, and the old company leaving is not a sale. Only shares beyond that count. First one found: Rocket Lab buying Iridium, Dec 17, 2026 (0.4 shares each). Every deal is kept in `data/status/mergers.csv`.
- **Stock splits** are recognized (shares jump by a round ratio while the price moves the other way and the value stays put) and shown as splits, not trades.
- **Index review weeks:** 2 trading days before to 5 after the third Friday of March, June, September and December, plus dates kept by hand in [`index_calendar.csv`](index_calendar.csv) (the Nasdaq-100 reconstitution that adds Anthropic on Dec 21, 2026 is there). Index-fund changes in those weeks are labeled and left out of herding.
- **Private companies:** `company_links.csv` has a `status` column (private, or public since a date).

## How to add a company

One company at a time, tested before it is switched on:

1. **Find the data in a browser.** Read the company's files or data inside the page (never download files to a personal computer). Note the columns, the date, how cash and other non-stock lines look, and where shares outstanding comes from. The starting point for each company is in [`DATA_SOURCES.md`](DATA_SOURCES.md).
2. **Check the date rule.** Work out a price (market value ÷ shares) for a stock or two and compare it with another company's file for the same day. If the company's date is the next trading day, the reader files the holdings under the trading day before.
3. **Write the reader** in `collector/readers/{company}.py` with a `run()` function, using the helpers in `collector/common.py` (`holding_row`, `stats_row`, `save_holdings`, `save_stats`, `save_raw`). Write the source, date rule and shares outstanding method at the top of the file.
4. **Test it offline** with a few sample lines (a stock, a cash line, any swap or other odd line).
5. **Switch it on** by adding its name to `ACTIVE` in `collector/main.py`, push, and run the workflow by hand for that company.
6. **Check the results:** every fund saved, weights add up to about 100%, stocks get real IDs (not `UNMATCHED`), cash and swaps are labeled right, shares outstanding is saved with the right method and margin. Fix anything odd, including adding lines to `company_links.csv` if needed.
7. **Write it down:** update the company's row and section in `DATA_SOURCES.md` and the status table above.

If a site answers with a bot check (Cloudflare "Just a moment...", "Vercel Security Checkpoint", or similar), stop. Don't try to get around it; mark the company as blocked.

## Backlog

Things noted but not done yet:

- **Wake-up task (built Dec 16, check after first use):** `routine/wake-task.xml` is a Windows Task Scheduler task Kaleb imports once. It wakes the computer at 7:57am and 7:57pm every day and runs `routine/keep-awake.ps1` (packed into the task): keeps Windows awake 25 minutes and starts Chrome in the background if it isn't running. Add-on 1.3 checks every 5 minutes and opens its own minimized window when Chrome has none. Needs "Allow wake timers" turned on in Windows power settings. A computer that is fully shut down still can't run it.
- **Check the Chrome add-on's automatic runs:** confirm the daily 8am and 8pm runs upload on their own (first one Dec 16, 8pm). Readers for WisdomTree, Global X and Invesco are still in `collector/readers/` but switched off in `ACTIVE`; they only run through the inbox now.
- **Check the first automatic runs:** confirm the 9pm and morning runs happen on their own and pick up each new file.
- **Janus Henderson share estimates:** once a few weeks of data show the block size the funds add or remove shares in, round the estimate to the nearest block.
- **Alger shares outstanding:** its data page can run several days behind the holdings file. It is saved under its own date; watch how often it updates.
- **Private companies across funds:** OpenAI, Databricks, VAST Data, Apptronik and Disruptive Technology Solutions are grouped in `company_links.csv` (with a display name). Add others as more funds hold the same private company. When a private company goes public, point its line at the listed stock.
- **Skipped on purpose (Kaleb decided Dec 17, 2026; don't suggest again):** daily prices and volume from Massive (Polygon) (Yahoo's free daily prices and volume are used instead since Dec 21, 2026, `collector/market.py`); SEC filings (the SEC refused GitHub, no retest or home-PC job); FINRA short data; new companies Themes ETFs, Defiance and Wedbush (ARK and Tema were ruled out earlier); reading premium/discount and spreads out of the other companies' fund pages (the full text of the pages already downloaded is kept in `data/pages/`, so it can be read later). Index provider announcement pages were not checked either.
- **Signals to check after a few weeks:** that each company's flow timing gets learned (Signals, Fund styles; `timing` in `docs/data/signals/styles.json`), that the first theme-ETF check and SEC share counts ran, and that the fund themes in `funds.csv` look right.
- **State Street and VanEck history:** their NAV history files have daily shares outstanding and net assets back to each fund's start (State Street: 570 to 6,589 days per fund; VanEck: 176 to 5,244). Only the current day is saved now; loading the full history into `fund_stats.csv` would give years of money-in and money-out data right away.
- **Monthly check of estimated shares outstanding** against SEC filings, to see whether the estimates stay within their stated margin.
- **Listing suggestions:** glance at `data/status/listing_suggestions.csv` now and then; add real matches to `listing_links.csv` and look-alikes to `listing_not_same.csv`.
- **Speed:** the stock ID step reads every saved holdings file on each run. That is fine now but will get slow after months of data; it should only look at new files.
- **Website, next steps:** compare any two dates for a fund, stock price history, themes (group stocks into themes once single-stock alerts are working), and trimming `stocks.json` (about 2 MB) if the site feels slow on a phone.
- **Drop box on the web interface** (probably not needed now): the Chrome add-on uploads to `data/inbox/` by itself. Only worth building if a manual fallback is wanted.
