# Data Sources

Where each fund company posts its daily holdings, and whether the tracker can pull it automatically.

Each company is tested one at a time before it goes into the collector.

Two kinds of status below:

- **Source found**: where the data is, from testing each company by hand (Dec 15 and 16, 2026).
- **Collector**: whether the daily GitHub Action collects it. *Live* = running. *Paused* = the reader is written but the site blocks scripts. *Blocked* = the site blocks scripts and no reader is written yet. *Not built* = next in line.

The **date rule** says which market close a company's date stands for:

- *Same day*: the printed date is the close the holdings show.
- *Next day*: the printed date is the next trading day (the basket for the next morning), so the holdings show the close of the trading day before. The collector files these under that earlier day.

Each date rule was checked by comparing a stock's price (market value ÷ shares) against another company's file for the same day.

| # | Company | Funds | Source found | Collector | Date rule | Shares outstanding |
|---|---|---|---|---|---|---|
| 1 | Roundhill | 9 | One daily file covers all 9 | Live | Next day | Exact |
| 2 | WisdomTree | 7 | One JSON feed per fund | Paused: Cloudflare bot check | Same day | Exact |
| 3 | Global X | 18 | Full holdings inside each fund page | Paused: Vercel bot check | Same day | Exact |
| 4 | KraneShares | 10 | One CSV per fund (only the newest file stays online) | Live | Same day | Exact |
| 5 | Amplify | 9 | One daily file covers all 9 (overwritten nightly) | Live | Next day | Exact |
| 6 | Alger | 5 | One CSV per fund plus a data page for shares outstanding | Live | Same day (posted about a day late) | Exact; data page can lag several days |
| 7 | Franklin Templeton | 4 | Data request per fund | Live | Same day | Exact |
| 8 | Janus Henderson | 2 | Full holdings page plus fund page | Live | Same day | Estimated: net assets ÷ NAV, +/- about 200 |
| 9 | TCW | 3 | One CSV per fund, includes shares outstanding | Live | Next day | Exact |
| 10 | T. Rowe Price | 4 | Everything inside each fund page | Live | Next day (fund data has its own correct date) | Exact |
| 11 | Baron | 2 | Holdings and NAV inside each fund page | Live | Same day | Estimated: holdings total ÷ same-day NAV, +/- 1% |
| 12 | Goldman Sachs | 5 | Data service request per fund | Live | Same day (LOUP: next day) | Estimated: fund assets ÷ NAV, +/- 200 to 2,000 shares (LOUP: exact) |
| 13 | JPMorgan | 4 | One data request per fund (holdings with IDs plus fund data) | Live | Same day | Exact |
| 14 | Neuberger Berman | 2 | Excel holdings file plus fund page | Blocked: Vercel bot check | To check | Exact |
| 15 | Matthews | 4 | Holdings table on each fund page | Live | Next day | Estimated: fund assets ÷ NAV, +/- 300 to 600 shares |
| 16 | BlackRock | 13 | One CSV per fund, includes exact shares outstanding | Live | Same day (each file updates on its own) | Exact |
| 17 | Fidelity | 7 | Daily holdings PDF per fund (3-step fetch) | Live | Same day | Exact |
| 18 | First Trust | 15 | Holdings page plus summary page | Live | Same day | Exact |
| 19 | Invesco | 11 | Public data feed (JSON) | Paused: feed refuses requests from GitHub (HTTP 406) | Same day | Exact |
| 20 | State Street | 15 | Excel holdings per fund plus daily shares history | Live | Same day | Exact |
| 21 | VanEck | 9 | Excel holdings plus daily NAV and fund size history | Live | Same day | Derived: fund size ÷ NAV, +/- 1 to 19 shares |
| 22 | U.S. Global | 1 | Holdings table and fund numbers on the fund page | Live | Same day | Exact |
| 24 | Tema | 1 | One dated CSV per fund plus fund page | Live | Same day for the newest file; older files hold the next trading day | Exact |

**Reachability check (Dec 16, 2026):** one plain request per company from GitHub's servers (`.github/workflows/probe.yml`, results in `data/status/probe.json`). Everything answered except Neuberger Berman (Vercel bot check). BlackRock's fund list file returned a server error (not a block), and Invesco refused the request format until asked for JSON. For Franklin, Janus, Baron, Goldman and Matthews only the main site was tested, so their exact data links get their real test when each reader is built.

---|---|---|---|
| 1 | Roundhill | 9 | Complete: one daily file covers all 9 |
| 2 | WisdomTree | 7 | Complete: all 7 feeds found and working |
| 3 | Global X | 18 | Complete: full holdings are inside each fund page |
| 4 | KraneShares | 10 | Complete: one CSV per fund, predictable link |
| 5 | Amplify | 9 | Complete: one daily file covers all 9 |
| 6 | Alger | 5 | Complete: one CSV per fund plus a data page for shares outstanding |
| 7 | Franklin Templeton | 4 | Complete: data request per fund (holdings and shares outstanding) |
| 8 | Janus Henderson | 2 | Complete: full holdings page plus fund page |
| 9 | TCW | 3 | Complete: one CSV per fund, includes shares outstanding |
| 10 | T. Rowe Price | 4 | Complete: everything is inside each fund page |
| 11 | Baron | 2 | Holdings complete; shares outstanding must be estimated |
| 12 | Goldman Sachs | 5 | Holdings complete; shares outstanding estimated from fund assets / NAV |
| 13 | JPMorgan | 4 | Complete: Excel holdings file per fund plus a plain-text facts page |
| 14 | Neuberger Berman | 2 | Complete: Excel holdings file plus exact shares outstanding on the fund page |
| 15 | Matthews | 4 | Holdings complete; shares outstanding estimated from fund assets / NAV |
| 16 | BlackRock | 13 | Complete: one CSV per fund, includes exact shares outstanding |
| 17 | Fidelity | 7 | Complete: daily holdings PDF per fund, includes exact shares outstanding (3-step fetch) |
| 18 | First Trust | 15 | Complete: holdings page plus summary page with exact shares outstanding |
| 19 | Invesco | 11 | Complete: public data feed for holdings and exact shares outstanding |
| 20 | State Street | 15 | Complete: Excel holdings per fund plus full daily shares history |
| 21 | VanEck | 9 | Complete: Excel holdings plus full daily NAV and fund size history |

---

## 1. Roundhill (tested Dec 15, 2026)

**Date check (Dec 16, 2026): next day.** The file posted the evening of Dec 15 is labeled 12/16/2026 and carries Dec 15 closing prices. The collector files it under the trading day before the label.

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

**Collector status (Dec 16, 2026): paused.** The reader is written (`collector/readers/wisdomtree.py`), but WisdomTree's site is behind Cloudflare's bot check, which turns away scripts both from GitHub's servers and from a home computer. It only works in a real browser. Options on hold: ask WisdomTree for a data feed, or a scheduled browser task.

## 3. Global X (tested Dec 15, 2026)

**There's no separate download link.** The "Download Full CSV" button builds the file inside the browser. The good news is that **the full holdings list is built into each fund's page**, so the tracker only needs to download the page and read it.

```
https://www.globalxetfs.com/funds/{ticker in lowercase}/
```

What each page holds:

- **Every holding**, with these fields: `ticker`, `name`, `sedol`, `shares`, `marketPrice`, `marketValue`, `netAssets` (weight %), `securityType`.
- **The holdings date**, as `"asOfDate":"Dec 15, 2026"`.
- **Shares Outstanding, Net Assets and Number of Holdings**, in plain text.
- **Daily price history** for the chart, as a bonus.

All 18 pages were checked on Dec 15, 2026. Each one had the full list. A couple of extra lines per fund are cash and similar items.

| Ticker | Fund page | Holdings listed |
|---|---|---|
| AIQ | `https://www.globalxetfs.com/funds/aiq/` | 89 |
| BOTZ | `https://www.globalxetfs.com/funds/botz/` | 81 |
| CHPX | `https://www.globalxetfs.com/funds/chpx/` | 46 |
| BUG | `https://www.globalxetfs.com/funds/bug/` | 34 |
| DTCR | `https://www.globalxetfs.com/funds/dtcr/` | 25 |
| ZAP | `https://www.globalxetfs.com/funds/zap/` | 47 |
| SHLD | `https://www.globalxetfs.com/funds/shld/` | 50 |
| ORBX | `https://www.globalxetfs.com/funds/orbx/` | 32 |
| MLCC | `https://www.globalxetfs.com/funds/mlcc/` | 20 |
| CCHP | `https://www.globalxetfs.com/funds/cchp/` | 25 |
| ACHP | `https://www.globalxetfs.com/funds/achp/` | 25 |
| LLMA | `https://www.globalxetfs.com/funds/llma/` | 19 |
| SMRZ | `https://www.globalxetfs.com/funds/smrz/` | 18 |
| URA | `https://www.globalxetfs.com/funds/ura/` | 59 |
| PAVE | `https://www.globalxetfs.com/funds/pave/` | 98 |
| CLOU | `https://www.globalxetfs.com/funds/clou/` | 39 |
| DRIV | `https://www.globalxetfs.com/funds/driv/` | 74 |
| SNSR | `https://www.globalxetfs.com/funds/snsr/` | 70 |

