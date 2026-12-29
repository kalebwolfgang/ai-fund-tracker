# Texas Instruments: how it talks, and what came next

84 quarterly reports, 2003-04 to 2026-10, read by hand with the returns hidden; the clues were fixed first (`research/cards.py`). Card: `data/labels/report_cards/TXN.csv`. Returns against SPY, from the first close after the report. Part of tech batch 1 (`research/tech_cards.py`).

## Its normal voice
- **Since 2013 almost no opinion.** The same sentences every quarter, with only the demand words changing: "strong", "slowed", "weakness", "stabilizing". That makes it the easiest to read.
- **It names each market**, so its reports say how factories, cars, phones and data centers are doing, for everybody.
- It called its own downturns plainly: "demand for our products slowed across most markets" (October 2018), "expanding weakness across industrial" (October 2022).

## The clues
| Clue | With it, next year | Without | Ahead of SPY | Reports |
|---|---|---|---|---|
| Words weaker than its own last 4 | +5 | +6 | 59% / 64% | 27 of 77 |
| Trouble mentioned after a quiet stretch | +9 | +5 | 67% / 61% | 9 of 78 |
| Beats its forecast by much less than usual | +2 | +8 | 60% / 67% | 30 of 72 |
| Forecast means 10+ points less growth | +6 | +5 | 64% / 62% | 11 of 74 |
| Sales growth 5+ points slower | +2 | +8 | 48% / 72% | 29 of 76 |

- Weaker words before mid 2015: +8 against +4. Since then: +3 against +7.
- The average year after a report: +5, the typical one +5.

## Winners and losers
Its 13 best next years came after a mood of 0.8, sales growth of 5% and a year of -11 against SPY; its 13 worst after 0.7, 0% and +11.
