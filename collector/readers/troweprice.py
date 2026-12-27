"""T. Rowe Price: holdings and fund data are built into each fund page.

Page: https://www.troweprice.com/financial-intermediary/us/en/investments/etfs/{page}.html
  The data sits in HTML attributes with &quot; in place of quote marks.
  - "effectiveDate":"2026-12-16T00:00:00Z","holdings":[{name, tickerSymbol,
    prioritizedIdentifier (CUSIP), isin, shareQuantity, marketValue,
    percentageTotalNetAssets (percent), investmentType ("LT" = security,
    null = cash or currency)}, ...]
  - "marketDataValues":{navPrice, totalAssets, outstandingShares (exact),
    asOfDate "2026-12-15T00:00:00Z"}

DATE RULE: the holdings effectiveDate is the NEXT trading day (Dec 16 label,
Dec 15 closing prices: NVDA, AVGO and MSFT match other funds' Dec 15 files).
So as_of = the trading day before effectiveDate. Fund data uses its own
asOfDate, which is the real date.
"""

import html
import json
import re

from collector import common

COMPANY = "T. Rowe Price"
PAGE = "https://www.troweprice.com/financial-intermediary/us/en/investments/etfs/{}.html"
PAGES = {
    "TTEQ": "technology-etf",
    "TNXT": "innovation-leaders-etf",
    "TDNA": "biotech-etf",
    "TMSL": "small-mid-cap-etf",
    "TFNS": "financials-etf",
    "TMED": "health-care-etf",
    "TURF": "natural-resources-etf",
    "TCAF": "capital-appreciation-equity-etf",
}


def json_after(text, start):
    """Decode the JSON value that begins at text[start]."""
    value, _ = json.JSONDecoder().raw_decode(text, start)
    return value


def read_page(raw):
    # Undo the HTML escaping (&quot; for ", &#92; for a backslash, and so on).
    t = html.unescape(raw)
    m = re.search(r'"effectiveDate":"(\d{4}-\d{2}-\d{2})T[^"]*","holdings":\[', t)
    if not m:
        raise RuntimeError("holdings list not found in page")
    holdings = json_after(t, m.end() - 1)
    label = m.group(1)

    # Fund data: read the few fields we need one by one (the surrounding block
    # also holds long disclaimer text that is not needed).
    facts = {}
    k = t.find('"marketDataValues":')
    if k >= 0:
        block = t[k:k + 3000]
        for key in ("navPrice", "totalAssets", "outstandingShares"):
            m2 = re.search(r'"%s":(-?[\d.]+)' % key, block)
            if m2:
                facts[key] = float(m2.group(1))
        m2 = re.search(r'"asOfDate":"([^"]+)"', block)
        if m2:
            facts["asOfDate"] = m2.group(1)
    return label, holdings, facts


def to_row(fund, as_of, label, h):
    name = h.get("name") or ""
    inv = h.get("investmentType")
    line_type = currency = None
    if not inv:
        if "FX CONTRACT" in name.upper():
            line_type = "other"
        else:
            line_type = "cash"
            currency = common.currency_from_name(name.replace(" CURRENCY", "")) or (
                "USD" if "USD" in name.upper() or "CASH" in name.upper() else "")
    elif re.search(r"^CONTRA |\bWTS\b", name.upper()):
        line_type = "other"           # a leftover payout right from a buyout, or a warrant
    ids = [] if line_type else [h.get("isin"), h.get("prioritizedIdentifier")]
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker="" if line_type else (h.get("tickerSymbol") or ""),
        ids=ids if line_type != "other" or not inv else [h.get("prioritizedIdentifier")],
        shares=common.to_number(h.get("shareQuantity")),
        market_value_usd=common.to_number(h.get("marketValue")),
        weight_pct=common.weight_to_pct(h.get("percentageTotalNetAssets"), is_fraction=False),
        currency=currency or "",
        line_type=line_type,
    )


def run():
    report = {"source": PAGE.format("{page}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(PAGE.format(PAGES[fund]))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, holdings, facts = read_page(r.text)
            as_of = common.previous_trading_day(common.parse_date(label, ["%Y-%m-%d"]))
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json",
                            json.dumps({"effectiveDate": label, "holdings": holdings, "fund": facts}, indent=1))

            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            if facts.get("outstandingShares") and facts.get("asOfDate"):
                fdate = facts["asOfDate"][:10]
                stats.append(common.stats_row(
                    fund, common.parse_date(fdate, ["%Y-%m-%d"]), facts["asOfDate"],
                    shares_outstanding=facts["outstandingShares"],
                    net_assets_usd=facts.get("totalAssets"),
                    nav=facts.get("navPrice"),
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {facts['outstandingShares']:,.0f} as of {fdate}"
            else:
                so_note = "shares outstanding NOT found"

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} (label {label}) {types}; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
