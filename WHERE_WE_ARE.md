# Where we are (Dec 30, 2026)

**Start here.** One page on what we have, what we learned, what is open and how to go on. Details and every number: [`research/README.md`](research/README.md). Ideas and what was dropped: [`IDEAS.md`](IDEAS.md). Nothing here is investment advice, and all money is pretend money.

**The dream:** 10 points a year ahead of SPY, a score above 3.5, never more than 5 behind over 12 months.
(Score = the average quarterly lead against how much it jumps around, times the years. Above 3 is rarely luck for ONE try. After thousands of tries it can be.)

## The best strategy so far: K7

Made official by Kaleb on Dec 29, 2026, 9:45pm. As an equation: [`K7_FORMULA.md`](K7_FORMULA.md). K7 = K6 + two rules: never buy what already ran too far, and let winners grow.

**Runs on $12,000 of pretend money since Dec 30, 2026** (`collector/k7.py`, ledgers `data/paper/k7.csv`, `k7_continued.csv` and `k7_jumps.csv`), and is what the website shows. First orders decided on the Dec 28 closes, filled at the Dec 30 close (decided again that morning, before anything was bought, with the full list of companies and the correct reports). Checked against the test on Nov 11, 2026, both with the news and manager reports of that day: 25 of 30 climbing, 27 of 30 research, 9 of the recipe's 10 and 8 of the votes' 10 are the same; most of the rest are close calls. Since Dec 30 it also knows the about 95 of the 1,000 biggest companies that no tracked fund owns (`data/labels/k7_more.csv`). It took over the six forecast jumps the test held since Nov 10 (until about May 13, 2027): Applied Materials, Astera Labs, Dell, KLA, MACOM, Monolithic Power. The first orders were decided once more at 2:39pm on Dec 30 with everything the deep audit put right, still before anything was bought (the replaced ones: `data/paper/k7_never_filled.csv`). **Decided once more at 9:15pm and one last time at 10:15pm that day (Kaleb: "update today's 4 portfolios with what they should be"), with the news counted right** (`collector/redo.py`): from the same Dec 29 closes, filled at the same Dec 30 close, before any newer price existed, so nobody gained or lost by it. Every replaced row, with time and reason: `data/paper/k7_replaced.csv`. The recipe came out just over the brake's line (25), so in the Fresh accounts half of its money waits in banks and industry. **At 10:25pm every small account of the Continuations checked its list on that first evening too (Kaleb: "from day 1, not waiting until next date to readjust")**: what is still good enough stays, the rest went at once; their own dates go on as before. `python -m collector.amounts` works out from the lists what everybody should own on the first day: all four agree. Three start days a part, not seven.

