# Linear Technology (bought by Analog Devices in 2017): how it talks, and what came next

28 quarterly reports, 2010-01 to 2017-01, read by hand with the returns hidden; the clues were fixed first (`research/cards.py`). Card: `data/labels/report_cards/LLTC.csv`. Returns against SPY, from the first close after the report. Part of tech batch 8 (`research/tech_cards.py`).

## Its normal voice
- **The same letter 28 times.** The boss opens with where sales landed inside the forecast ("high end", "midpoint", "low end"), then which customers were strong, then the next forecast.
- **It warns a quarter ahead:** "we expected a difficult second fiscal quarter" (January 2013), "we expected a difficult September quarter" (October 2015).
- "Extremely pleased" (April 2010) and "another successful quarter" (April 2015) are as loud as it gets.
- A very exact forecaster: within 2% of the middle every quarter but the rebound of 2010. The October 2016 report is missing.

## The clues
| Clue | With it, next year | Without | Ahead of SPY | Reports |
|---|---|---|---|---|
| Words weaker than its own last 4 | +3 | -3 | 50% / 33% | 10 of 22 |
| Beats its forecast by much less than usual | +1 | +0 | 55% / 38% | 11 of 19 |
| Forecast means 10+ points less growth | -2 | +0 | 40% / 41% | 5 of 22 |
| Sales growth 5+ points slower | +0 | -1 | 40% / 41% | 5 of 22 |

- Weaker words before mid 2015: -6 against -3. Since then: +23 against +nan.
- The average year after a report: -2, the typical one -4.

## Winners and losers
Its 8 best next years came after a mood of 0.4, sales growth of 0% and a year of -6 against SPY; its 8 worst after 0.6, 14% and +1.