**Collector status (Dec 16, 2026): paused.** The reader is written (`collector/readers/globalx.py`), but the site now answers scripts from GitHub's servers with a "Vercel Security Checkpoint" bot check (HTTP 429). It only works in a real browser.

Example sizes that day: AIQ $8.89 billion (162,310,002 shares), SHLD $4.96 billion, BUG $3.18 billion, BOTZ $2.67 billion, DTCR $1.52 billion, ZAP $478.92 million, CHPX $89.95 million, ORBX $33.21 million, MLCC $3.39 million.

## 4. KraneShares (tested Dec 15, 2026)

**Date check (Dec 16, 2026): same day.** "As of 2026-12-15" carries Dec 15 closing prices (Meta matched Alger's Dec 15 file).

**Each fund has its own CSV with a predictable link.** Only the date and ticker change:

```
https://kraneshares.com/csv/MM_DD_YYYY_{ticker in lowercase}_holdings.csv
```

The file looks like this:

```
"AGIX Holdings","As of 2026-12-15","Holdings Are Subject To Change"
Rank,"Company Name","% of Net Assets",Ticker,Identifier,"Shares Held","Market Value($)"
1,"ANTHROPIC PBC PRE-IPO SHARES",6.08,1892140D,,"167,593","21,656,367"
```

- Line 1 has the date. Line 2 has the column names.
- Shares outstanding is in the plain text of each fund page: `https://kraneshares.com/etf/{ticker in lowercase}/`
- AGIX holds private companies and pre-IPO lots. Those rows use an internal code (like `1892140D`) in place of a normal ticker.
- **Only the newest file stays online** (older dates return "not found"), so a missed day can't be collected later.

All 10 checked on Dec 15, 2026, and every file was there:

| Ticker | Dec 15 CSV | Lines in file | Shares outstanding |
|---|---|---|---|
| AGIX | `https://kraneshares.com/csv/12_15_2026_agix_holdings.csv` | 75 | 9,700,002 |
| KOID | `https://kraneshares.com/csv/12_15_2026_koid_holdings.csv` | 61 | 9,525,002 |
| LUMA | `https://kraneshares.com/csv/12_15_2026_luma_holdings.csv` | 32 | 550,002 |
| KSTR | `https://kraneshares.com/csv/12_15_2026_kstr_holdings.csv` | 95 | 14,050,000 |
| KWEB | `https://kraneshares.com/csv/12_15_2026_kweb_holdings.csv` | 46 | 197,650,000 |
| KTEC | `https://kraneshares.com/csv/12_15_2026_ktec_holdings.csv` | 53 | 4,250,002 |
| KARS | `https://kraneshares.com/csv/12_15_2026_kars_holdings.csv` | 88 | 2,450,002 |
| KAIT | `https://kraneshares.com/csv/12_15_2026_kait_holdings.csv` | 57 | 300,002 |
| TORK | `https://kraneshares.com/csv/12_15_2026_tork_holdings.csv` | 23 | 50,002 |
| KEMQ | `https://kraneshares.com/csv/12_15_2026_kemq_holdings.csv` | 69 | not recorded |

## 5. Amplify (tested Dec 15, 2026)

**Date check (Dec 16, 2026): next day.** The file is overwritten around 11pm ET; the one posted the night of Dec 15 says 12/16/2026 and carries Dec 15 prices. Same format and rule as Roundhill (shared code in `collector/readers/filepoint.py`).

**One CSV file covers every Amplify fund** (about 50 funds). We keep only our 9. It is the same format as Roundhill's.

```
https://amplifyetfs.com/wp-content/uploads/feeds/AmplifyWeb.40XL.XL_Holdings.csv
```

- **The file name never changes.** It is overwritten each day, so the script must save a dated copy every day or that day is lost.
- The `Date` column showed 12/15/2026 when checked.

Columns (same as Roundhill):

```
Date, Account, StockTicker, CUSIP, SecurityName, Shares, Price, MarketValue,
Weightings, NetAssets, SharesOutstanding, CreationUnits, MoneyMarketFlag
```

All 9 of our funds were in the Dec 15 file (number of rows each):

| Ticker | Rows |
|---|---|
| HACK | 25 |
| AIEQ | 164 |
| AIVC | 51 |
| ITEQ | 61 |
| CPU | 23 |
| AHBM | 22 |
| ROBX | 27 |
| XQBT | 20 |
| XWNG | 24 |

## 6. Alger (tested Dec 15, 2026)

**Each fund has its own daily CSV, and the file name never changes.** Alger overwrites it daily, so the script must save a dated copy every day.

```
https://www.alger.com/AlgerETFDailyHoldings/Daily_Holdings_{fund name with underscores}.csv
```

The file looks like this:

```
Product Short Name,Effective Date,Ticker,CUSIP,Security Description,Quantity,Market Value,Percentage Weight
ALAI,12/14/2026,,,Cash,-15938084.0700,"-15,938,084.00",-3.06 %
```

- `Effective Date` was the previous trading day (12/14/2026) when checked on the evening of Dec 15.
- The `&` in the ALAI file name is written as `%26`.

All 5 checked on Dec 15, 2026:

| Ticker | Fund | Holdings CSV | Product code | Lines in file |
|---|---|---|---|---|
| ALAI | Alger AI Enablers & Adopters ETF | `https://www.alger.com/AlgerETFDailyHoldings/Daily_Holdings_Alger_AI_Enablers_%26_Adopters_ETF.csv` | 2494 | 75 |
| CNEQ | Alger Concentrated Equity ETF | `https://www.alger.com/AlgerETFDailyHoldings/Daily_Holdings_Alger_Concentrated_Equity_ETF.csv` | 2495 | 37 |
| ATFV | Alger 35 ETF | `https://www.alger.com/AlgerETFDailyHoldings/Daily_Holdings_Alger_35_ETF.csv` | 2489 | 41 |
| FRTY | Alger Mid Cap 40 ETF | `https://www.alger.com/AlgerETFDailyHoldings/Daily_Holdings_Alger_Mid_Cap_40_ETF.csv` | 2490 | 43 |
| INVN | Alger Russell Innovation ETF | `https://www.alger.com/AlgerETFDailyHoldings/Daily_Holdings_Alger_Russell_Innovation_ETF.csv` | 2496 | 53 |

Fund pages: `https://www.alger.com/pages/Products.aspx?productCode={code}`

**Shares outstanding** comes from a separate Alger data page. The fund page loads it in the background. This page has it in plain text, so a simple download works:

```
https://www-sse-rem.alger.com/ProductPages/?productCode={code}&vehicle=ETF
```

Read the value labeled `sfpSharesOutstanding`. There is also `sfpTotalNetAssets` for total fund size.

**Date check (Dec 16, 2026):** the holdings file's Effective Date is the market close it shows (12/15 matched other funds' Dec 15 prices). The shares outstanding page can lag: on Dec 16 it still showed Dec 11 (`sfpEffDate`). The collector files shares outstanding under the page's own date.

All 5 checked on Dec 15, 2026:

| Ticker | Product code | Shares outstanding |
|---|---|---|
| ALAI | 2494 | 13,962,500 |
| CNEQ | 2495 | 29,850,000 |
| ATFV | 2489 | 5,900,000 |
| FRTY | 2490 | 5,825,000 |
| INVN | 2496 | 400,000 |

## 7. Franklin Templeton (tested Dec 15, 2026)

