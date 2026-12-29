# Alphabet (Google): how it talks, and what came next

All 89 quarterly reports since it went public, October 2004 to October 2026, read by eye **without seeing the stock's returns**. Six guesses were written down and saved before the returns were added (see the top of `research/profile_alphabet.py`).
Cards: `data/labels/report_cards/GOOGL.csv`. Returns are compared to SPY and start at the first close after the report.

## Its normal voice
- **The headline never tells you anything.** After its first year it has always been "Announces ... Results". With Apple the headline was the best clue; here it is useless.
- **Everything is in one word about the quarter.** "Terrific", "exceptional" = its best mood (22 of 89). "Strong", "great" = normal (49). "Good", "solid", "healthy", "robust" = weak (13). No word at all = its worst (5; one of those was an accident).
- **It is much franker than Apple.** It writes "down quarter over quarter", "a significant slowdown in ad revenues", and prints the minus sign in its table.
- **Its cushions:** growth "without currency" next to the plain number, or leaving the growth % out of the quotes (July 2020, when sales fell 2%).
- **When growth slows it talks about costs:** "discipline" (2008), "great care" (2015), "sharpen our focus" (2022), "re-engineer our cost base" (2023).
- It gives no sales forecast, so "did it beat its own promise" can't be used here.
- Oddity: October 18, 2012 went out by accident at lunchtime with "PENDING LARRY QUOTE" in it.

## What came before its four slowdowns
| Slowdown in sales growth | First sign | How early (before the bottom) | Stock, next year vs SPY |
|---|---|---|---|
| 57% to 3%, 2007-09 | January 2008: first talk of cost discipline; July 2008: "more challenging economic environment" | 6 and 4 reports | +5 and +12 |
| 20% to 11%, 2014-15 | January 2015: no word for the quarter, "strong currency headwinds" | 2 reports | +44 |
| 17% to -2%, 2020 | April 2020: "significant slowdown in ad revenues" | 1 report | +33 |
| 62% to 1%, 2021-23 | July 2022: "solid", "sharpen our focus" | 2 reports | +1 |

The words tell you a slowdown is *on*, not that it is coming. They gave no warning in October 2021 to April 2022, the worst time to own it (-22, -21 and -7 in the next year).

## The surprise: weaker words, better year
The guess was that weaker words mean trouble. **It was the other way round.**

| Its word, against its own last 4 reports | Reports | Day after | Next 3 months | Next year | Ahead of SPY after a year |
|---|---|---|---|---|---|
| **Weaker** | 30 | -0.9 | +2.3 | **+17.4** | 26 of 30 |
| Same or stronger | 52 | +1.8 | +0.7 | +5.1 | 30 of 52 |

- True in all four eras: 2004-09 (+17 against +6), 2010-15 (+14, +3), 2015-19 (+4, +2), 2020-26 (+36, +8).
- Not only because the stock had already fallen: after a good year for the stock weaker words were still followed by +17 against +0.5.
- Luck? Sliding the signal around in time, none of the other positions did as well. But yearly windows overlap: it is more like 13 separate cases than 30, and it is a surprise found on the way, not a guess that came true.
- Why it could be: sales growth picked up again by 2 points over the next year after weaker words, and slowed by 3 points after the others. By the time Google sounds modest, the bad part is mostly over.
- **Apple doesn't show it** (+27 against +29).

## The other five guesses
| Guess | Result |
|---|---|
| Talks about saving: better | No: +14 against +12 |
| Talks about spending heavily: worse | Held in 2006-11 (-3 in the next year against +17), then turned: its two AI spending reports of 2025 were followed by +53 and +54 |
| Cushions or excuses: business slows further | No, growth rather recovered |
| Profit margin falls: worse | No: +10 against +9 |
| Sales growth drops 5+ points below usual: worse | No: +12 against +8 |

## Winners and losers
| | 15 best next years | 15 worst next years |
|---|---|---|
| Sales growth against its usual | 6 points slower | 5 points faster |
| Weak word or none | 40% | 7% |
| Stock in the year before, vs SPY | 0 | +24 |
| First reaction | +3.9% | +3.2% |

So Google's best times to buy came after slower growth, modest words and a stock that had gone nowhere; its worst after fast growth and a big run.

## To test on all 50 together
Added to Apple's four clues: **5. the word for the quarter gets weaker than its own last four: better next year?** Google can't count as proof for that one, Apple already speaks against it.
