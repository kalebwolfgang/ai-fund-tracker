# Data audit for K7 (Dec 29, 2026)

Nothing has been deleted. Kaleb: keep collecting the daily fund files for now.

## Fixed

**24 real crashes had been read as stock splits and wiped out** (`research/lab.py`), in stocks K7 could buy: GameStop, BlackBerry, Lumentum, Credo, Lattice, Rigetti, Oklo, Hims, Strategy, Cloudflare, MongoDB and others. When a fall was checked against the second price source, the day before was counted too, so a crash right after a jump looked like no fall. Also fixed: one real split that was missed (Cintas, 4 for 1, September 2024) and one wrong price (Five9, October 2022). Checked again afterwards: none of the 24 is left.
**Effect:** K7 +14.4 -> +14.3 a year, score 5.2, worst 12 months 8 behind (same). K6 +13.1 -> +13.0.

## Fine

- Prices 2010 to 2026: no doubles, no zero or empty prices. Missing days are only bank holidays.
- Manager filings: every quarter since 2013 there, no doubles. Developers' talk: no month missing.
- Report numbers: 240 tech companies, 10,580 reports, none twice.

## Open

| What | How bad |
|---|---|
| Prices for the tests end Nov 27, 2026, company numbers Sep 30, 2026, developers' talk August 2026. Nothing refreshes them by itself | K7 can't run on new days without it |
| No news at all June 14 to July 1, 2025 (18 days), and 6 single days before | Small, it hits all companies alike |
| About 10 old sales numbers misread (DST, 3D Systems, Match 2010 to 2011, and a few more) | Small |
| 116 gaps where a company's quarterly report is missing, in 53 companies | Small to middle |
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

28 of 488 research scripts are needed. The three pretend accounts, trends, combos, baskets and signals are not part of K7. The live accounts do use `data/market`, `data/headlines` and `data/sec_funds`.
