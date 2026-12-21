"""Goldman Sachs (including Innovator's LOUP): Goldman's fund data service.

Service: POST https://am.gs.com/services/funds with JSON
  {"operationName": "getFundsDetail", "variables": {..., "fundDetailRequest":
   {"country": "us", "language": "en", "audience": "institutions",
    "pvNumber": ..., "shareClassId": ...}}, "query": <the site's full query>}
  The query is kept word for word in queries/goldman_getFundsDetail.graphql.

What comes back, under data.fundsDetail:
  - allHoldings: {asAtDate, holdings: [{holding, ticker, isin, cusip, sedol,
    numberOfShares, marketValue, portfolio (weight, percent), date}, ...]}
  - quickStats: list of {label, value, suffix, asAtDate}. Used labels:
    netAssetValue (NAV, two decimals), totalFundAssetsDaily (millions,
    rounded to $10,000), numberOfOutstandingShares (LOUP only, exact).

DATE RULES (checked Dec 16, 2026):
  - GTOP, GTEK, GSGO, GDOC: same day. Holdings dated 2026-12-15 carry Dec 15
    closing prices (NVDA, AVGO, AMZN, META matched Baron's Dec 15 file).
  - LOUP (Innovator): next day. Holdings dated 2026-12-16 carry Dec 15 prices
    (DDOG, AXON, SNOW, SHOP match GTEK's Dec 15 holdings). Filed under the
    trading day before. Its fund data has its own correct date.

SHARES OUTSTANDING:
  - LOUP: reported exactly (numberOfOutstandingShares).
  - The other four: not published. Estimate = totalFundAssetsDaily / NAV,
    both from the same date. Margin worked out from the rounding of both
    numbers (fund assets to $10,000, NAV to 1 cent).

Cash: the four Goldman funds list each currency balance as its own line, with
the currency code as the ticker and "CSH_" codes in the ID fields
("TAIWANESE DOLLAR", ticker TWD, ISIN "CSH_TWD").
LOUP lists "Cash & Other" and a money market deposit account.
"""

import json
import math
import os
import time

import requests

from collector import common

COMPANY = "Goldman Sachs"
URL = "https://am.gs.com/services/funds"
QUERY_FILE = os.path.join(common.ROOT, "queries", "goldman_getFundsDetail.graphql")
FUNDS = {
    "GTOP": ("PV109507", "38149W432"),
    "GTEK": ("PV103849", "38149W812"),
    "GSGO": ("PV109510", "38149W440"),
    "GDOC": ("PV103944", "38149W770"),
    "LOUP": ("PV110151", "45782C862"),
}
NEXT_DAY_LABEL = {"LOUP"}


def request_body(pv, share_class, query):
    return {
        "operationName": "getFundsDetail",
        "variables": {
            "includeEtfLadderedFundOfFundsData": True,
            "includeCurrentHoldings": True,
            "includeAutocallableFundDetails": True,
            "fundDetailRequest": {
                "country": "us", "language": "en", "audience": "institutions",
                "pvNumber": pv, "shareClassId": share_class,
            },
        },
        "query": query,
    }


def fetch(pv, share_class, query):
    headers = dict(common.HEADERS)
    headers.update({"Content-Type": "application/json", "Accept": "application/json",
                    "Origin": "https://am.gs.com", "Referer": "https://am.gs.com/en-us/institutions/funds"})
    last = None
    for attempt in range(3):
        try:
            r = requests.post(URL, headers=headers, json=request_body(pv, share_class, query), timeout=60)
            break
        except requests.RequestException as e:
            last = e
            time.sleep(3 * (attempt + 1))
    else:
        raise last
    common.note_response(f"{URL}#{pv}-{share_class}", r)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}")
    detail = (r.json().get("data") or {}).get("fundsDetail")
    if not detail:
        raise RuntimeError(f"no fund data in answer: {r.text[:200]}")
    return detail


def quick_stats(detail):
    """{label: (value, suffix, asAtDate)} from quickStats."""
    return {q.get("label"): (q.get("value"), q.get("suffix"), q.get("asAtDate"))
            for q in detail.get("quickStats") or []}


