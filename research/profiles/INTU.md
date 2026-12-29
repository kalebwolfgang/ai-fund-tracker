# Intuit: how it talks, and what came next

68 quarterly reports, 2010-02 to 2026-11, read by hand with the returns hidden; the clues were fixed first (`research/cards.py`). Card: `data/labels/report_cards/INTU.csv`. Returns against SPY, from the first close after the report. Part of tech batch 2 (`research/tech_cards.py`).

## Its normal voice
- **"Strong" in 63 of 68 reports.** What counts is whether the tax season came in.
- Bad news is about the calendar: tax forms late (February 2013, 2014, 2021), the tax deadline moved (May 2020). It explains it well and it mostly was just timing.
- One open miss: "fell short of our expectations in Consumer Tax" (August 2013).
- "Exceptional" appears for the first time in 2025. In August and November 2026 the top words were gone again.

## The clues
| Clue | With it, next year | Without | Ahead of SPY | Reports |
|---|---|---|---|---|
| Words weaker than its own last 4 | +11 | -1 | 86% / 57% | 21 of 61 |
| Beats its forecast by much less than usual | +7 | -1 | 67% / 65% | 18 of 49 |
| Forecast means 10+ points less growth | +6 | +2 | 67% / 67% | 9 of 54 |
| Sales growth 5+ points slower | +11 | +1 | 93% / 60% | 14 of 61 |

- Weaker words before mid 2015: +3 against +4. Since then: +14 against -3.
- The average year after a report: +4, the typical one +8.

## Winners and losers
Its 10 best next years came after a mood of 2.0, sales growth of 20% and a year of +11 against SPY; its 10 worst after 2.2, 18% and +4.
