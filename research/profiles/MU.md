# Micron: how it talks, and what came next

94 quarterly reports, 2003-06 to 2026-09, read by hand with the returns hidden; the clues were fixed first (`research/cards.py`). Card: `data/labels/report_cards/MU.csv`. Returns against SPY, from the first close after the report. Part of tech batch 1 (`research/tech_cards.py`).

## Its normal voice
- **It talks about the memory market, not itself.** Its words follow prices: "severe oversupply and price degradation" (October 2008), "challenging market conditions" (all of 2016), "exceptional" (2017, 2018, 2025).
- Until 2015 many releases have no quote at all, only numbers. No quote says nothing: it happened in bad years and in 2014, a record year.
- **It names the bottom out loud, and early:** "beginning to improve" (September 2009), "improving market conditions" (October 2016), "will be the cyclical bottom" (December 2019), "passed its trough" (June 2023).
- **Its proudest year is close to the top:** "exceptional" in September 2018, two reports before sales shrank by 21%; "excellent" in March 2022, three before they fell by 47%.

## The clues
| Clue | With it, next year | Without | Ahead of SPY | Reports |
|---|---|---|---|---|
| Words weaker than its own last 4 | +31 | +46 | 55% / 50% | 44 of 88 |
| Trouble mentioned after a quiet stretch | +29 | +38 | 57% / 51% | 7 of 89 |
| Beats its forecast by much less than usual | +41 | +133 | 57% / 50% | 7 of 21 |
| Forecast means 10+ points less growth | +42 | +97 | 60% / 57% | 5 of 26 |
| Sales growth 5+ points slower | +60 | +23 | 56% / 51% | 41 of 84 |

- Weaker words before mid 2015: +9 against +15. Since then: +52 against +79.
- The average year after a report: +36, the typical one +0.

## Winners and losers
Its 15 best next years came after a mood of 0.9, sales growth of 10% and a year of +5 against SPY; its 15 worst after 1.2, 35% and +34.
