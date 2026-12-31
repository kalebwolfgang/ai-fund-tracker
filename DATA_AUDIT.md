# Data audit for K7 (begun Dec 29, 2026; deep audit Dec 30, 2026)

Nothing has been deleted. Kaleb: keep collecting the daily fund files for now.

## Fixed

**24 real crashes had been read as stock splits and wiped out** (`research/lab.py`), in stocks K7 could buy: GameStop, BlackBerry, Lumentum, Credo, Lattice, Rigetti, Oklo, Hims, Strategy, Cloudflare, MongoDB and others. When a fall was checked against the second price source, the day before was counted too, so a crash right after a jump looked like no fall. Also fixed: one real split that was missed (Cintas, 4 for 1, September 2024) and one wrong price (Five9, October 2022). Checked again afterwards: none of the 24 is left.
**Effect:** K7 +14.4 -> +14.3 a year, score 5.2, worst 12 months 8 behind (same). K6 +13.1 -> +13.0.

- **Five companies looked up under a dead ID number** (Atlassian, Aptiv, Labcorp, Rocket Lab, TE Connectivity moved their legal home), so it seemed no manager owned them and the third account and K7 couldn't buy them. Fixed in `research/fame_list.py` (Dec 30, 2026).
- **The last days of the test's prices are not complete:** each stock's prices end on a different day, on Nov 24, 2026 only 721 of the 1,000 biggest were left, on Nov 11 still 989. The live clues are now taken from the last complete day. The test's last two weeks are a little off for the same reason; no effect on 15 years.

- **Preferred shares and bonds in place of the common stock** (Dec 30, 2026): when a company had several, the test took the one with the most prices, in 1 of 100 looks the wrong one (Citigroup, Ford, AT&T, Prudential in some years). Fixed in `lab.py`.
- **Moderna's jump of 171% on Aug 19, 2026** had been taken for a reverse split. The only such case among stocks that could be bought. Fixed. Together: K7 +14.3 to +14.6, score 5.2 to 5.3, worst 12 months still 8 behind.
- **Prices of stocks K7 owns** would have stopped if every fund sold them. Fixed in `collector/market.py`.