**Two accounts since Dec 30, 2026 (Kaleb, 12:16am), $12,000 each from the same close:** **K7 Fresh** buys everything new. **K7 Continuation** takes over what the tested K7 owned on Nov 11, 2026 (the last day the test's data is complete, `research/k7_continue.py`), brought up to the start with the live code. The question: does a fresh start do what we predicted? On 52 past start days, points ahead of SPY after 3, 6 and 12 months: fresh +2.4, +5.2, +13.0; kept running +2.9, +6.1, +13.9 (`research/k7_fresh.py`, without the forecast jumps). Found on the years the rules were made on, so real numbers should be lower. The site puts real next to predicted. About 74% of the money is in the same stocks; the biggest gaps are Micron and AMD, only in Continuation.

**And K8 since the same close (Kaleb, Dec 30, 12:11pm: "lets run 4 versions at the same time"), until Mar 30, 2027, no rule changes before that.** K8 = K7 + 5% extra on stocks that are on Climb's 30 AND on Research's 30 or Votes' 10, only the half that beat SPY most over 6 months, eight at most (`collector/k8.py`, ledgers `data/paper/k8.csv`, `k8_continued.csv`; test and limits `research/k8/PLAN.md`). K8 Fresh and K8 Continuation use K7's own ledgers for everything else, so K8 less K7 is what the rule is worth. On 52 past start days K8 was only 0.7 points ahead of K7 after 3 months (from 3 behind to 8 ahead): three months show whether all four do what they should, not which is better. On 2001 to 2012 the rule added almost nothing.

| 2012 to Nov 2026 against SPY | Points a year | Score | Worst 12 months |
|---|---|---|---|
| **K7** | **+13.6** | **5.1** | **9 behind** |
| **K8** (K7 + doubling down) | +17.2 | 5.8 | 10 behind |
| K6 (before) | +12.4 | 5.1 | 11 behind |
| Third account's rules alone (runs on pretend money since Dec 28, 2026) | +8.2 | 3.3 | 13 behind |
| **What to honestly expect of K7 on new days** | **about +5** (was +8 until the test on 2001 to 2012) | about 2 | 30 behind is possible |

**K7 and K8 are from Dec 31, 2026, 0:30am, with research spending under all its names, 86 more newsrooms and developers' talk to this month** (`research/README.md`, "Research label, news, developers' talk"; at 10pm, before that, 13.4, 5.1, 9 and 17.2, 5.8, 9; in the afternoon 14.1, 5.5, 8 behind and 18.4, 6.2, 9 behind; at 9pm, with headlines but not yet every company, 14.2, 5.2, 10 and 18.4, 5.8, 10. The tests of `research/k9` are on the 9pm counts). The live weekly job counts the same way. **The others are from 2:45pm that day, after the deep audit** ([`DATA_AUDIT.md`](DATA_AUDIT.md)); before it K7 said +14.6 and 5.3, K8 +18.2 and 5.8. Older tables and the research notes still have the old ones. K7's last two years were also run with a second source of prices: 46.1% a year against 45.4% in the test. Ahead in 14 of 15 calendar years (2022: 1 behind). Money day by day: `research/k7_curves.csv.xz`. What it held on the last day of our data: `research/k7_holdings.csv`. Both are made by `research/k7_today.py`.

### The rules, exactly

Everything is looked at every 21 trading days, bought a day later, 0.15% on whatever is traded. The parts are evened out every 63 trading days.

1. **Half: the third account's rules** (`collector/trio.py`). From the 1,000 biggest US companies: 30 climbing most against SPY (last year and half year, above the 200-day average) and 30 spending most on research for their price, half each. A stock stays while it is in the best 90. Being named often by big outlets counts a quarter as much. The fifth that takes the least place in the funds of managers who pick is not allowed.
2. **A quarter: Kaleb's recipe.** 10 of the 100 biggest tech companies of that day, kept while in the best 25. Average of four places: trend (how far above the 200-day average), news (how often named), funds (money in it, and more managers buying than selling), report (last beat of its own forecast against its usual, growth less the growth before, growth its forecast means less growth now). Reports are read by a script (`tech_numbers.py`), no AI.
3. **A quarter: the votes.** The 10 big tech companies that most of our ten lists hold at once: climbing 30, research 30, the recipe's 10, and the best 10 by each of trend, climb, sales speeding up, profit going up, research, news, developers talking. Ties by the recipe's place. Kept while in the best 25.
4. **The brake, for 2 and for 3 apart.** When its own ten stocks are on average more than 25 points ahead of SPY over 126 trading days, half of its money waits in the bank rule and the industry rule (`research/swarm/finance.py`, `industry.py`: money earned year after year, cheap for it, fewer shares or buybacks), until they no longer are.
5. **Extra bets.** A company among the 100 biggest tech companies whose operating profit on assets is in the better half of the 1,000 and whose own forecast means growth of 15% or more, at least 10 points above what it just had, gets 5% of all money for 126 trading days, bought 5 days after the first close with the report. Not if its assets grew more than 60% in a year (a takeover). At most 6 at a time, the money comes evenly from everything else. None is bought while the recipe is hot (rule 4); one whose report is still the newest is then bought 5 days after it has cooled off. (The live code let those go after 10 days; put right on Dec 30, 2026.)
6. **Not what already ran too far (new in K7).** A stock that did 4.5 times SPY or more over 3 years can't be bought by the climbing team, the recipe or the votes. One already held may stay. (Not for the research team and the forecast jumps: not tested there.)
7. **Winners may grow (new in K7).** In the recipe and the votes the ten stocks are no longer set back to equal money every month. Stakes run with the price, new stocks share what sales bring, none over 25% of its ten.

## What we learned

**Works (in our tests):** climbing stocks with research behind them; tech picked by trend, news, funds and reports together; a brake when the own ten stocks run hot; a forecast jump at a company that already makes good money; the stocks where several lists agree; outside tech only "earns well, is cheap, buys back its shares", and only a little.

**Doesn't:** the VIX and the fear/greed index, as a brake or any other way (141 versions; after a scare K7 made more, not less); spotting the big trends as such (38 of 58 seen early enough, but only 1 alarm in 40 became one, and no clue tells them apart); stop losses and selling after a crash; reading the reports of all 3,000 companies; one rule for each area outside tech (3 of 5 failed on unseen years); jumps of sales, margins or forecasts outside tech (9,026 releases read); "good company" by the level of its numbers (getting better counts, not being good); smaller stakes in wild stocks; cash when the market falls; a switch when tech trails; more pieces piled up; **choosing the best mix by its past: worth nothing** (803,812 mixes, `everything.py`).

**To be watched on new days, not proven:** waiting until a third of a company's industry shows a jump too (Kaleb's idea; the lead of a sales jump in tech doubled, and for memory chips it said so around June 1, 2025, before the big run).

