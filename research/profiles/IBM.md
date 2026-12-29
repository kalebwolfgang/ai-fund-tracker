# IBM: how it talks, and what came next

100 quarterly reports, 2002-01 to 2026-10, read by hand with the returns hidden; the clues were fixed first (`research/cards.py`). Card: `data/labels/report_cards/IBM.csv`. Returns against SPY, from the first close after the report. Part of tech batch 1 (`research/tech_cards.py`).

## Its normal voice
- **Praises the pieces when the whole shrinks.** From 2013 to 2019 nearly every quote is about "strategic imperatives", cloud or "higher value", while total sales fell in most quarters.
- Openly bad five times: April 2002, April 2005 ("difficulty closing transactions"), April and October 2013 ("fell short on revenue"), October 2014 ("disappointed").
- "Terrific" and "outstanding" were for 2007, 2008 and 2010.
- In July 2026 the boss wrote a letter to investors eight days before the report; the quote with the numbers was only about confidence in the strategy.

## The clues
| Clue | With it, next year | Without | Ahead of SPY | Reports |
|---|---|---|---|---|
| Words weaker than its own last 4 | -3 | -2 | 41% / 38% | 41 of 93 |
| Trouble mentioned after a quiet stretch | -8 | -2 | 33% / 41% | 6 of 94 |
| Sales growth 5+ points slower | -5 | -2 | 25% / 45% | 20 of 89 |

- Weaker words before mid 2015: -6 against +2. Since then: +1 against -7.
- The average year after a report: -3, the typical one -6.

## Winners and losers
Its 16 best next years came after a mood of 1.2, sales growth of 3% and a year of +11 against SPY; its 16 worst after 0.9, -0% and -3.
