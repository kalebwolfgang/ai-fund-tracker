"""JPMorgan: one data request per fund gives holdings and fund data.

Source: https://am.jpmorgan.com/FundsMarketingHandler/product-data?cusip={CUSIP}&country=us&role=adv&language=en
  This is the data the fund page loads. It has the same lines as the daily
  holdings Excel file, plus a security ID that the Excel file leaves out.
  - fundData.dailyHoldingsAll: {effectiveDate "2026-12-15", data: [{
    securityDescription, securityTicker, securityId (CUSIP for US stocks,
    SEDOL for foreign ones, "CASH" or a currency code for cash), securityType
    ("DOMESTIC COMMON STOCK", "FOREIGN COMMON STOCK", "ADR", "MONEY MARKET",
    "CURRENCIES", ...), shares, marketValue, netAssetValuePercent (percent),
    currencyCode}, ...]}
  - fundData.shareClass.sharesOutstanding (exact), shareClass.nav.price (full
    precision) and nav.date; fundData.aum.netAsset and aum.date.
  The same shares outstanding appears on the fund's plain-text "Product Facts"
  page ({fund page}.md) as "Shares Outstanding As of 12/15/2026".

DATE RULE: same day. effectiveDate 2026-12-15 carries Dec 15 closing prices
(ANT 129.22 and META 657.72 match Baron's and Goldman's Dec 15 files).

Foreign tickers have no exchange ("700" for Tencent); the SEDOL in
securityId is what the stock ID step matches them on.

Weights: "% of Net Assets" can add to more than 100% when the fund owes money
that is not listed as a line (JCHI was 102.4% on Dec 15). Saved as given.
"""

import json

from collector import common

COMPANY = "JPMorgan"
URL = ("https://am.jpmorgan.com/FundsMarketingHandler/product-data"
       "?cusip={}&country=us&role=adv&language=en")
CUSIPS = {
    "JTEK": "46654Q732",
    "JGRO": "46654Q609",
    "JDOC": "46654Q765",
    "JCHI": "46654Q880",
    "JAVA": "46641Q167",
    "JPRE": "46641Q126",
}


def to_row(fund, as_of, label, h):
    name = (h.get("securityDescription") or "").strip()
    sec_type = (h.get("securityType") or "").upper()
    sec_id = (h.get("securityId") or "").strip()
    ticker = (h.get("securityTicker") or "").strip()
    currency = (h.get("currencyCode") or "").strip()
    line_type = None
    ids = [sec_id]
    shares = common.to_number(h.get("shares"))
    if sec_type == "CURRENCIES":
        line_type = "cash"
        ids = []
        shares = None
        ticker = ""
        if currency == "USQ":   # "USD - FOR FUTURES": dollars set aside for futures
            currency = "USD"
    elif sec_type == "MONEY MARKET":
        line_type = "money_market"
    elif "FUTURE" in sec_type:
        line_type = "future"
    elif "OPTION" in sec_type:
        line_type = "option"
    elif "SWAP" in sec_type:
        line_type = "swap"
    elif "COMMON STOCK" in sec_type or "PREFERRED" in sec_type or sec_type in ("ADR", "GDR", "REIT"):
        line_type = "stock"
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=ids,
        shares=shares,
        market_value_usd=common.to_number(h.get("marketValue")),
        weight_pct=common.weight_to_pct(h.get("netAssetValuePercent"), is_fraction=False),
        currency=currency,
        line_type=line_type,
        security_type=sec_type,
    )


def run():
    report = {"source": URL.format("{cusip}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(URL.format(CUSIPS[fund]))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            data = (r.json() or {}).get("fundData") or {}
            block = data.get("dailyHoldingsAll") or {}
            holdings = block.get("data") or []
            label = block.get("effectiveDate")
            if not holdings or not label:
                raise RuntimeError("holdings not found in answer")
            as_of = common.parse_date(label, ["%Y-%m-%d"])

            share_class = data.get("shareClass") or {}
            nav_block = share_class.get("nav") or {}
            aum = data.get("aum") or {}
            facts = {
                "sharesOutstanding": share_class.get("sharesOutstanding"),
                "nav": nav_block.get("price"), "navDate": nav_block.get("navEffectiveDate") or nav_block.get("date"),
                "netAsset": aum.get("netAsset"), "aumDate": aum.get("date"),
            }
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json",
                            json.dumps({"effectiveDate": label, "holdings": holdings, "fund": facts}, indent=1))

            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            so = common.to_number(facts["sharesOutstanding"])
            nav_date = facts["navDate"]
            if so and nav_date:
                stats.append(common.stats_row(
                    fund, common.parse_date(nav_date, ["%Y-%m-%d"]), nav_date,
                    shares_outstanding=so,
                    net_assets_usd=facts["netAsset"] if facts["aumDate"] == nav_date else None,
                    nav=facts["nav"],
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {so:,.0f} as of {nav_date}"
            else:
                so_note = "shares outstanding NOT found"

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}, "
                f"weights {weights:.2f}%; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
