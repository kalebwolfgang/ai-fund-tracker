"""Franklin Templeton: holdings come from Franklin's public data service (GraphQL).

POST https://www.franklintempleton.com/api/pds/price-and-performance?op=Holdings
  dailyholdings: fundid, asofdate (MM/DD/YYYY), secticker, isinsecnbr, cusipnbr,
  secname, quantityshrpar, pctofnetassets (percent), mktvalue, assetclasscatg,
  mktcurr. Empty values are written as "—".

POST ...?op=FundFact  ->  row with elemnamestd "SHARES_OUTSTANDING" (exact) and its asofdate.

DATE RULE: same-day labeling (Dec 15 MSFT price matches Alger's Dec 15 file).
"""

import json

from collector import common

COMPANY = "Franklin Templeton"
API = "https://www.franklintempleton.com/api/pds/price-and-performance?op={}"

PRODUCT_IDS = {"IQM": "29098", "HELX": "29097", "XDAT": "30780", "FFOG": "36370"}

HOLDINGS_QUERY = (
    "query Holdings($productId: String!, $countryCode: String!, $languageCode: String!) "
    "{ Portfolio(fundid: $productId, countrycode: $countryCode, languagecode: $languageCode) "
    "{ portfolio { dailyholdings { fundid asofdate secticker isinsecnbr cusipnbr secname "
    "quantityshrpar sctrname pctofnetassets mktvalue notionalmktvalue assetclasscatg mktcurr } } } }"
)
FACT_QUERY = (
    "query FundFact($productId: String!, $countryCode: String!, $shareClassCode: String!, "
    "$languageCode: String!) { FundFact(fundid: $productId, shareclasscode: $shareClassCode, "
    "countrycode: $countryCode, languagecode: $languageCode) { elemnamestd elemvalue asofdate } }"
)

TYPE_MAP = {
    "COMMON STOCK": "stock",
    "FOREIGN STOCK": "stock",
    "PREFERRED STOCK": "stock",
    "MONEY MARKET": "money_market",
    "CASH": "cash",
    "WARRANTS": "other",
}


def ask(op, query, variables):
    r = common.requests.post(
        API.format(op),
        json={"query": query, "variables": variables},
        headers={**common.HEADERS, "Content-Type": "application/json", "Accept": "application/json"},
        timeout=60,
    )
    key = f"{API.format(op)}#{op}-{variables.get('productId')}"
    common.note_response(key, r)
    if op != "Holdings":                # holdings are already saved whole in data/raw
        common.keep_page(key, r)
    if r.status_code != 200:
        raise RuntimeError(f"{op}: HTTP {r.status_code} from server '{r.headers.get('server', '?')}'")
    return r.json()


def blank(v):
    v = (v or "").strip()
    return "" if v in ("—", "-", "--") else v


def to_row(fund, as_of, label, h):
    cls = (h.get("assetclasscatg") or "").upper()
    name = h.get("secname") or ""
    line_type = TYPE_MAP.get(cls)
    currency = ""
    if line_type == "cash":
        currency = blank(h.get("mktcurr")) or "USD"
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=blank(h.get("secticker")),
        ids=[blank(h.get("isinsecnbr")), blank(h.get("cusipnbr"))],
        shares=common.to_number(blank(h.get("quantityshrpar"))),
        market_value_usd=common.to_number(blank(h.get("mktvalue"))),
        weight_pct=common.weight_to_pct(blank(h.get("pctofnetassets")), is_fraction=False),
        currency=currency,
        line_type=line_type,
        security_type=cls,
    )


def run():
    report = {"source": API.format("Holdings"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            pid = PRODUCT_IDS[fund]
            data = ask("Holdings", HOLDINGS_QUERY, {"productId": pid, "countryCode": "US", "languageCode": "en_US"})
            holdings = data["data"]["Portfolio"]["portfolio"]["dailyholdings"] or []
            if not holdings:
                raise RuntimeError("no holdings returned")
            label = sorted({h["asofdate"] for h in holdings if h.get("asofdate")})[-1]
            as_of = common.parse_date(label, ["%m/%d/%Y"])
            holdings = [h for h in holdings if h.get("asofdate") == label]
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json", json.dumps(holdings, indent=1))

            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            facts = ask("FundFact", FACT_QUERY, {"productId": pid, "countryCode": "US",
                                                 "languageCode": "en_US", "shareClassCode": "SINGLCLASS"})
            so = next((f for f in (facts["data"]["FundFact"] or []) if f.get("elemnamestd") == "SHARES_OUTSTANDING"), None)
            if so and so.get("asofdate"):
                stats.append(common.stats_row(
                    fund, common.parse_date(so["asofdate"], ["%m/%d/%Y"]), so["asofdate"],
                    shares_outstanding=common.to_number(so["elemvalue"]),
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {so['elemvalue']} as of {so['asofdate']}"
            else:
                so_note = "shares outstanding NOT found"

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
