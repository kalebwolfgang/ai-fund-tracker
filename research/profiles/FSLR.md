# First Solar: how it talks, and what came next

68 quarterly reports, 2010-02 to 2026-10, read by hand with the returns hidden; the clues were fixed first (`research/cards.py`). Card: `data/labels/report_cards/FSLR.csv`. Returns against SPY, from the first close after the report. Part of tech batch 7 (`research/tech_cards.py`).

## Its normal voice
- **It talks about factories, orders and technology, not about the quarter.** "Progress" is its favourite word.
- The money swings wildly with when big projects are sold, so growth jumps between -50% and +100% and says little.
- **Plain about trouble:** "impacted by an aggressive competitive environment" (February and May 2012), "the sale was delayed" (August 2013), "Despite our reported loss" (February 2020), "a very challenging year" (February 2021).
- Its one burst: "tremendous execution" (October 2015). It only forecasts whole years.

## The clues
| Clue | With it, next year | Without | Ahead of SPY | Reports |
|---|---|---|---|---|
| Words weaker than its own last 4 | +24 | -7 | 64% / 28% | 25 of 61 |
| Trouble mentioned after a quiet stretch | +39 | +2 | 67% / 39% | 6 of 62 |
| Sales growth 5+ points slower | +12 | +1 | 55% / 31% | 29 of 61 |

- Weaker words before mid 2015: +9 against +3. Since then: +31 against -12.
- The average year after a report: +5, the typical one -6.

## Winners and losers
Its 10 best next years came after a mood of 0.9, sales growth of 1% and a year of -31 against SPY; its 10 worst after 1.1, 29% and +5.
