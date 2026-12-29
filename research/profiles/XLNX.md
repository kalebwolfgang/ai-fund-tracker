# Xilinx (bought by AMD in 2022): how it talks, and what came next

49 quarterly reports, 2010-01 to 2022-01, read by hand with the returns hidden; the clues were fixed first (`research/cards.py`). Card: `data/labels/report_cards/XLNX.csv`. Returns against SPY, from the first close after the report. Part of tech batch 7 (`research/tech_cards.py`).

## Its normal voice
- **It praises its newest chips.** When the whole quarter was weak, the newest product line was "exceptionally strong". Praise for a product here usually means the rest was not good.
- The real top words: "an exceptional quarter" (July 2010), "exceptional on many fronts" (July 2013), "truly an exceptional year" (April 2019).
- **It says what hurt:** "weaker than expected business conditions" (October 2011), "disappointing sales" (January 2015), "a challenging quarter" (January 2020).
- It lands very close to its own forecast, over and under.

## The clues
| Clue | With it, next year | Without | Ahead of SPY | Reports |
|---|---|---|---|---|
| Words weaker than its own last 4 | -2 | +12 | 38% / 77% | 16 of 42 |
| Trouble mentioned after a quiet stretch | -8 | +8 | 25% / 64% | 4 of 43 |
| Beats its forecast by much less than usual | +0 | +11 | 50% / 68% | 16 of 38 |
| Forecast means 10+ points less growth | -4 | +9 | 50% / 64% | 6 of 39 |
| Sales growth 5+ points slower | +8 | +6 | 71% / 57% | 14 of 42 |

- Weaker words before mid 2015: -4 against +3. Since then: +0 against +18.
- The average year after a report: +7, the typical one +6.

## Winners and losers
Its 8 best next years came after a mood of 1.5, sales growth of 7% and a year of -4 against SPY; its 8 worst after 1.4, 16% and +32.