- **Sales read wrong in the reports of Oct 1 to Dec 3, 2026** (Dec 30, 2026): for those weeks the SEC's own figures weren't in yet, so the first amount in the text was taken. Wrong for about 20 of 132 (Palantir US sales 1.94 in place of 2.31 billion, IonQ, Hubbell, Qualcomm's full year). K7's live accounts now use `data/labels/k7_reports.csv` from Oct 1 on. The test still has the old numbers for its last two months, one of its 180 months of deciding; no effect on what it says. Micron's September report was missing ("4th Qtr."), filled in too.
- **Palantir was never a forecast jump** (Dec 30, 2026, found in the deep audit, swapped before the first buy, Kaleb said yes): a leftover of the wrong US sales above. Right numbers: growth 95.9%, forecast 88.4%, so it asked for less, not more. The corrected test's line on Nov 3 was Applied Materials, Astera Labs, Dell, KLA, MACOM, Monolithic Power, then Western Digital: **KLA** takes the place (growth 28.9%, forecast 42.5%; left out before only because its profit figure was missing). For two hours it was Western Digital, before KLA's profit was found.
### The deep audit of Dec 30, 2026 (Kaleb: "i want you to work on all 1-8 right now")

Put right in the live accounts AND in the past test, so that both still follow the same rules:

- **Forecast jumps waiting for the brake were lost** (live only): the code let go of them after 10 days, the test keeps them until the company's next report (126 days at most). Live now does the same (`collector/k7.py`, `new_jumps`).
- **Misread forecasts:** two amounts next to each other in a table were taken for a range (AMD Nov 3, 2026: 13.4 in place of 17 billion; NetApp Dec 1; NXP, Cadence), some weren't found (Celestica). Against 2,678 forecasts once read by hand: same 2,158 to 2,213, wrong 202 to 164.
- **Missing reports:** the reader didn't know the words of Micron ("4th Qtr."), Oracle ("Q3"), Pure Storage ("Third Quarter of Fiscal"): 116 missing quarters became 52. Marvell's growth numbers came from its old company number and were empty; filled in for 2026.
- **Ten big tech companies had no reports read** (SanDisk, Coherent, CoreWeave, Veralto, Lattice, Qnity, Netskope, SailPoint, CACI, and Pure Storage under its new name): 2026 and part of 2025 looked up and saved. They only count for forecast jumps, like every company not read for the test. New ones from now on: their forecasts are written down at once and count after three came true.
- **Companies nobody could pick:** everything with "Trust" in its name was taken for a fund (Digital Realty, Northern Trust, Essex, Vornado, about 80 more); Visa, Berkshire, Constellation and others only say how many shares of each class there are (now added up); in the test, companies with a new number at the SEC after a merger (Disney, Marvell, BlackRock, about 60) had no reports anymore. Still left out: partnerships (Energy Transfer, Enterprise, MPLX).
- **No profit figure:** KLA, IBM, ADP, Coherent and about 80 of the 1,000 biggest leave out the line "operating income". Now worked out as profit before tax and interest. Banks, insurers and real estate still have none, on purpose.
- **Wrong company values:** a spin-off was read as a stock split (Corteva 7 times too big), foreign shares counted one for one (BeOne 13, Zai Lab 10; `data/labels/adr_ratio.csv`), an old count kept too long (Carvana, Brookfield Asset Management, DraftKings). Regal Rexnord and EchoStar were tied to other companies that once had their ticker.
- **Made-up first prices:** 756 stocks started with a price of 1 cent or 1 dollar on the day they got a new number (Sirius 2024, Google 2015, Broadcom 2018, BlackRock 2024). It looked like a rise of thousands of times, so the "too far" rule kept K7 from buying them for three years.
- **News counts:** Nasdaq and the New York Times now count as unknown (their names stand in nearly every story), and so does a giant without one story in a year (AT&T, 3M: the source can't read the name). Not solved: Apple and Amazon count too low, the source often doesn't see that a company is meant.

**What it did to the past test:** K7 +14.6 to +14.1 points a year, score 5.3 to 5.5, worst 12 months 8 behind (same). K8 +18.2 to +18.4, score 5.8 to 6.2, 9 behind (same). K6 +13.3 to +12.4. Not redone in the past: managers' holdings of the companies that came in new, and the small K7 on 2001 to 2012.

**What it did to today's lists:** Climb Visa in, Hasbro out; Research CNH in, Remitly out; Recipe Marvell in, Texas Instruments out, and with that its heat fell from 30.7 to 24.6, just under the brake.

- **The open copy of the filings used for the test stopped on Dec 4, 2026.** The daily reader uses another one.

### Better data from now on (Dec 30, 2026, evening; Kaleb: "I want to fix all of those", the formula stays as it is)

- **Company reports were three months old.** The open copy gets a whole quarter at once and stopped at Sep 30, 2026, so about 5,900 newer reports were missing, among them nearly all of the summer quarter. A newer copy on the same site goes to Dec 23 (`collector/filings.py`). Where both have a report they agree on 99 of 100 numbers; where not, the old one often took a part of the sales for all of them (Humana, half a year: 2.7 in place of 64.5 billion). Effect on the lists of Dec 29: Research Autodesk and BorgWarner in, CNH and Immunovant out; Votes Arista and Super Micro in, Intel and Nvidia out, and its heat goes over the brake. Nothing else. The first buys (close of Dec 30) were made with the older reports and stay; the accounts pick it up at their next checks.
- **The SEC answers us now** (Dec 30, 8pm, with a real contact address): what was filed after the copy was made is asked of it directly, so a report is there the next Saturday at the latest. 24 share ratios of foreign papers (how many shares one ADS stands for) were read from the front pages of yearly reports there; open are ING, EHang, Sumitomo Mitsui and Zepp.
- **Traps in the newer copy, put right:** reports of utilities and others filed together with subsidiaries stand under a subsidiary (Duke, Southern, NextEra, Prologis); for companies with several share classes it gives one class as if it were all (TKO, Interactive Brokers).
- **Share counts** are checked against the front page of the report. Put right that way, for example: Occidental 1,000 in place of 1,230 million, RGA 65 in place of 85. DraftKings is 483 in place of 889: its class B has votes only.
- **Every stock of our list** that trades on the NYSE or Nasdaq now has a row (`data/labels/all_companies.csv`), also about 300 foreign and new companies that had nothing. Who still misses what, and why: `data/status/missing.csv`.
- **Six stocks nobody could pick:** Berkshire, U-Haul, Moog, Greif, Brown-Forman and HEICO's class A stood as BRK/B in the lists and as BRK-B in the prices, so they never found each other. Changes no pick of today. Imperial Oil only has its price from Toronto and is still left out.
- **Prices** are compared with the fund companies' own files every day. First look: of about 1,000 stocks a day at most 2 are off by more than half a percent.
- **Press releases:** all 151 whose official report is out have the same sales (within 3%).
- **An odd number stops a purchase** until something else says the same (`collector/pickcheck.py`). Only the stocks of the NYSE (with NYSE American) and Nasdaq can be bought (Kaleb). That leaves out five that moved to the Texas Stock Exchange: Energy Transfer, Cullen/Frost, Dillard's, International Bancshares, Origin (OBK).
- **The accounts are worked out twice** every Saturday, the second time with separate code, and the last decisions are made again (`collector/rebuild.py`). First try: the same to 2 cents, 15 of 15 lists the same.

## Fine

- Prices 2010 to 2026: no doubles, no zero or empty prices. Missing days are only bank holidays.
- Manager filings: every quarter since 2013 there, no doubles. Developers' talk: no month missing.
- Report numbers: 240 tech companies, 10,580 reports, none twice.

## Open

| What | How bad |
|---|---|
| Prices for the tests end Nov 27, 2026, company numbers Sep 30, 2026, developers' talk August 2026 | Only the test. The live accounts get theirs by themselves: company reports every day, everything slow every Saturday |
| No news at all June 14 to July 1, 2025 (18 days), and 6 single days before | Small, it hits all companies alike |
| About 10 old sales numbers misread (DST, 3D Systems, Match 2010 to 2011, and a few more) | Small |
| 52 gaps where a company's quarterly report is missing, in 38 companies (116 before Dec 30, 2026) | Small |
| Doximity, November 2022: our jump is +46%, the second source says +10% | One stock |
| Second price source starts 2018 and has no dead companies: older splits rest on share counts alone | Can't be checked for free |

## What K7 reads (traced while it ran)

| Folder | MB | K7 reads |
|---|---|---|
| `data/long` | 223 | 165: prices, company numbers, manager filings, news counts, developers' talk, tech reports |
| `data/outside` | 133 | 45, but only for clues that K7 doesn't trade on |
| `research/data` | 74 | 39 |
| `data/raw`, `holdings`, `pages` and the rest of the daily fund files | about 85 | nothing |
| `docs` (website) | 35 | nothing |
| `data/headlines` | 34 | nothing (K7's news counts are in `data/long`) |
| `data/market` | 26 | nothing |

28 of 488 research scripts are needed. The older pretend accounts, trends, combos, baskets and signals are not part of K7. The live accounts do use `data/market`, `data/headlines` and `data/sec_funds`.