What came of studying losers and winners: buying what already ran 4.5 times SPY brings big losers (`no_old.py`), and trimming winners every month costs (`winners.py`). Both are in K7.

**Is K7 just recent tech? Partly** (`research/old_years.py`). A smaller K7 (no news, managers, company numbers then) made +4.3 a year on 2001 to 2012, score 1.0, 31 behind at worst, only 1.7 better than random picks; the same one on 2012 to 2026 +8.8, 6.9 better than random. Great in 2003 to 2007, bad from 2008 to 2012. The real K7 made +10.2 a year up to 2022 and +26.4 since 2023.

**Is K7 really that strong? Yes in the past, on few stocks** (Dec 30, 2026, `research/k9/`, plan written first). Random picks from its own lists make +1.6 a year against +14.2. Without its 10 best stocks it is +6.6, without 20 +4.0; NVIDIA and Micron are about 70% of the lead. After taxes roughly 21.6% a year against 13.3% for SPY. 18 changes from an outside critique (votes by kind, a smarter too far rule, steadier climb, research that pays, company health, other brakes) and 960 mixes: none passes. Fewer pieces make about the same money, but far bumpier. No K9.

**Weak spots of K7** (stock counts measured on K6): about 62% tech. No shelter: it falls with the market or more (2022: -27%, SPY -24%; spring 2025: -27%, SPY -19%; summer and fall 2026: -15%, SPY -3%). One stock can grow to about 14% of all money, and without the 10 best stocks of all years letting winners grow brings nothing. Ten stocks make about two thirds of the lead. All rules were found on the same years they are judged on.

**Mistake found on Dec 29, 11pm, and put right:** 24 real crashes had been wiped out as stock splits (`DATA_AUDIT.md`). K7 went from +14.4 to +14.3, K6 from +13.1 to +13.0. Tables older than that are from before the fix.

**Mistakes found earlier on Dec 29 and put right:** companies in the reading list only because they grew later (now only those among the 100 biggest that day count); cut industry codes in several scripts; a reader that missed forecasts (Micron, NXP and others), which had made K6 look better (5.3 instead of 4.8 before the "none while hot" rule). Older sections of the notes say so where it matters.

## What runs, what doesn't

- **The ranking of every stock** (`collector/ranking.py`, page Ranks on the website, Kaleb Dec 30, 9:35pm): one score per stock, a buy line at 70 and a hard line at 40 where no list keeps it anymore. Every evening the four lists are also written down in `data/paper/k7_ranks.csv`, never changed.
- **At the review on Mar 30, 2027 (Kaleb): what would checking more often have done?** Play K7 with checks every day and every week from `data/paper/k7_ranks.csv` and compare. On 2012 to 2026 (`research/k9/how_often.py`): every 3 trading days +14.4 a year, score 5.5; every 6 +14.4, 5.4; every 21 as now +14.2, 5.2; every 63 +13.7, 5.0. Taxes not counted. **Also compare Kaleb's cut rule** (10:17pm): monthly buying, but every day a stock that was under 40 points for 5 trading days is sold, under 35 at once. On 2012 to 2026 (`research/k9/cut.py`): +14.0 a year instead of +13.4, score 5.2 instead of 5.1, worst 12 months 10 behind instead of 9: a small gain that could be luck. **And his heavy volume rule** (10:43pm: "put this on the march list"): a stock that falls 5% or more against SPY on a day with 3 times its usual volume (the 63 days before) is sold at the next close, the money goes into the next best. On 2012 to 2026 (`research/k9/pe_volume.py`, volume only from 2018 on and mostly living companies): +14.0 a year, score 5.1; together with the 40-point rule +14.4, 5.1; K7 +13.4, 5.1. Selling on any 5% fall: +8.6. To compare in March: alone, and with the 40-point rule. P/E is not on the list: it hurt nearly everywhere.
- **K7 Fresh, K7 Continuation, K8 Fresh, K8 Continuation** (`collector/k7.py`, `collector/k8.py`): on pretend money since Dec 30, 2026, on the website, first review Mar 30, 2027.
- The first account (`collector/votes.py`), the second (`pair.py`) and the third (`trio.py`) still run on pretend money, but no page shows them anymore.
- The daily fund holdings keep being collected (Kaleb, Dec 29: not to be stopped; idea: our own manager reports from them).