**Date check (Dec 16, 2026): same day.** `asofdate` 12/15/2026 carries Dec 15 prices (Microsoft matched Alger's Dec 15 file). Shares outstanding has its own `asofdate`.

**There's no file to download.** The XLS button builds the file inside the browser. The website gets its data by sending a request to Franklin's public data service, and a Python script can send the same request.

Address (the request is sent with POST, not a normal page visit):

```
https://www.franklintempleton.com/api/pds/price-and-performance?op=Holdings
```

The request body is a small piece of JSON with the question being asked and the fund's product ID:

```json
{
  "query": "query Holdings($productId: String!, $countryCode: String!, $languageCode: String!) { Portfolio(fundid: $productId, countrycode: $countryCode, languagecode: $languageCode) { portfolio { dailyholdings { fundid asofdate secticker isinsecnbr cusipnbr secname quantityshrpar sctrname pctofnetassets mktvalue notionalmktvalue assetclasscatg mktcurr } } } }",
  "variables": { "productId": "30780", "countryCode": "US", "languageCode": "en_US" }
}
```

The answer lists every holding: ticker, ISIN, CUSIP, name, quantity, sector, weight, market value and the date.

**Shares outstanding** comes from a second request to the same address with `?op=FundFact`:

```json
{
  "query": "query FundFact($productId: String!, $countryCode: String!, $shareClassCode: String!, $languageCode: String!) { FundFact(fundid: $productId, shareclasscode: $shareClassCode, countrycode: $countryCode, languagecode: $languageCode) { elemnamestd elemvalue asofdate } }",
  "variables": { "productId": "30780", "countryCode": "US", "languageCode": "en_US", "shareClassCode": "SINGLCLASS" }
}
```

Look for the row where `elemnamestd` is `SHARES_OUTSTANDING`.

| Ticker | Product ID | Holdings (Dec 15) | Shares outstanding |
|---|---|---|---|
| IQM | 29098 | full list shown, dated 12/15/2026 | 750,000 |
| HELX | 29097 | request confirmed | not recorded |
| XDAT | 30780 | 52 rows, dated 12/15/2026 | 150,000 |
| FFOG | 36370 | 43 rows, dated 12/15/2026 | 8,598,775 |

Fund pages: `https://www.franklintempleton.com/investments/options/exchange-traded-funds/products/{product ID}/SINGLCLASS/{fund name}/{ticker}`

**Watch:** Franklin's site sits behind a security service. If it blocks requests from GitHub's servers, we will see it on the first live run.

## 8. Janus Henderson (tested Dec 16, 2026)

**Date check (Dec 16, 2026): same day.** "As of December 15, 2026" is the Dec 15 close. The table also has a "Current Market Value" column that is re-priced later; the collector uses "Market Value" instead.

**Each fund has a "full holdings" page with the complete list in a plain HTML table.** A simple page download can read it.

```
https://www.janushenderson.com/en-us/investor/product/{fund slug}/full-holdings/
```

- The table heading carries the date, for example "Full Portfolio Holdings (As of December 14, 2026)". It is the previous trading day.
- Columns: Ticker, Cusip, Underlying Security, Strike Price, Quantity, Notional Value, Market Value, Weight %, Current Market Value.
- The "Download" link on the site only reopens this same page, so the table is the source.

**Shares outstanding and total net assets** are in the plain text of the main fund page:

```
https://www.janushenderson.com/en-us/investor/product/{fund slug}/
```

| Ticker | Fund slug | Holdings rows | Shares outstanding | Net assets |
|---|---|---|---|---|
| JHAI | global-artificial-intelligence-etf-jhai | 47 | 0.90M | $23.87M |
| JXX | transformational-growth-etf-jxx | 24 | 0.75M | $19.12M |

**Shares outstanding is rounded** to the nearest 10,000 on the site (for example 0.90M). No exact figure was found: it is not in the page code, and the page loads no hidden data for it (checked Dec 16, 2026).

**Workaround: Total Net Assets divided by NAV.** Both are on the fund page. Total Net Assets is rounded to $10,000, so this estimate is accurate to within a few hundred shares instead of 10,000:

| Ticker | Total net assets | NAV | Estimated shares | Site shows |
|---|---|---|---|---|
| JHAI | $23.87M | $26.53 | about 899,700 | 0.90M |
| JXX | $19.12M | $25.49 | about 750,100 | 0.75M |

Both funds were most likely at exactly 900,000 and 750,000 shares that day. Funds add or remove shares in fixed blocks, so the script can round the estimate to the nearest block once the block size is known from a few days of data.

Adding up the holdings and dividing by NAV was also tried. It was less accurate (off by about 6,000 shares) because the holdings date is a day behind the NAV date and the total leaves out fund expenses owed.

## 9. TCW (tested Dec 16, 2026)

**Each fund has its own daily CSV at a fixed address**, and it includes everything we need in one file:

```
https://www.tcw.com/data/portfolio/holdings/{TICKER}_hold.csv
```

Columns:

```
ETF Ticker, Date, ISIN, CUSIP, SEDOL, Ticker, Description, Security Type, Market Value,
Maturity Date, Shares, Security Price, Asset Currency, Shares Outstanding, Total Net Assets, Weight
```

- **Shares outstanding is exact**, and total net assets is to the cent, on every row. No extra source is needed.
- The file name never changes and is overwritten daily, so the script must save a dated copy.
- **Date check (Dec 16, 2026):** the `Date` column is the next trading day. The file read at midday Dec 16 said 2026-12-16 but carried Dec 15 closing prices, so the collector files it under the trading day before.

All 3 checked (files dated 2026-12-15):

| Ticker | Holdings rows | Shares outstanding | Net assets |
|---|---|---|---|
| AIFD | 64 | 2,539,741 | $106,564,131 |
| PWRD | 54 | 13,940,000 | $1,329,048,066 |
| SUPP | 54 | 150,000 | $10,192,963 |

Fund pages: `https://www.tcw.com/products/etfs/{fund name}/{ticker in lowercase}`

## 10. T. Rowe Price (tested Dec 16, 2026)

**Date check (Dec 16, 2026): next day.** The holdings `effectiveDate` said 2026-12-16 at midday Dec 16 but carried Dec 15 prices (Nvidia, Broadcom, Microsoft matched). The fund data block (`marketDataValues`) has its own correct `asOfDate`. Note: the page escapes characters in its data (`&quot;`, `&#92;`), so the whole page must be unescaped before reading. T. Rowe gives some foreign stocks a code built from their SEDOL (first 6 characters + "00"/"90" + a digit); the stock ID step rebuilds the SEDOL from it.

**The full holdings list and exact shares outstanding are built into each fund page.** A simple page download gets everything. Use the financial advisor version of the site, which has the data in the page:

```
https://www.troweprice.com/financial-intermediary/us/en/investments/etfs/{fund page}.html
```

What the page code holds (written with `&quot;` in place of quote marks, so swap those back first):

- **Each holding:** `name`, `tickerSymbol`, `prioritizedIdentifier` (CUSIP), `shareQuantity`, `marketValue`, `percentageTotalNetAssets`, plus an `effectiveDate` for the holdings date.
- **Fund data:** `outstandingShares` (exact), `totalAssets`, `navPrice`, `closingPrice`, `dailyVolume`, and `asOfDate`.

All 4 checked (holdings dated 2026-12-15):

| Ticker | Fund page | Holdings | Shares outstanding | Total assets |
|---|---|---|---|---|
| TTEQ | technology-etf.html | 83 | 13,750,000 | $466,290,830 |
| TNXT | innovation-leaders-etf.html | 256 | 675,000 | $17,493,827 |
| TDNA | biotech-etf.html | 83 | 475,000 | $12,569,364 |
| TMSL | small-mid-cap-etf.html | 277 | 84,000,000 | $3,344,985,162 |

The investor version of the site (`/personal-investing/tools/fund-research/`) does not cover these ETFs, so do not use it.

## 11. Baron (tested Dec 16, 2026)

**Date check (Dec 16, 2026): same day.** The holdings date (`asofDate` 2026-12-15) carries Dec 15 closing prices (Nvidia, Broadcom, Amazon, Meta, TSM matched other funds' Dec 15 files). The NAV on the page (`field_portfolio_nav_json`) has the same date, so the estimate below uses a same-day NAV.

**Collector status (Dec 16, 2026): live** (`collector/readers/baron.py`). It reads the page data, not the CSV. Cash and "other assets and liabilities" lines are saved as cash. Private company lines (for example "LEGORA, INC. SERIES E", made-up CUSIP, no ticker) are labeled `PRIVATE:` and marked restricted. First run: BCTK 38 lines, weights 100.02%, about 8.89M shares; RONB 24 lines, weights 99.99%, about 14.16M shares. All listed stocks got real IDs.

**The daily holdings are built into each fund page**, as a table and in the page data. A simple page download gets them.

```
https://www.baroncapitalgroup.com/product-detail/{fund slug}
```

- The page data (the `__NEXT_DATA__` block) has a section called `field_etf_daily_holdings_json` with `holding`, `ticker`, `weight`, `market_value`, `quantity`, `cusip`, `isin`, `sedol`, plus the date.
- It also names the day's CSV file, for example `BCTK-HOLDINGS-20261214-06.csv`, on Baron's file server (`live-baron-capital-cms.pantheonsite.io/sites/default/files/etf-downloads/`). The file name ends in a version number that changes, so the script should read the page to find it rather than guess it.
- The holdings are the previous trading day's (the file named 20261214 was posted Dec 15).

| Ticker | Fund slug | Holdings rows | NAV (Dec 15) |
|---|---|---|---|
| BCTK | baron-technology-etf-bctk | 37 | $25.55 |
| RONB | baron-first-principles-etf-ronb | 24 | $25.25 |

**Shares outstanding is not published by Baron.** It is not on the page, in the page data or in any background data (checked Dec 16, 2026). Net assets on the page are only updated quarterly.

**Workaround:** add up the holdings' market values (this includes the cash line) and divide by the NAV **from the same date as the holdings**. The script already saves NAV daily, so it can use the previous day's NAV. Rough check on Dec 15 using the wrong-day NAV: BCTK about 8.85M shares, RONB about 14.14M. Expect this to be accurate to within about 1%. It will catch real money moving in or out, but small changes may be noise.

## 12. Goldman Sachs (tested Dec 16, 2026)

**Date check (Dec 16, 2026): same day for GTOP, GTEK, GSGO, GDOC; next day for LOUP.** The four Goldman funds' holdings dated 2026-12-15 carry Dec 15 prices (Nvidia, Broadcom, Amazon, Meta matched Baron's Dec 15 file). LOUP's holdings are dated 2026-12-16 but carry Dec 15 prices (Datadog, Axon, Snowflake, Shopify match GTEK), so the collector files them under the trading day before. NAV and fund assets carry their own correct dates.

**Collector status (Dec 16, 2026): live** (`collector/readers/goldman.py`).

- Currency balances come as separate lines, with the currency code as the ticker and `CSH_` codes in the ID fields (for example "TAIWANESE DOLLAR", ticker TWD, ISIN `CSH_TWD`). They are saved as cash.
- LOUP lists "Cash & Other" and a money market deposit account. It also publishes exact shares outstanding (`numberOfOutstandingShares`, 2,400,001 on Dec 15), so LOUP is not estimated.
- The other four: fund assets ÷ NAV of the same date. The margin is worked out from the rounding (fund assets to $10,000, NAV to 1 cent): about +/- 200 shares for GDOC up to +/- 2,000 for GTOP.
- Foreign stocks use a local ticker with no exchange (for example "2345" for Accton). On the first run every stock matched by ISIN, CUSIP or SEDOL, none by ticker alone.
- LOUP's weights add to about 100.9%. Goldman's weights for LOUP are figured on a smaller total than the holdings add up to; they are saved as given.

First run (Dec 15): GTOP 37 lines, GTEK 65, GSGO 54, GDOC 47, LOUP 32. All stocks got real IDs.

**There's no file to download.** The fund page asks Goldman's data service for everything, and a Python script can send the same request. It is a POST with JSON, like Franklin's:

```
https://am.gs.com/services/funds
```

Request body: the site's **full, exact** request. The query text is saved word for word in [`queries/goldman_getFundsDetail.graphql`](queries/goldman_getFundsDetail.graphql) (6,333 characters, copied from the live site on Dec 16, 2026 and checked character for character). The script sends:

```json
{
  "operationName": "getFundsDetail",
  "variables": {
    "includeEtfLadderedFundOfFundsData": true,
    "includeCurrentHoldings": true,
    "includeAutocallableFundDetails": true,
    "fundDetailRequest": { "country": "us", "language": "en", "audience": "institutions",
                           "pvNumber": "PV103849", "shareClassId": "38149W812" }
  },
  "query": "<contents of queries/goldman_getFundsDetail.graphql>"
}
```

What comes back:

- `allHoldings`: the full list with name, ticker, ISIN, CUSIP, SEDOL, share count (`numberOfShares`), market value and weight (`portfolio`), plus the date.
- `quickStats`: includes `totalFundAssetsDaily` (fund size, in millions, rounded to $10,000).
- `basePrice` and a `netAssetValue` stat: the NAV. Use the one with two decimals.

| Ticker | Fund | pvNumber | shareClassId | Holdings (date) | Fund assets | NAV |
|---|---|---|---|---|---|---|
| GTOP | Technology Opportunities ETF | PV109507 | 38149W432 | 37 (12/14) | $583.57M | $40.36 |
| GTEK | Future Tech Leaders Equity ETF | PV103849 | 38149W812 | 65 (12/14) | $200.98M | $46.20 |
| GSGO | Growth Opportunities ETF | PV109510 | 38149W440 | 54 (12/14) | $155.04M | $36.36 |
| GDOC | Future Health Care Equity ETF | PV103944 | 38149W770 | 46 (12/14) | $20.17M | $38.42 |
| LOUP | Innovator Deepwater Frontier Tech ETF | PV110151 | 45782C862 | 32 (12/16) | $156.16M (12/15) | not recorded |

Fund pages: `https://am.gs.com/en-us/institutions/funds/detail/{pvNumber}/{shareClassId}/{fund name}`

LOUP is an Innovator fund (Innovator ETFs is now part of Goldman Sachs). Goldman's service covers it the same way.

**Shares outstanding is not published.** Workaround, same as Janus: fund assets ÷ NAV, both from the same date. Fund assets are rounded to $10,000, so this lands within a few hundred shares:

| Ticker | Estimated shares |
|---|---|
| GTOP | about 14,459,000 |
| GTEK | about 4,350,000 |
| GSGO | about 4,264,000 |
| GDOC | about 525,000 |

## 13. JPMorgan (tested Dec 16, 2026)

**Date check (Dec 16, 2026): same day.** `effectiveDate` 2026-12-15 carries Dec 15 prices (Anthropic and Meta match Baron's and Goldman's Dec 15 files).

**Collector status (Dec 16, 2026): live** (`collector/readers/jpmorgan.py`). It uses the data request the fund page itself makes, not the Excel file, because the Excel file has no security IDs (only tickers like "700" for Tencent):

```
https://am.jpmorgan.com/FundsMarketingHandler/product-data?cusip={CUSIP}&country=us&role=adv&language=en
```

- `fundData.dailyHoldingsAll`: the same lines as the Excel file, plus `securityId` (CUSIP for US stocks, SEDOL for foreign ones).
- `fundData.shareClass.sharesOutstanding` (exact), `shareClass.nav.price` (full NAV) and `fundData.aum.netAsset`, all dated 2026-12-15. Shares outstanding matches the plain-text facts page.
- Cash lines ("CASH", currency balances, "USD - FOR FUTURES") are saved as cash; JPMorgan money market funds as money_market.
- JCHI's weights added to 102.4% on Dec 15 (the fund owes money that is not listed as a line). Weights are saved as given.

First run (Dec 15): JTEK 66 lines, JGRO 136, JDOC 60, JCHI 59. Every stock got a real ID, all by CUSIP or SEDOL (none by ticker alone).

**Each fund has a daily holdings Excel file (.xlsx) at a predictable address.** Only the CUSIP changes:

```
https://am.jpmorgan.com/FundsMarketingHandler/excel?type=dailyETFHoldings&cusip={CUSIP}&country=us&role=adv&fundType=N_ETF&locale=en-US&isUnderlyingHolding=false&isProxyHolding=false
```

- Swap `excel` for `pdf` in the address to get the same list as a PDF (that is the file Kaleb shared for JGRO).
- Columns (from the PDF version): Security Id, Ticker, Security Description, Security Type, Method, Shares/Par, Market Value (USD), Country, Currency, Sector, Industry, Coupon, Maturity Date, Effective Date, Contract Size, Strike Price, % of Market Value, % of Net Assets.
- The holdings are the previous trading day's (Dec 14 when checked on Dec 15 and 16).
- Python reads .xlsx files easily (for example with the `openpyxl` library).

**Shares outstanding (exact)** is in a plain-text "Product Facts" version of each fund page. Add `.md` to the end of the fund page address:

```
https://am.jpmorgan.com/us/en/asset-management/adv/products/{fund slug}-{cusip in lowercase}.md
```

Look for the line "Shares Outstanding As of {date}". The normal fund page loads this number after the page opens, so a simple download of the normal page does not see it.

All 4 checked:

| Ticker | CUSIP | Fund slug | Excel file | Shares outstanding (12/15) |
|---|---|---|---|---|
| JTEK | 46654Q732 | jpmorgan-u-s-tech-leaders-etf-etf-shares | works | 46,200,000 |
| JGRO | 46654Q609 | jpmorgan-active-growth-etf-etf-shares | works (134 stocks on 12/14) | 107,450,000 |
| JDOC | 46654Q765 | jpmorgan-healthcare-leaders-etf-etf-shares | works | 150,000 |
| JCHI | 46654Q880 | jpmorgan-active-china-etf-etf-shares | works | 300,000 |

## 14. Neuberger Berman (tested Dec 16, 2026)

**Collector status (Dec 16, 2026): blocked.** The reachability check from GitHub's servers got a "Vercel Security Checkpoint" bot check (HTTP 429), the same as Global X. No reader is written yet.

**Each fund has a detailed holdings Excel file (.xlsx).** Only the fund's "composite code" changes:

```
https://www.nb.com/api/marketing/downloadetfdetailedholdingsxls?compositecode={code}
```

**Shares outstanding (exact), net assets and number of holdings** are in the plain HTML of each fund page:

```
https://www.nb.com/products/etfs/{fund slug}
```

Holdings are the previous trading day's (as of 12/14/2026 when checked Dec 16).

| Ticker | Fund slug | Composite code | Holdings | Shares outstanding | Net assets |
|---|---|---|---|---|---|
| NBDS | disrupters-etf | 3632 | 29 | 4,404,000 | $154.35M |
| NBET | energy-transition-infrastructure-etf | 3634 | 30 | 1,375,001 | $53.93M |

## 15. Matthews (tested Dec 16, 2026)

**Date check (Dec 16, 2026): next day.** The holdings labeled 12/16/2026 carry Dec 15 closing prices (TSMC, SK hynix, Samsung and MediaTek match Roundhill's and Amplify's Dec 15 files to the cent). The collector files them under the trading day before. On Dec 16 the Fund Assets and NAV on the page were both dated 12/15, so they pair up.

**Collector status (Dec 16, 2026): live** (`collector/readers/matthews.py`).

- The table is `id="tblDailyTopHoldings"`. Its heading says "Top 10 Holdings" but it lists every holding. The last "TOTAL" row is only the top 10 and is skipped.
- "CASH AND OTHERS" and the "CURR" lines (named by currency code, for example "INR") are saved as cash. Weights have one decimal.
- Shares outstanding: Fund Assets ÷ NAV, only when both have the same date. Margin from the rounding: about +/- 300 to 600 shares.
- **Watch:** on Dec 16 the holdings for MINV and MKOR added up to about 20% less than the Dec 15 Fund Assets (MEMS 6% less), while the weights still added to 100%. Most likely shares were redeemed on Dec 15 and the next-day basket already shows it. If so, the next days' Fund Assets will drop to match. The reader notes any gap over 5% in each run's status.

First run (Dec 15): MINV 42 lines, MCHS 47, MKOR 52, MEMS 87. Every stock got a real ID (by SEDOL; Intercorp, which has no SEDOL on the page, by its US ticker).

**The full holdings list is a plain HTML table on each fund page.** A simple page download gets it:

```
https://www.matthewsasia.com/funds/etfs/{fund slug}/
```

- Table columns: Ticker, Name, SEDOL, Market Value, Shares, % Net Assets.
- The table heading carries the date, for example "Holdings (as of 12/16/2026)". Matthews posts the current day's basket.
- The page's "Download Holdings" button builds the file inside the browser from this same table, so the table is the source.
- The same page has **Fund Assets** (rounded to $10,000, with its date) and the **NAV** (with its own date, usually a day earlier).

| Ticker | Fund slug | Holdings rows | Fund assets (12/15) | NAV shown |
|---|---|---|---|---|
| MINV | asia-innovators-active-etf | 44 | $144.30M | $41.05 |
| MCHS | china-innovators-active-etf | 54 | $13.28M | $33.34 |
| MKOR | korea-active-etf | 54 | $106.29M | $48.74 |
| MEMS | emerging-markets-discovery-active-etf | 89 | $19.37M | $27.26 |

**Shares outstanding is not published.** Workaround, same as Janus and Goldman: fund assets ÷ NAV. **The two numbers must be from the same date.** On the page, fund assets were dated 12/15 while the NAV shown was from 12/14, so the script should save the NAV every day and pair each day's fund assets with that same day's NAV. Rough estimates using the mismatched pair: MINV about 3.5M shares, MCHS about 398,000, MKOR about 2.18M, MEMS about 711,000.

## 16. BlackRock / iShares (tested Dec 16, 2026)

**Date check (Dec 16, 2026): same day.** "Fund Holdings as of Dec 15, 2026" carries Dec 15 prices (Anthropic 129.22 and Broadcom 349.95 match Baron's and Goldman's Dec 15 files). Each file updates on its own schedule, so the reader takes the date from inside each file. At midday Dec 16, TEK, IHAK and IDRV were still dated Dec 14.

**Collector status (Dec 16, 2026): live** (`collector/readers/blackrock.py`). Requests from GitHub's servers worked.

- **No CUSIP, ISIN or SEDOL in the file**, only ticker and exchange. The reader turns the exchange name into its Bloomberg exchange code and writes the ticker the way OpenFIGI expects ("6857 JP", "RR/ LN", "BRK/B", "SAABB SS"). First run: 1,065 of 1,068 stock lines got real IDs. A check of the 749 distinct ticker matches found no wrong companies (only spelling differences in names).
- ST Engineering is listed as "S63" (its Singapore exchange code); `company_links.csv` maps it to Bloomberg's STE.
- "NO MARKET (E.G. UNLISTED)" lines are private or locked-up lots: BAI's Anthropic lockup lots ("ANTHROPIC LKUP 5 Prvt") link to Anthropic through `company_links.csv` and are marked restricted; OpenAI Series C and D are labeled PRIVATE. An "ACCTON ... DUMMY" placeholder line is saved as other.
- Line types: Equity = stock, Money Market = money_market, Cash and Cash Collateral = cash, Futures = future (market value 0, as given), FX forwards = other.
- The file does not give net assets or NAV, so only shares outstanding is saved in `fund_stats.csv`.

**Each fund has a "latest holdings" CSV at a simple address**, and it includes exact shares outstanding at the top:

```
https://www.ishares.com/us/products/{product id}/{fund slug}/latest-holdings.csv
```

The file looks like this:

```
iShares A.I. Innovation and Tech Active ETF
Fund Holdings as of,"Dec 14, 2026"
Inception Date,"Oct 21, 2024"
Shares Outstanding,"319,080,000.00"
...
Ticker,Name,Sector,Asset Class,Market Value,Weight (%),Notional Value,Quantity,Price,Location,Exchange,Currency,FX Rate,Market Currency,Accrual Date
"AVGO","BROADCOM INC","Information Technology","Equity","737,753,310.00","6.77",...
```

- The first few lines are fund info (date, shares outstanding). The holdings table starts at the line beginning with `Ticker,Name`.
- Shares outstanding is for the same date as the holdings, so no date matching is needed.
- Each file updates on its own schedule during the day. On the morning of Dec 16, some files were dated Dec 15 and some still Dec 14, so the script should read the date inside the file, not assume it.
- Product ids and slugs come from iShares' public fund list: `https://www.ishares.com/us/product-screener/product-screener-v3.1.jsn`

All 13 checked:

| Ticker | Product path | Holdings date | Shares outstanding | Holdings rows |
|---|---|---|---|---|
| BAI | `339081/ishares-a-i-innovation-and-tech-active-etf` | Dec 14 | 319,080,000 | 85 |
| TEK | `339083/ishares-technology-opportunities-active-etf` | Dec 15 | 1,160,000 | 68 |
| RBTX | `354128/ishares-future-robotics-and-related-technologies-active-etf` | Dec 14 | 760,000 | 66 |
| IDEF | `343529/ishares-defense-industrials-and-tech-active-etf` | Dec 14 | 62,500,000 | 168 |
| THRO | `325384/ishares-u-s-thematic-rotation-active-etf` | Dec 15 | 268,880,000 | 294 |
| SOXX | `239705/ishares-semiconductor-etf` | Dec 15 | 298,000,000 | 35 |
| IGV | `239771/ishares-expanded-tech-software-sector-etf` | Dec 15 | 120,650,000 | 111 |
| IHAK | `307352/ishares-cybersecurity-and-tech-etf` | Dec 14 | 17,800,000 | 50 |
| ARTY | `297905/ishares-future-ai-tech-etf` | Dec 14 | 54,400,000 | 71 |
| AIBF | `353593/ishares-future-ai-beneficiaries-etf` | Dec 14 | 10,680,000 | 104 |
| IDGT | `239770/ishares-u-s-digital-infrastructure-and-real-estate-etf` | Dec 14 | 2,350,000 | 32 |
| POWR | `239653/ishares-u-s-power-infrastructure-etf` | Dec 14 | 17,950,000 | 82 |
| IDRV | `307332/ishares-self-driving-ev-and-tech-etf` | Dec 14 | 5,100,000 | 79 |


## 17. Fidelity (tested Dec 16, 2026)

This one was hidden. Fidelity's public quote pages only show **month-end** holdings from an outside data company. The real daily file is a **"Daily Holdings Report" PDF** in Fidelity's fund document library. The clue came from a Fidelity help page that says to open the ETF's prospectus and choose "Holdings & Reports" to find the daily full holdings file.

**Each daily PDF includes exact shares outstanding at the top**, for example:

```
Fund Name: FIDELITY DISRUPTIVE AUTOMATION ETF
Ticker Symbol: FBOT
Holding as of: 15-DEC-26
Current Shares Outstanding: 4,905,492
```

Then a table with Ticker, Live Cusip, ISIN, SEDOL, Security Name, Security Type, Currency, Coupon, Effective Date, Maturity, # Contracts, Par Value, Quantity and values.

**How the script gets it (3 steps, no AI, just page downloads):**

1. Open the document library for the fund's CUSIP. It forwards to a document page:
   ```
   https://fundresearch.fidelity.com/prospectus/eproredirect?clientId=Fidelity&applicationId=ETF&securityIdType=CUSIP&critical=N&securityId={CUSIP}
   ```
2. In that page's HTML, find the "Daily Holdings Report" entry. It looks like
   `getDocumentMenu('Fidelity','ETF','DALY','application/pdf','{CUSIP}','CUSIP','{collection id}',...)`.
   **The collection id changes every day**, so it must be read fresh each time.
3. Download the PDF:
   ```
   https://www.actionsxchangerepository.fidelity.com/ShowDocument/documentPDF.htm?clientId=Fidelity&applicationId=ETF&securityId={CUSIP}&docType=DALY&docFormat=pdf&securityIdType=CUSIP&collectionId={collection id}&criticalIndicator=Y&pdfReaderStatus=Y
   ```
   Then read it with a PDF library (for example `pdfplumber`).

All 7 checked on Dec 16, 2026 (every PDF downloaded fine):

| Ticker | CUSIP | Collection id seen |
|---|---|---|
| FBOT | 316092170 | 1117889 (file dated Dec 15) |
| FDTX | 316092139 | 1117921 |
| FDCF | 316092162 | 1117901 |
| FCLD | 316092246 | 1117893 |
| FDRV | 316092220 | 1117919 |
| FTEC | 316092808 | 1118027 (file dated Dec 16) |
| FRNW | 316092253 | 1118003 |

**Date check (Dec 16, 2026): same day.** "Holding as of: 15-DEC-26" carries Dec 15 prices (Nvidia 119.22 and Amazon 250.87 match other funds' Dec 15 files). The document's posting date (December 16) is the day after.

**Collector status (Dec 16, 2026): live** (`collector/readers/fidelity.py`). The document site works from GitHub's servers.

- Step 1 forwards with a small script (`window.location.href = '...'`), not a normal redirect, so the reader follows it itself.
- The PDF table has no lines, so the reader places each word in its column by its position under the header. The header repeats on each page, and column positions differ from file to file, so they are measured on every page.
- Every holding has CUSIP, ISIN and SEDOL. The PDF also has a "Total" line (net assets), saved with shares outstanding; NAV is saved as Total ÷ shares outstanding.
- Line types: Common Stock and ADRs = stock; Fidelity's Central Funds (securities lending and cash) and money market funds = money_market; currency lines and "NET OTHER ASSETS" = cash; futures = future (shares = number of contracts); rights (for example a CVR) = other.
- `pdfplumber` was added to `requirements.txt` to read the PDFs.

First run (Dec 15): FBOT 55 lines, FDTX 52, FDCF 39, FCLD 61, FDRV 62, FTEC 293, FRNW 66. In every fund the lines add up exactly to the PDF's Total, and every stock got a real ID (none by ticker alone).

## 18. First Trust (tested Dec 16, 2026)

**Date check (Dec 16, 2026): same day.** Holdings "as of 12/15/2026" carry Dec 15 prices (Amazon 250.87 matches other funds' Dec 15 files). The summary page's "Current Fund Data (as of 12/15/2026)" block has the same date.

**Collector status (Dec 16, 2026): live** (`collector/readers/firsttrust.py`).

- The holdings table is `class="fundSilverGrid"`. FPWR has no Classification column, so columns are read by their header names.
- Identifier is a Bloomberg-style ticker ("700.HK", "QQ/.LN"); the reader writes it as "700 HK". The CUSIP column holds a CUSIP for US stocks and a CINS number for foreign ones, and that is what the stocks matched on.
- Currency balances have Identifier "$USD", "$KRW" and so on, and are saved as cash.
- Shares outstanding, total net assets and closing NAV come from the summary page.

First run (Dec 15): all 15 funds saved, weights 99.96% to 100.06%. All 953 stock lines got real IDs (by CUSIP or CINS, none by ticker alone); a name check found no wrong matches.

**Two plain pages per fund, both readable with a simple download.** Only the ticker changes.

Full holdings (an HTML table with Security Name, Identifier, CUSIP, Classification, Shares / Quantity, Market Value, Weighting):

```
https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker={TICKER}
```

Exact shares outstanding ("Outstanding Shares"), total net assets and closing NAV:

```
https://www.ftportfolios.com/Retail/Etf/EtfSummary.aspx?Ticker={TICKER}
```

Holdings are the previous trading day's (as of 12/15/2026 when checked Dec 16). All 15 checked:

| Ticker | Holdings | Shares outstanding | Total net assets |
|---|---|---|---|
| FAI | 54 | 5,450,002 | $246,655,395 |
| ROBT | 118 | 12,850,002 | $650,067,187 |
| FTXL | 38 | 4,950,002 | $868,999,473 |
| CIBR | 47 | 182,900,002 | $19,502,023,448 |
| SKYY | 66 | 20,100,002 | $2,947,364,600 |
| NXTG | 108 | 3,500,002 | $403,849,240 |
| GRID | 130 | 64,650,002 | $9,689,378,742 |
| RCTR | 48 | 900,002 | $25,357,999 |
| FSPC | 52 | 150,002 | $2,532,655 |
| MISL | 45 | 11,050,002 | $461,068,759 |
| AIRR | 56 | 79,200,002 | $7,119,717,979 |
| QTEC | 48 | 14,000,002 | $3,595,997,679 |
| ILDR | 75 | 9,450,002 | $315,294,367 |
| FPWR | 65 | 900,002 | $31,721,802 |
| XPND | 51 | 1,000,002 | $34,242,580 |

## 19. Invesco (tested Dec 16, 2026)

**Collector status (Dec 16, 2026): paused.** The reader is written (`collector/readers/invesco.py`), but Invesco's data feed answers every request from GitHub's servers with an empty HTTP 406, even with the same `Accept` and `Origin` headers the website sends (a fresh answer, not a cached one). In a real browser it works. Treated as a block on scripts, like WisdomTree and Global X.

Checked in the browser on Dec 16 (useful if this is picked up later):

- **Date check: same day.** `effectiveDate` 2026-12-15 carries Dec 15 prices (Nvidia 119.22, Broadcom 349.95, Meta 657.72 match other funds' Dec 15 files).
- Weights add to 100% in all 11 funds. The prices feed gives exact `sharesOutstanding`, `nav` and (for most funds) `marketValue` (net assets), all dated 2026-12-15.
- Foreign tickers have no exchange ("700", "VOD"); the reader adds one from the stock's local currency. Most foreign lines also carry a CINS number.
- **Gap:** CQQQ lists about 100 China A-shares bought through Stock Connect with no ticker and no ID at all (for example "CAMBRICON TECH A (HK-C)"). Those could only be matched by name.

**Invesco's website reads from a public data feed, and the script can read it directly.** Funds are looked up by CUSIP (looking up by ticker does not work).

Full holdings (JSON):

```
https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/{CUSIP}/holdings/fund?idType=cusip&productType=ETF
```

- Leave out `loadType`. The site's own call uses `loadType=initial`, which returns only the top 10.
- Fields per holding: `ticker`, `issuerName`, `units`, `percentageOfTotalNetAssets`, `securityTypeName`, `marketValueBase`, `cusip`, `currency`. The file also has `effectiveDate` and `totalNumberOfHoldings`.

Exact shares outstanding (JSON, field `sharesOutstanding`):

```
https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/{CUSIP}/prices?idType=cusip&productType=ETF&variationType=priceListing
```

To find a fund's CUSIP: `https://www.invesco.com/us/financial-products/etfs/holdings?audienceType=Investor&ticker={TICKER}` forwards to the fund page, which contains the CUSIP.

All 11 checked (holdings dated 2026-12-15):

| Ticker | CUSIP | Holdings | Shares outstanding |
|---|---|---|---|
| PSI | 46137V647 | 34 | 15,470,000 |
| SOXQ | 46138G615 | 34 | 39,000,001 |
| IGPT | 46137V639 | 114 | 13,900,000 |
| KNCT | 46137V688 | 118 | 630,000 |
| CQQQ | 46138E800 | 226 | 39,900,000 |
| PTF | 46137V811 | 39 | 5,050,000 |
| QQQJ | 46138G631 | 108 | 27,020,001 |
| QQQS | 46138G482 | 205 | 530,001 |
| PPA | 46137V100 | 73 | 45,840,000 |
| PSCT | 46138E115 | 76 | 6,650,000 |
| QQI | 46138G367 | 103 | 480,001 |

**The date can run ahead (found Dec 24, 2026).** At 8am on Dec 24 the holdings said Dec 24 but had Dec 23 prices, so all 11 funds were saved under the wrong day and Dec 23 was reported lost. The files, 11 fund sizes and the QQQ price were moved to Dec 23. The price feed's date also moves before its new price is posted (Dec 17, 2026). Both are now caught: see `common.settled_day`, `collector/daycheck.py` and `invesco.from_inbox`.

## 20. State Street / SPDR (tested Dec 16, 2026)

**Date check (Dec 16, 2026): same day.** The holdings file has no market values, so prices were worked out from the weights (weight × total net assets ÷ shares). For 12 large stocks they match other funds' Dec 15 closing prices, all about 0.18% high, and are 1% to 3% off Dec 14's.

**Collector status (Dec 16, 2026): live** (`collector/readers/statestreet.py`).

- **No market value in the holdings file** (except TEKX). Market value and price are left blank rather than estimated from the weights, since that estimate runs about 0.18% high. Weights and shares held are exact.
- Columns are read by header name (TEKX has extra columns). Identifier is a CUSIP (US) or CINS (foreign); stocks matched on it.
- Identifier "999USDZ92", "999EURZ94" = currency balance (cash). Tickers like "IXTH7" with a month and year at the end of the name = future. The money market sweep ("SSI US GOV MONEY MARKET CLASS") = money_market.
- XLSR holds other State Street sector funds. Names are cut at 30 characters ("STATE STREET CONSUMER DISCRETI"), so any name starting "STATE STREET" other than State Street Corp itself (STT) is saved as a fund. KOMP's two OmniAb "EARNOUT" lines are saved as other.
- Shares outstanding, NAV and total net assets come from the NAV history file, for the same date as the holdings. Only that day is saved for now; the file holds every day back to each fund's start (570 to 6,589 days).
- `openpyxl` was added to `requirements.txt` to read the Excel files.

First run (Dec 15): all 15 funds saved, weights 99.77% to 100.01% (the small gaps are cash not listed as a line). 1,313 of 1,315 stock lines got real IDs (the 2 left are the OmniAb earnouts, now saved as other); none matched by ticker alone, and a name check found no wrong matches.

**Each fund has two Excel files (.xlsx) at predictable addresses.** Only the ticker (lowercase) changes.

Daily holdings:

```
https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/holdings-daily-us-en-{ticker}.xlsx
```

- Top rows: Fund Name, Ticker Symbol, "Holdings: As of 15-Dec-2026". Then columns: Name, Ticker, Identifier, SEDOL, Weight, Sector, Shares Held, Local Currency.
- Some disclaimer rows follow the holdings at the bottom; skip rows without a weight.

**NAV history, with exact shares outstanding for every day since the fund started:**

```
https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/navhist-us-en-{ticker}.xlsx
```

Columns: Date, NAV, Shares Outstanding, Total Net Assets. Newest day first.

**This is a big bonus.** We get years of daily money-in and money-out history for all 15 funds right away. No waiting to build it up.

All 15 checked (holdings as of 15-Dec-2026):

| Ticker | Holdings | Shares outstanding (12/15) | Days of history in NAV file |
|---|---|---|---|
| XLK | 79 | 685,061,794 | 5,953 |
| XSD | 48 | 6,625,000 | 5,405 |
| XSW | 131 | 2,720,000 | 3,982 |
| XITK | 95 | 330,000 | 2,900 |
| XNTK | 37 | 5,690,012 | 6,742 |
| KOMP | 499 | 41,195,000 | 2,201 |
| XAR | 52 | 22,025,000 | 3,982 |
| ROKT | 39 | 1,390,000 | 2,201 |
| FITE | 80 | 1,390,000 | 2,408 |
| CNRG | 39 | 2,055,000 | 2,201 |
| TEKX | 35 | 250,000 | 723 |
| XLSR | 30 | 16,620,000 | 2,091 |
| HAIL | 89 | 470,000 | 2,408 |
| SIMS | 54 | 180,000 | 2,408 |
| XTL | 41 | 1,900,000 | 4,152 |

The single "all SPDR funds" ZIP file mentioned in earlier notes is not needed, since these per-fund files have everything.

## 21. VanEck (tested Dec 16, 2026)

**Each fund has two Excel files (.xlsx).** They use the fund's page name (slug):

Daily holdings:

```
https://www.vaneck.com/us/en/investments/{fund slug}/downloads/holdings/
```

- First row: "Daily Holdings (%) 12/15/2026". Columns: Number, Ticker, Holding Name, Identifier (FIGI), Shares, Asset Class, Market Value (US$), Notional Value, % of Net Assets.
- The xlsx uses an `x:` prefix on its internal tags. Normal Python libraries like `openpyxl` handle that fine.

**NAV history, with daily fund size (AUM) to the cent, back to each fund's launch:**

```
https://www.vaneck.com/us/en/investments/{fund slug}/downloads/fundhistoprices/
```

Columns: Date, NAV, Change, % Change, Last Trade, Volume, Premium/Discount, % Premium/Discount, AUM, Index Level.

**Shares outstanding = AUM ÷ NAV** for the same row. Both numbers are precise, so this is effectively exact, and it works for every past day too. Like State Street, this gives years of money-flow history on day one.

The shorter address `https://www.vaneck.com/us/en/etf/equity/{ticker}/holdings/download/xlsx/` only works for some funds, so use the slug version.

**Date check (Dec 16, 2026): same day.** "Daily Holdings (%) 12/15/2026" carries Dec 15 prices (Nvidia 119.22 matches other funds' Dec 15 files). The NAV history row for 12/15/2026 is used for that day.

**Collector status (Dec 16, 2026): live** (`collector/readers/vaneck.py`).

- Every stock has a FIGI except two in RACK (Lumentum, Celestica), which matched by their US tickers. A name check found only renamed companies (for example Yandex is now Nebius).
- "-USD CASH-", "-CNY CASH-" and so on (Cash Bal) and "Other/Cash" are saved as cash.
- Shares outstanding = AUM ÷ NAV (saved as "derived"). The NAV has 4 decimals, so the margin is +/- 1 to 19 shares.
- MOO lists two Russian PhosAgro lines named "Private" (".PHOR1 RU", ".PHOR2 RU") with no FIGI; they stay UNMATCHED.

First run (Dec 15): all 9 funds saved, weights 99.97% to 100.06%.

All 9 checked (holdings dated 12/15/2026):

| Ticker | Fund slug | Holdings | Shares (fund size / NAV) | Days of history |
|---|---|---|---|---|
| SMH | semiconductor-etf-smh | 27 | 131,141,857 | 4,145 |
| SMHX | fabless-semiconductor-etf-smhx | 24 | 4,450,001 | 841 |
| SMHC | china-semiconductor-etf-smhc | 28 | 300,000 | 176 |
| RACK | data-center-supply-chain-etf-rack | 53 | 1,300,001 | 198 |
| IBOT | robotics-etf-ibot | 70 | 1,800,000 | 1,305 |
| WARP | space-etf-warp | 23 | 2,220,000 | 224 |
| NLR | uranium-nuclear-energy-etf-nlr | 30 | 29,866,646 | 5,244 |
| MOO | agribusiness-etf-moo | 56 | 13,000,000 | 5,230 |
| CNXT | chinext-innovators-etf-cnxt | 101 | 1,600,000 | 3,496 |

## 22 and 24. U.S. Global (WAR) and Tema (NASA) (added Dec 21, 2026)

Addresses, columns and date checks are at the top of each reader: `collector/readers/usglobal.py` and `tema.py`.

- **WAR** spreads across defense, chips, cybersecurity and data centers, so its theme is Broad tech and it counts as a general fund in the combos.
- **Gabelli (GCAD)** was removed on Dec 24, 2026: its site blocked about half the tries and never gave the fund size. The files as downloaded are still in `data/raw/Gabelli/`.
- **NASA** holds SpaceX both as listed shares and through a special purpose vehicle; both count as the same stock. Tema overwrites the previous file every evening, so only the newest file matches its name (details in `tema.py`).

## 25 to 27. Capital Group, Davis, Cohen & Steers, and funds for the rest of the market (added Dec 26, 2026)

Addresses, fields and date checks are at the top of each reader: `capitalgroup.py`, `davis.py` and `cohensteers.py` in `collector/readers/`. First run: all 22 new funds saved, every stock line matched except two private placements.

| Company | Funds | Holdings date | Shares outstanding |
|---|---|---|---|
| Capital Group | CGDV, CGUS, CGGR | Same day, posted a day late | Estimated: holdings total / NAV (+/- 0.01%) |
| Davis | DFNL | Same day | Exact |
| Cohen & Steers | CSRE | **Label is the next trading day** | Exact |
| State Street | XLF, KRE, KIE, XLE, XOP, XHB, XRT, XLP, XLRE, XLU, XLV, XTN | Same day | Exact, with daily history back to 2006 for most |
| T. Rowe Price | TFNS, TMED, TURF | Next day, like its other funds | Exact |
| JPMorgan | JAVA, JPRE | Same day | Exact |

- **T. Rowe Price tickers:** shares bought abroad carry a bare ticker that can be another company's in the US (AAL is Anglo American in London). `collector/ids.py` now only accepts a US ticker match for those lines when the names agree; the rest are in `company_links.csv`. This also corrected Siemens Energy (saved as Energizer) and Oxford Nanopore (saved as Onterris) in TNXT's files since Dec 15.
- **State Street share counts:** the prices in a file are its date's to the penny, but the number of shares already includes money that comes in or goes out the next morning (XRT on Dec 23, 2026: 6.65M fund shares' worth of stock against 8.6M reported). The daily comparison goes by what every holding did together, so this isn't mistaken for buying or selling.
- "CONTRA ..." lines are payout rights left from buyouts, saved as "other".

## 28 to 33. Virtus, Oakmark, MFS, Madison, Guinness Atkinson, Federated Hermes, and stock pickers for utilities and everyday goods (added Dec 27, 2026)

Thirteen manager-run funds with short lists (19 to 90 stocks), chosen because they own utilities, everyday goods, materials and stores that no tracked manager owned. Index copies, funds with hundreds of stocks and funds that hide their daily holdings were left out. All are in the `wide` group, so the paper trades don't see them. Addresses, fields and date checks are at the top of each reader in `collector/readers/`.

| Company | Funds | Holdings date | Shares outstanding |
|---|---|---|---|
| Virtus | UTES | **Label is the day the file is for, at the closing prices of the trading day before** | Exact |
| Oakmark | OAKM | **Label is the day the file is for, at the closing prices of the trading day before** | Estimated: fund assets / NAV |
| MFS | MFSV | Same day | Estimated: holdings total / NAV |
| Madison | DIVL | Next day, same file format as Roundhill | Exact |
| Guinness Atkinson | DIVS | Same day, two days on one page | Estimated: value / percent / NAV |
| Federated Hermes | FDV | **Told by the prices, not the label** | Estimated: holdings total / NAV |
| BlackRock | BILT | Same day | Exact |
| First Trust | EMLP | Same day | Exact |
| Cohen & Steers | CSIO, CSNR | Next day, like CSRE | Exact |
| Capital Group | CGCV | Same day, posted a day late | Estimated |
| T. Rowe Price | TCAF | Next day, like its other funds | Exact |
| Amplify | DIVO | Next day, like its other funds | Exact |

- **Federated Hermes** gave every line twice on Dec 26, once at Dec 24 prices and once at Dec 23's, in random order and both marked Dec 24. The reader pulls the two days apart by the fund total each line implies, and saves nothing unless each day adds up.
- **DIVS** adds up to about 104% because money the fund owes isn't listed.
- **BILT** has about 125 currency forwards, saved as "other". **DIVO** sells options on its stocks, saved as "option".
- **Tested and left out:** Fidelity FBCV, Franklin PVAL, T. Rowe TEQI and TDVG (hide their daily holdings); GQG GQGU (top 10 only); AllianceBernstein (monthly); Vanguard VUSV and VDIG (quarterly); BlackRock BDVL and BFLX, T. Rowe TMID and TSEE (hundreds of stocks); First Eagle USFE (under $10 million).

## 34 to 37. Thrivent, Touchstone, American Beacon, Harbor, and stock pickers for materials (added Dec 27, 2026)

| Company | Funds | Holdings date | Shares outstanding |
|---|---|---|---|
| Thrivent | TMVE | **Label is the day the file is for, at the closing prices of the trading day before** | Estimated: holdings total / NAV |
| Touchstone | DVND | Next day; the file has no date, the page does | Estimated: holdings total / NAV |
| American Beacon | MGNR | Same day, posted late | Exact |
| Harbor | GDIV | Same day, posted a day late | Exact |
| MFS | MMID | Same day | Estimated |

- **Tested and left out:** Harbor EPMV, EPSV and AEMV (under $10 million), Thrivent TSME (few large companies), Sprott METL (mostly miners), DWS NRES (no file a script can read).

## 38 to 40. Hotchkis & Wiley, Sound Income, Dana, and stock pickers for stores, travel and everyday goods (added Dec 27, 2026)

| Company | Funds | Holdings date | Shares outstanding |
|---|---|---|---|
| Hotchkis & Wiley | HWMV | **Label is the next trading day** | Estimated: whole fund's assets / the ETF's NAV |
| Sound Income | DIVY | **Label is the next trading day** | Exact |
| Dana | DIVE | **Label is the next trading day** | Exact |
| Davis | DWLD | Same day, like DFNL | Exact |
| Touchstone | LCF | Next day, like DVND | Estimated: holdings total / NAV |

- **HWMV** is one share class of an older mutual fund, and its holdings are the whole fund's. The file's own share count adds mutual fund shares ($68) to ETF shares ($24), so the reader counts the whole fund in ETF shares instead. Its size here is the whole fund's, much bigger than the ETF alone.
- **How they were found:** every US stock fund's own SEC report from 2026 was searched for the large companies no tracked manager owned. Nearly every fund that holds only stores, travel or everyday goods copies an index, so there are no specialists to add.
- **Tested and left out:** Principal Value PY and Hennessy STNC (follow rules or a computer model), Alpha Brands LOGO (its file is not updated every day: on Dec 26 it still had Dec 22 holdings), YALL (its list is a shared Google Sheet), Bahl & Gaynor BGIG and BGDV, Principal LCAP, BCHP and PGRW (clean files, but add little), BNY BKDV (its site refuses scripts), Brandes BUSA and Transamerica TALV (no daily file found).

## Incomplete files, and price symbols (added Dec 27, 2026)

- **Incomplete files:** a list that is clearly only a part of a fund (or the same list twice) is refused before it is saved, for every company (`incomplete` in `collector/common.py`). The next run tries again, and the missing-day alarm goes off if a whole file never comes. All 1,263 files saved up to Dec 26 pass; cut in half, more than 99% are refused.
- **Price symbols:** `data/labels/price_symbols.csv` gives the price symbol of 242 foreign stocks whose ticker can't be turned into one (India, Shenzhen, Nordic share classes, small Canadian exchanges and others). Each was accepted because its prices match what the funds report, or by its home exchange when there were too few days to compare.

## Notes for the rest

- **History:** older holdings can be filled in from SEC Form N-PORT filings. These are quarterly and delayed, so they only work for backfill.
