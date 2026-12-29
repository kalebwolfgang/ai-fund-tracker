# F5: how it talks, and what came next

68 quarterly reports, 2010-01 to 2026-10, read by hand with the returns hidden; the clues were fixed first (`research/cards.py`). Card: `data/labels/report_cards/FFIV.csv`. Returns against SPY, from the first close after the report. Part of tech batch 7 (`research/tech_cards.py`).

## Its normal voice
- **It reads like a list of facts:** which region, which product, how many percent. Strong and weak parts stand side by side in the same quote.
- "Very strong" twice, in July and October 2021. The top words are new: "another outstanding quarter" (July 2026) and "an exceptional fiscal year" (October 2026).
- **Honest about slowdowns:** "revenue growth slowed" (October 2012), "significantly below our expectations" (April 2013), "slower than expected revenue growth" (January 2015), "fell short of our expectations" (July 2017).

## The clues
| Clue | With it, next year | Without | Ahead of SPY | Reports |
|---|---|---|---|---|
| Words weaker than its own last 4 | -5 | -3 | 46% / 37% | 26 of 61 |
| Trouble mentioned after a quiet stretch | -9 | -4 | 17% / 43% | 6 of 62 |
| Beats its forecast by much less than usual | -3 | -2 | 43% / 42% | 21 of 54 |
| Sales growth 5+ points slower | +2 | -6 | 50% / 38% | 16 of 61 |

- Weaker words before mid 2015: -12 against -11. Since then: +1 against -1.
- The average year after a report: -2, the typical one -7.

## Winners and losers
Its 10 best next years came after a mood of 1.0, sales growth of 6% and a year of +9 against SPY; its 10 worst after 1.4, 13% and -2.