- **Checks that run by themselves since the evening of Dec 30, 2026** (`DATA_AUDIT.md`, "Better data from now on"): prices against the fund files (daily), every number behind a pick before it is bought (`collector/pickcheck.py`, what was passed over: `data/status/held_back.csv`, where each number came from: `data/paper/picks_sources.csv`), who is missing what (Saturdays, `data/status/missing.csv`), all four accounts worked out a second time (Saturdays, `data/status/rebuild.json`). The formula is the same.

## Open

1. **Done Dec 30, 2026: new company reports are read by themselves every day** (`collector/reports.py`, from an open copy of the filings on huggingface.co that is added to twice a day). Forecasts come out as in the test (387 of 389), sales are read from the income table and only used when they can be checked. If the copy stops, the alarm says so. **Also since Dec 30: the slow data makes itself every Saturday** (`collector/slow.py`, `.github/workflows/slow-data.yml`): news counts, managers' funds, company sizes, research spending, sales speeding up, talk, where money waits, and new big tech companies whose reports get read. No AI. On Nov 11, 2026 it gives the same numbers as the big research files (places 0.97 to 1.00 alike), and K7's lists match the test better with it (Climb 25 of 30, before 21). A file that looks wrong is refused, the old one stays, the run turns red and GitHub sends an email. If anything gets too old K7 stops deciding and says so on the site. `collector/papercheck.py` also checks that both accounts really bought what was on their lists. The open copy of company numbers gets a whole quarter at a time (now up to Sep 30, 2026, the next one is expected in January); new results in between come from the daily report reading. Hacker News counts end in Aug 2026 until that copy goes on. Not automatic and can't be: the Chrome add-on for WisdomTree, Global X, Invesco and Neuberger Berman (needs Kaleb's computer on; K7 doesn't use it).
   **Company reports come from a newer open copy** (`collector/filings.py`, to Dec 23, 2026). **Everything filed after that comes from the SEC itself**, by its rules and with a real address in the hidden setting `SEC_CONTACT` (since Dec 30, 2026, 8pm; the no-reply address was why it had refused). Checked: 272 of 272 numbers both have are the same. If the SEC ever says no, that step is left out and `data/status/filings.json` says so. Put right that evening: Apple, Amazon and other giants got too few news stories (the source misses the company); the fix is done and tested in the past data (`research/gather/news_names.py`, every day since 2013 counted again, K7 and K8 run again). In the live weekly job (`collector/slow.py`) since Dec 30, 2026, 9pm, with Kaleb's yes. The four accounts were decided again with it the same evening, Continuation from the test run again with the right news.
2. Older years: done for a smaller K7 (above). News, managers and company numbers before 2009 are still missing.
   Tested on Dec 30, 2026, 1am: the VIX and fear/greed in K7, 141 versions (brakes, leaning in, single stocks, forecast jumps, combinations). None helps in both halves, best no better than luck. Then turned round (high VIX = confidence, low = caution), 56 versions: none passes. Caution when it's low costs; more money in when it's high has a weak hint (+0.8 a year against the same money always in, all of it since 2019). No K8 (`research/mood/PLAN.md`).