def to_row(fund, as_of, label, h):
    name = (h.get("holding") or "").strip()
    ticker = (h.get("ticker") or "").strip()
    line_type = None
    currency = ""
    cash_code = str(h.get("isin") or h.get("sedol") or "").upper()
    if ticker.replace(" ", "").upper() in ("CASH&OTHER", "CASH") or name.upper().startswith("CASH"):
        line_type = "cash"
        currency = "USD"
    elif cash_code.startswith("CSH_"):
        # Currency balance: Goldman puts "CSH_TWD" in the ID fields and the
        # currency code in the ticker (for example "TAIWANESE DOLLAR").
        line_type = "cash"
        currency = cash_code[4:]
    if line_type or "MONEY MARKET" in name.upper():
        ticker = ""   # LOUP puts internal codes in the ticker for these
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=[] if line_type == "cash" else [h.get("isin"), h.get("cusip"), h.get("sedol")],
        shares=None if line_type == "cash" else common.to_number(h.get("numberOfShares")),
        market_value_usd=common.to_number(h.get("marketValue")),
        weight_pct=common.weight_to_pct(h.get("portfolio"), is_fraction=False),
        currency=currency,
        line_type=line_type,
    )


def fund_stats(fund, detail):
    """Returns (stats row or None, note)."""
    q = quick_stats(detail)
    nav_v, _, nav_date = q.get("netAssetValue", (None, None, None))
    assets_v, assets_suffix, assets_date = q.get("totalFundAssetsDaily", (None, None, None))
    so_v, _, so_date = q.get("numberOfOutstandingShares", (None, None, None))
    nav = common.to_number(nav_v)
    assets = common.to_number(assets_v)
    if assets is not None and (assets_suffix or "").upper() == "MM":
        assets *= 1_000_000

    if so_v and so_date:
        shares = common.to_number(so_v)
        stat = common.stats_row(
            fund, common.parse_date(so_date, ["%Y-%m-%d"]), so_date,
            shares_outstanding=shares, net_assets_usd=assets if assets_date == so_date else None,
            nav=nav if nav_date == so_date else None,
            shares_method="reported", shares_margin="exact", source=COMPANY,
        )
        return stat, f"shares out {shares:,.0f} as of {so_date}"

    if not (nav and assets and nav_date and nav_date == assets_date):
        return None, f"NAV ({nav_date}) and fund assets ({assets_date}) missing or not the same date"
    shares = assets / nav
    # Fund assets rounded to $10,000 (+/- 5,000) and NAV to 1 cent (+/- 0.005).
    margin = 5000 / nav + shares * 0.005 / nav
    margin = int(math.ceil(margin / 100.0) * 100)
    stat = common.stats_row(
        fund, common.parse_date(nav_date, ["%Y-%m-%d"]), nav_date,
        shares_outstanding=round(shares), net_assets_usd=round(assets, 2), nav=nav,
        shares_method="estimated", shares_margin=f"+/- {margin:,} shares",
        source=f"{COMPANY} (fund assets / NAV)",
    )
    return stat, f"estimated shares out {round(shares):,} +/- {margin:,} as of {nav_date}"


def run():
    report = {"source": URL, "funds": {}}
    stats = []
    with open(QUERY_FILE, encoding="utf-8") as f:
        query = f.read().strip()

    for fund in common.funds_for(COMPANY):
        try:
            pv, sc = FUNDS[fund]
            detail = fetch(pv, sc, query)
            holdings_block = detail.get("allHoldings") or {}
            holdings = holdings_block.get("holdings") or []
            label = holdings_block.get("asAtDate")
            if not holdings or not label:
                raise RuntimeError("holdings list not found")
            as_of = common.parse_date(label, ["%Y-%m-%d"])
            if fund in NEXT_DAY_LABEL:
                as_of = common.previous_trading_day(as_of)

            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json", json.dumps({
                "asAtDate": label, "holdings": holdings,
                "quickStats": detail.get("quickStats"), "basePrice": detail.get("basePrice"),
            }, indent=1))

            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            stat, so_note = fund_stats(fund, detail)
            if stat:
                if stat["as_of"] != as_of.isoformat():
                    so_note += f" (holdings are {as_of})"
                stats.append(stat)
            else:
                so_note = "shares outstanding NOT found: " + so_note

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} (label {label}) "
                f"{types}, weights {weights:.2f}%; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
