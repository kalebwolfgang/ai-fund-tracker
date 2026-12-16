# Data Sources

Where each fund company posts its daily holdings, and whether the tracker can pull it automatically.

Each company is tested one at a time before it goes into the collector.

| # | Company | Funds | Status |
|---|---|---|---|
| 1 | Roundhill | 9 | Tested, works |
| 2 | WisdomTree | 7 | Tested, works (need fund ID for 6 more funds) |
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
- Shares outstanding is printed on each fund's web page, for example `https://www.wisdomtree.com/us/products/megatrends/wtai`.

Fund IDs:

| Ticker | Fund ID |
|---|---|
| WTAI | 30084865 |
| WCBR | to find |
| WCLD | to find |
| WQTM | to find |
| WDRN | to find |
| WSPC | to find |
| WDNA | to find |

## Notes for the rest

- **JPMorgan:** the holdings download is a PDF. A sample for JGRO on 12/14/2026 listed 134 stocks plus a money market fund and cash. We still need to check whether a CSV or Excel version exists.
- **State Street:** offers one "SPDR Daily Holdings" ZIP file that covers all SPDR funds.
- **History:** older holdings can be filled in from SEC Form N-PORT filings. These are quarterly and delayed, so they only work for backfill.
