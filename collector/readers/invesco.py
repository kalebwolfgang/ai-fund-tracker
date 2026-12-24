"""Invesco: the public data feed behind Invesco's website (JSON).

Holdings: https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/{CUSIP}/holdings/fund?idType=cusip&productType=ETF
  (leave out loadType: the site's loadType=initial gives only the top 10).
  {effectiveDate, totalNumberOfHoldings, holdings: [{ticker, issuerName,
  units, percentageOfTotalNetAssets (percent), securityTypeName,
  securityTypeCode (COM, ADR, GDR, DR, REIT, MMT, CURR, UCURR, CURRCOL, RTS,
  IFUT, SYN, ...), marketValueBase (USD), cusip (CUSIP, or a CINS number for
  foreign stocks), localCurrencyName}]}. Names are HTML-escaped ("&amp;").
Fund data: .../shareclasses/{CUSIP}/prices?idType=cusip&productType=ETF&variationType=priceListing
  {effectiveDate, nav, marketValue (net assets, sometimes null),
  sharesOutstanding (exact)}.
The feed answers only with the headers the website itself sends (Accept:
application/json and Origin: https://www.invesco.com). Without them its cache
returns an empty HTTP 406.

DATE RULE: same day. effectiveDate 2026-12-15 carries Dec 15 prices (NVDA
119.22, AVGO 349.95, META 657.72 match other funds' Dec 15 files). On weekends the
effectiveDate can be the calendar day (Sunday, Dec 20 carried Friday Dec 18
prices), so a weekend or holiday date is filed under the trading day before.
The date can also run AHEAD: at 8am on Dec 24, 2026 the holdings said Dec 24 but
carried Dec 23 prices. A day whose trading isn't over is never accepted
(common.settled_day), and the inbox checks the prices against other companies'
files (collector/daycheck.py). The prices feed's date moves before its new price
is posted (Dec 17, 2026 evening: new date, Dec 16 price), so a price equal to the
last one saved is not saved again under a new date.

STOCK IDS: foreign tickers have no exchange ("700", "VOD"). The reader adds
the exchange from the stock's local currency when that points to one market
("700 HK", "VOD LN"). Euro stocks (several possible markets) keep the ticker
only in other_id, so they are matched by their CINS number, never by a US
ticker. Watch: CQQQ lists many China A-shares bought through Stock Connect
with no ticker and no ID at all (for example "CAMBRICON TECH A (HK-C)").
"""

import html as htmllib
import json

import requests

from collector import common

COMPANY = "Invesco"
BASE = "https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/{}/"
HOLDINGS = BASE + "holdings/fund?idType=cusip&productType=ETF"
PRICES = BASE + "prices?idType=cusip&productType=ETF&variationType=priceListing"
CUSIPS = {
    "PSI": "46137V647", "SOXQ": "46138G615", "IGPT": "46137V639", "KNCT": "46137V688",
    "CQQQ": "46138E800", "PTF": "46137V811", "QQQJ": "46138G631", "QQQS": "46138G482",
    "PPA": "46137V100", "PSCT": "46138E115", "QQI": "46138G367",
}

# Local currency -> the one stock market it points to (Bloomberg exchange code).
MARKET = {
    "HONG KONG DOLLAR": "HK", "YUAN RENMINBI": "CH", "BRITISH PENNY (PENCE)": "LN",
    "POUND STERLING": "LN", "JAPANESE YEN": "JP", "NEW TAIWAN DOLLAR": "TT",
    "SOUTH KOREAN WON": "KS", "SWEDISH KRONA": "SS", "SWISS FRANC": "SW", "DANISH KRONE": "DC",
    "NORWEGIAN KRONE": "NO", "AUSTRALIAN DOLLAR": "AU", "NEW ZEALAND DOLLAR": "NZ",
    "CANADIAN DOLLAR": "CN", "BRAZILIAN REAL": "BZ", "INDIAN RUPEE": "IN",
    "NEW ISRAELI SHEQEL": "IT", "SINGAPORE DOLLAR": "SP", "SOUTH AFRICAN RAND": "SJ",
    "POLISH ZLOTY": "PW", "FORINT": "HB", "THAI BAHT": "TB", "PHILIPPINE PESO": "PM",
    "MEXICAN PESO": "MM",
}
STOCK_CODES = {"COM", "ADR", "GDR", "DR", "DRNY", "REIT", "PFD"}
HEADERS = {"Accept": "application/json", "Origin": "https://www.invesco.com",
           "Referer": "https://www.invesco.com/"}


