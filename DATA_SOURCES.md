# Data Sources

Where each fund company posts its daily holdings, and whether the tracker can pull it automatically.

Each company is tested one at a time before it goes into the collector.

| # | Company | Funds | Status |
|---|---|---|---|
| 1 | Roundhill | 9 | Complete: one daily file covers all 9 |
| 2 | WisdomTree | 7 | Complete: all 7 feeds found and working |
| 3 | Global X | 18 | Not tested |
| 4 | KraneShares | 10 | Not tested |
| 5 | Amplify | 9 | Not tested |
| 6 | Alger | 5 | Not tested |
| 7 | Franklin Templeton | 4 | Not tested |
| 8 | Janus Henderson | 2 | Not tested |
| 9 | TCW | 3 | Not tested |
| 10 | T. Rowe Price | 4 | Not tested |
| 11 | Baron | 2 | Not tested |
| 12 | Goldman Sachs | 5 | Not tested |
| 13 | JPMorgan | 4 | Not tested (PDF holdings file confirmed, CSV not yet found) |
| 14 | Neuberger Berman | 2 | Not tested |
| 15 | Matthews | 4 | Not tested |
| 16 | BlackRock | 13 | Not tested |
| 17 | Fidelity | 7 | Not tested |
| 18 | First Trust | 15 | Not tested |
| 19 | Invesco | 11 | Not tested |
| 20 | State Street | 15 | Not tested (one daily ZIP file covers all SPDR funds) |
| 21 | VanEck | 9 | Not tested |

---

## 1. Roundhill (tested Dec 15, 2026)

**One CSV file per day covers every Roundhill fund** (about 58 funds). We keep only our 9.

```
https://www.roundhillinvestments.com/assets/data/FilepointRoundhill.40RU.RU_Holdings_MMDDYYYY.csv
```

- The date in the file name changes daily, for example `..._Holdings_12152026.csv`.
- The `Date` column inside is the next trading day (the file named 12152026 shows 12/16/2026).

Columns:

```
Date, Account, StockTicker, CUSIP, SecurityName, Shares, Price, MarketValue,
Weightings, NetAssets, SharesOutstanding, CreationUnits, MoneyMarketFlag
```

- `Account` is the fund ticker.
- `NetAssets` and `SharesOutstanding` give total fund size and money in or out, so no second source is needed.

There is also a per-fund daily price file:

```
https://www.roundhillinvestments.com/assets/data/FilepointRoundhill.40RU.RU_{TICKER}_Daily.csv
```

Columns: `Fund Name, Fund Ticker, CUSIP, NAV, Market Price, Rate Date`

## 2. WisdomTree (tested Dec 15, 2026)

**Each fund has its own data feed, found by a fixed fund ID number.**

```
https://www.wisdomtree.com/api/fund-holdings/{FUND_ID}
```

- It returns a list with one entry per stock. Fields include `dt` (date), `fundTicker`, `securityTicker`, `securityName`, `shares`, `marketValueBase`, `wgt` (weight), `sectorName` and `figi`.
- Shares outstanding is in the plain HTML of each fund page, labeled "Shares Outstanding", so a simple page download can read it:
  `https://www.wisdomtree.com/us/products/megatrends/{ticker in lowercase}`

All 7 funds checked on Dec 15, 2026. Every feed returned that day's holdings.

| Ticker | Fund ID | Holdings feed | Stocks | Shares outstanding |
|---|---|---|---|---|
| WTAI | 30084865 | `https://www.wisdomtree.com/api/fund-holdings/30084865` | 54 | 17,450,000 |
| WCBR | 21564243 | `https://www.wisdomtree.com/api/fund-holdings/21564243` | 31 | 6,540,000 |
| WCLD | 3813179 | `https://www.wisdomtree.com/api/fund-holdings/3813179` | 66 | 6,550,000 |
| WQTM | 58730141 | `https://www.wisdomtree.com/api/fund-holdings/58730141` | 59 | 11,025,000 |
| WDRN | 58730420 | `https://www.wisdomtree.com/api/fund-holdings/58730420` | 67 | 700,000 |
| WSPC | 58730496 | `https://www.wisdomtree.com/api/fund-holdings/58730496` | 59 | 50,000 |
| WDNA | 24891703 | `https://www.wisdomtree.com/api/fund-holdings/24891703` | 90 | 230,000 |

Stock counts can include cash lines. WSPC and WDNA are very small funds, so even modest share changes there are worth noting.

## Notes for the rest

- **JPMorgan:** the holdings download is a PDF. A sample for JGRO on 12/14/2026 listed 134 stocks plus a money market fund and cash. We still need to check whether a CSV or Excel version exists.
- **State Street:** offers one "SPDR Daily Holdings" ZIP file that covers all SPDR funds.
- **History:** older holdings can be filled in from SEC Form N-PORT filings. These are quarterly and delayed, so they only work for backfill.
