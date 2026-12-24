# Data Standard

Every company reader must follow these rules, so all 158 funds can be compared side by side.

## 1. Every line is kept

Stocks, cash, money market funds, swaps, futures, options, bonds and anything else. Nothing is dropped. Each line gets a **line type**:

| line_type | Meaning |
|---|---|
| `stock` | Common or preferred stock, ADRs, private company shares |
| `fund` | Another ETF or fund held inside this one |
| `cash` | Cash, currency balances |
| `money_market` | Money market funds and cash sweep vehicles |
| `swap` | Swaps (total return swaps etc.) |
| `future` | Futures |
| `option` | Options |
| `bond` | Bonds, bills, notes |
| `other` | Anything that does not fit above |

Keeping cash lines lets us see when a fund is selling to build cash, versus money leaving the fund entirely (shares outstanding going down).

## 2. Dates

Each holdings line carries three dates:

| Field | Meaning |
|---|---|
| `as_of` | **The market close these holdings reflect.** This is the date used for all comparisons. |
| `as_of_label` | The date exactly as the company printed it. |
| `collected_at` | When our script downloaded it (UTC). Never used as the holdings date. |

Companies label dates differently. Each reader states its rule, for example:
- Most companies label holdings with the close they reflect: `as_of` = their label.
- Roundhill labels the file with the **next** trading day's basket: `as_of` = the trading day before their label.

Trading days skip weekends and NYSE holidays.

A company's label is checked, not trusted (since Dec 24, 2026): a day whose trading isn't over yet is never accepted, and for the companies collected by the Chrome add-on the stock prices must match that day in other companies' files (`collector/daycheck.py`). Every company gets the same price check in the alarm, which turns the run red if a file has the wrong day. Two gaps: Matthews holds too few US stocks to compare, and State Street publishes prices for only one of its funds (TEKX).

## 3. Stock IDs

Every ID the company gives is saved in its own column: `ticker`, `cusip`, `isin`, `sedol`, `figi`, `other_id`.

Then every line is matched to one master ID, `security_id`, using the free **OpenFIGI** lookup (`https://api.openfigi.com`). It returns the **share class FIGI**, a permanent ID that is the same for a stock no matter which fund or company lists it.

- Lookup order: FIGI, then ISIN, then CUSIP, then SEDOL, then ticker plus exchange.
- Every answer is saved in `data/securities.csv`, so each ID is looked up only once.
- Lines that cannot be matched (cash, swaps, private companies) get a clear made-up ID such as `CASH:USD` or `PRIVATE:ANTHROPIC`, so they can still be tracked over time.
- A company's US-listed ADR and its home-market shares (for example TSM and 2330 TT) get different FIGIs. A later step will link those to the same company.

## 4. Numbers

| Field | Rule |
|---|---|
| `shares` | Number of shares (or units, contracts, par) held |
| `market_value_usd` | Dollar value in US dollars |
| `weight_pct` | Percent of the fund. **5.25 means 5.25%**, always. Companies that give 0.0525 are converted. |
| `price_usd` | Always calculated the same way: `market_value_usd ÷ shares`. Blank if shares is zero or missing. |
| `currency` | The holding's local currency, when given |

## 5. Shares outstanding and fund size

Saved in `data/fund_stats.csv`, one row per fund per `as_of` date, **matched to the same date as the holdings**.

| Field | Meaning |
|---|---|
| `shares_outstanding` | Number of fund shares |
| `net_assets_usd` | Total fund size |
| `nav` | Price per fund share |
| `shares_method` | `reported` (the company gives it exactly), `derived` (calculated from precise numbers, effectively exact), or `estimated` |
| `shares_margin` | Expected accuracy: `exact`, or for example `+/- 400 shares` or `+/- 1%` |

**Margin check:** every so often (planned monthly) the estimated funds are checked against an independent number, such as the shares outstanding in the fund's SEC filings. That shows whether the estimates really stay within their stated margin.

## 6. Raw files

An exact copy of every downloaded file is kept in `data/raw/{company}/{as_of}/`, so anything can be re-processed later if a rule changes.

## 7. Restricted shares and linked companies

Some funds hold shares they can't sell yet: stock bought before an IPO, shares
under a lockup, Rule 144 restricted shares, or a stake held through a special
purpose vehicle (SPV). These are listed as separate lines, often with no ticker.

- **`restricted` column** (yes / no): "yes" when the line's name says it is
  restricted, pre-IPO, Rule 144, under a lockup, a private placement ("PP"),
  or an SPV, or when it was linked through `company_links.csv`. These lines can be
  priced below the public shares (in Dec 2026 Alger valued its locked Anthropic
  shares about 8% below the market price), which is worth tracking.
- **`company_links.csv`** (hand-kept, in the main folder): links a line with a
  made-up ID to the listed stock when the company has gone public. Each row has
  a name pattern, the listed stock's `security_id` and ticker, and a note.
  A line only gets linked after the normal stock ID lookup fails, so a linked
  line is never the regular listed share; it is marked `restricted` = yes. When
  a lockup ends, the restricted lot turns into regular shares; because both have
  the same `security_id`, that shows as no change rather than a sale plus a buy.
- When a private company in the funds goes public, add a row to
  `company_links.csv`. Already linked: Anthropic (ANT), SpaceX (SPCX).
  Checked and still private on Dec 16, 2026: OpenAI, Databricks, Vast Data,
  Figure AI.