def to_row(fund, as_of, label, h):
    h = {k: (None if v in ("", "null") else v) for k, v in h.items()}
    name = htmllib.unescape(h.get("issuerName") or "").strip()
    code = (h.get("securityTypeCode") or "").upper()
    ticker = (h.get("ticker") or "").strip()
    cusip = (h.get("cusip") or "").strip()
    local = (h.get("localCurrencyName") or "").strip().upper()
    ids = [cusip]
    other = ""
    currency = ""
    shares = common.to_number(h.get("units"))

    if code in STOCK_CODES:
        line_type = "stock"
        if local and local != "US DOLLAR" and ticker and " " not in ticker:
            exch = MARKET.get(local)
            if exch:
                ticker = f"{ticker} {exch}"
            else:
                other, ticker = ticker, ""   # market unknown: never look up as a US ticker
    elif code in ("CURR", "UCURR", "CURRCOL"):
        line_type = "cash"
        currency = ticker[:3] if len(ticker) >= 3 and ticker[:3].isalpha() else "USD"
        ticker, ids, shares = "", [], None
    elif code == "MMT":
        line_type = "money_market"
    elif code == "IFUT" or "FUT" in code:
        line_type, ids = "future", []
    elif code == "SYN":
        # "CONTRA FUTURE ...": the offsetting cash line Invesco books against a future
        line_type, ticker, ids, shares = "cash", "", [], None
        currency = "USD"
    elif code == "RTS":
        line_type = "other"
    else:
        line_type = common.guess_line_type(name, h.get("securityTypeName") or "", ticker)

    row = common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=ids,
        shares=shares,
        market_value_usd=common.to_number(h.get("marketValueBase")),
        weight_pct=common.weight_to_pct(h.get("percentageOfTotalNetAssets"), is_fraction=False),
        currency=currency,
        line_type=line_type,
    )
    if other and not row.get("other_id"):
        row["other_id"] = other
    return row


def run():
    report = {"source": HOLDINGS.format("{CUSIP}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            cusip = CUSIPS[fund]
            r = requests.get(HOLDINGS.format(cusip), headers={**common.HEADERS, **HEADERS}, timeout=60)
            common.note_response(HOLDINGS.format(cusip), r)
            if r.status_code != 200:
                common.save_raw(COMPANY, common.today_eastern(), f"debug_{fund}_{r.status_code}.txt",
                                f"{dict(r.headers)}\n\n{r.text[:3000]}")
                raise RuntimeError(f"holdings HTTP {r.status_code}")
            data = r.json()
            holdings = data.get("holdings") or []
            label = data.get("effectiveDate")
            if not holdings or not label:
                raise RuntimeError("holdings not found in answer")
            # On weekends the feed's effectiveDate can be the calendar day (Sunday)
            # while the holdings are still Friday's: file them under Friday.
            as_of = common.settled_day(common.parse_date(label, ["%Y-%m-%d"]))

            p = requests.get(PRICES.format(cusip), headers={**common.HEADERS, **HEADERS}, timeout=60)
            common.note_response(PRICES.format(cusip), p)
            facts = p.json() if p.status_code == 200 else {}

            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json",
                            json.dumps({"holdings": data, "prices": facts}, indent=1))
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            so = common.to_number(facts.get("sharesOutstanding"))
            if so and facts.get("effectiveDate"):
                d = common.parse_date(facts["effectiveDate"], ["%Y-%m-%d"])
                stats.append(common.stats_row(
                    fund, d, facts["effectiveDate"], shares_outstanding=so,
                    net_assets_usd=common.to_number(facts.get("marketValue")),
                    nav=common.to_number(facts.get("nav")),
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {so:,.0f} as of {d}"
            else:
                so_note = "shares outstanding NOT found"

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            weights = sum(x["weight_pct"] or 0 for x in rows)
            no_id = sum(1 for x in rows if x["line_type"] == "stock"
                        and not (x.get("ticker") or x.get("cusip") or x.get("isin") or x.get("sedol")))
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}, "
                f"weights {weights:.2f}%; {so_note}" + (f"; {no_id} stock lines with no ID" if no_id else "")
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report


def from_inbox(fund, label, facts, holdings):
    """Data saved by the browser routine (routine/invesco.js): the holdings
    feed's lines plus the prices feed (effectiveDate, nav, marketValue,
    sharesOutstanding)."""
    as_of = common.settled_day(common.parse_date(label[:10], ["%Y-%m-%d"]))
    rows = [to_row(fund, as_of, label, h) for h in holdings]
    stat, so_note = None, "shares outstanding NOT found"
    so = common.to_number(facts.get("sharesOutstanding"))
    if so and facts.get("effectiveDate"):
        d = common.settled_day(common.parse_date(facts["effectiveDate"][:10], ["%Y-%m-%d"]))
        last, nav = common.last_nav(fund), common.to_number(facts.get("nav"))
        if last and nav and last[0] < d.isoformat() and abs(last[1] - nav) < 1e-6:
            # The date moved but the price didn't: the new day's numbers aren't posted yet.
            return as_of, rows, None, f"price for {d} not posted yet (still {last[0]}'s)"
        stat = common.stats_row(
            fund, d, facts["effectiveDate"], shares_outstanding=so,
            net_assets_usd=common.to_number(facts.get("marketValue")),
            nav=common.to_number(facts.get("nav")),
            shares_method="reported", shares_margin="exact", source=COMPANY,
        )
        so_note = f"shares out {so:,.0f} as of {d}"
    return as_of, rows, stat, so_note