3. The group signal next to it, only watched.
4. On hold: Wall Street estimates (a new source, needs Kaleb's yes). Pinned: YouTube headlines. On the shelf: H-1B visas (Kaleb: won't last, a bet on big tech).
5. Small repairs: misread share counts (Vocus, Skillsoft, Micropac). Done Dec 30: Disney, BlackRock, Marvell, Coherent, Cigna, Chubb, Johnson Controls and about 55 more are found again (they had a new number at the SEC after a merger); the past test still misses them. Done in the deep audit of Dec 30: Visa, Berkshire, Constellation Brands (shares added up from their classes), Digital Realty, Northern Trust, Essex and about 80 more whose name says "Trust". Left out on purpose: partnerships (Energy Transfer, Enterprise Products, MPLX).
6. **K8 is live** (above). Not taken: owning ONLY stocks on Climb, Research and Votes (`research/all_three.py`: 33.0% a year against 29.0% for K7, but one stock on average, score 2.7, worst loss -49%); sales growth as a helper (good since 2012, failed on 2001 to 2012); 128 on/off switches by market state (none passes).

## How Kaleb wants it done

- The live accounts are not changed and no pretend account is started without a clear yes. No new data source without a yes.
- A new idea is tested by itself **and** crossed with everything we already have.
- Write the plan down and push it before the run. Say how many versions were tried. Tell bad results as plainly as good ones. An idea has to work in the older and the newer years and beat random picks.
- Only what was public that day. Plain Python, no AI in anything that runs daily.
- Don't sit waiting on long downloads; find a faster way.
- Short answers in plain words. Everything important goes into this repo, nothing lives only in a chat.

**Limits of the data:** never go around a block (the SEC's own site refused us on Dec 29, 2026, when we gave a no-reply address, and answers since Dec 30 with a real one; at most 5 questions a second; release texts come from an open copy on huggingface.co). FINRA's numbers may not be passed on: nothing for single stocks here, they stay in Kaleb's private repo. Trades of members of Congress: no commercial use. Kenneth French's data: only our own results. Open Source Asset Pricing: keep the credit (CC BY 4.0).

## Building it all again in a new chat

The scripts use big working files in `/tmp` that are not in the repo (about 19 GB) and are gone when a session ends. Everything they are made from is here. Run in `research/`, with `PYTHONWARNINGS=ignore`, gcc installed, in this order (done from an empty machine on Dec 29, 2026, 9:30pm, in about 15 minutes, same numbers; `lab.py` needs about 7 GB of memory; without Kaleb's private short numbers one clue in `jumps.py` stays empty, K6 doesn't use it):

| Step | Makes |
|---|---|
| `LAB=wide python all_buckets.py features` | the 147 numbers for every stock |
| `python all_in.py prep`, then `LAB=wide python all_in.py line_up` | returns, sizes, the 1,000 biggest of each day |
| `python talk.py features`; `python new_combos.py prep visas`; `python new_combos.py prep contracts` | developers' talk, visas, contracts |
| `python swarm_bench.py prep` | the packs for the bank and industry rules |
| `python when_behind.py` | the money curves of all building blocks |
| `python autopsy.py` | the lists of the third account and the recipe |
| `python neighbors.py` | the 8 neighbors of every company |
| `python jumps.py` | all sales and forecast jumps |
| `python k6_today.py` | K6: holdings and curve (should say +12.4, 5.1, 11 behind) |
| `python k7_today.py` | **K7: holdings and curve** (should say +13.6, 5.1, 9 behind) |

Then any test script runs by itself: `repair.py`, `fresh_combos.py`, `votes_break.py`, `two_scores.py`, `jumps_final.py`, `margins.py`, `five_fixes.py`, `everything.py`, `jumps_other.py test`. New release texts: `gather/release_text.py` (huggingface.co, `*.huggingface.co` and `*.hf.co` must be allowed in the Claude settings under Capabilities).

## The day in order (Dec 29, 2026)

Reports of 96 tech companies read by hand; Kaleb's recipe; the kitchen (8,190 mixes); 144 more tech companies by script; five helpers outside tech; the shock absorber; the autopsy of every fall and the hot stocks brake; eleven new combos and the votes; looking back at memory chips; two scores and the neighbors; sales jumps crossed with everything (K6); margin jumps and the group, with two mistakes put right; the report card; five fixes; everything in one pot; forecasts outside tech; the trend rider, why big losers come up, K6 without old climbs, and K6 without trimming; K7, and a smaller K7 on 2001 to 2012. Each has its own section in `research/README.md`.
