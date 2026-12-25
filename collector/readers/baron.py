"""Baron: daily holdings and NAV are built into each fund page.

Page: https://www.baroncapitalgroup.com/product-detail/{slug}
  The page data sits in <script id="__NEXT_DATA__"> as JSON, under
  props.pageProps.resource:
  - field_etf_daily_holdings_json.fund_api_data: asofDate "2026-12-15" and
    data [{holding, ticker, weight "7.76%", market_value "$17,622,693.75"
    (negative as "($4,262.55)"), quantity "118,075", cusip, isin, sedol,
    currency_code}, ...]. It also names the day's CSV (current_file_name),
    which holds the same lines, so the page is the source.
  - field_portfolio_nav_json.data.data[0]: nav "$25.55", nav_date.

DATE RULE: same day. asofDate 2026-12-15 carries Dec 15 closing prices
(NVDA, AVGO, AMZN, META, TSM matched other funds' Dec 15 files, checked
Dec 16, 2026). The NAV on the page is for the same date.

SHARES OUTSTANDING: Baron does not publish it. Estimate = all holdings'
market values added up (includes the cash and "other assets and
liabilities" lines, so this is net assets) / NAV of the same date.
Saved as "estimated", +/- 1%. Skipped if the NAV date differs from the
holdings date.

Private company lines (for example "LEGORA, INC. SERIES E") have no ticker
or ISIN, only a made-up CUSIP. Their ID goes in other_id so the stock ID
step labels them PRIVATE, and they are marked restricted.
"""

import json
import re

from collector import common

COMPANY = "Baron"
PAGE = "https://www.baroncapitalgroup.com/product-detail/{}"
SLUGS = {
    "BCTK": "baron-technology-etf-bctk",
    "RONB": "baron-first-principles-etf-ronb",
}


def page_data(raw_html):
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', raw_html, re.S)
    if not m:
        raise RuntimeError("page data (__NEXT_DATA__) not found")
    return json.loads(m.group(1))["props"]["pageProps"]["resource"]


def read_page(raw_html):
    res = page_data(raw_html)
    block = res.get("field_etf_daily_holdings_json") or {}
    api = block.get("fund_api_data") or {}
    if not api.get("data"):
        raise RuntimeError("daily holdings not found in page data")
    nav_rows = ((res.get("field_portfolio_nav_json") or {}).get("data") or {}).get("data") or []
    nav = nav_rows[0] if nav_rows else {}
    return {
        "asofDate": api.get("asofDate"),
        "file": block.get("current_file_name"),
        "holdings": api["data"],
        "nav": nav.get("nav"),
        "nav_date": (nav.get("nav_date") or "")[:10],
    }


def to_row(fund, as_of, label, h):
    name = (h.get("holding") or "").strip()
    ticker = (h.get("ticker") or "").strip()
    upper = name.upper()
    line_type = None
    restricted = False
    ids = [h.get("isin"), h.get("cusip"), h.get("sedol")]
    if "CASH" in upper or "CURRENCY" in upper or "OTHER ASSETS AND LIABILITIES" in upper:
        line_type = "cash"
        ids = []
    elif not ticker and not h.get("isin"):
        # Private company (no public ID): keep its CUSIP as other_id.
        line_type = "stock"
        restricted = True
        ids = []
    row = common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=ids,
        shares=common.to_number(h.get("quantity")),
        market_value_usd=common.to_number(h.get("market_value")),
        weight_pct=common.weight_to_pct(h.get("weight"), is_fraction=False),
        currency=h.get("currency_code") or "",
        line_type=line_type,
    )
    if restricted:
        if h.get("cusip"):
            row["other_id"] = h["cusip"].strip()
        row["restricted"] = "yes"
    return row


def estimate_stats(fund, as_of, label, rows, nav_text, nav_date):
    nav = common.to_number(nav_text)
    total = sum(r["market_value_usd"] or 0 for r in rows)
    if not nav or nav_date != as_of.isoformat():
        return None, f"NAV date {nav_date or 'missing'} does not match holdings {as_of}"
    shares = round(total / nav)
    stat = common.stats_row(
        fund, as_of, label,
        shares_outstanding=shares,
        net_assets_usd=round(total, 2),
        nav=nav,
        shares_method="estimated", shares_margin="+/- 1%",
        source=f"{COMPANY} (holdings total / NAV)",
    )
    return stat, f"estimated shares out {shares:,} (total ${total:,.0f} / NAV {nav})"


def run():
    report = {"source": PAGE.format("{slug}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(PAGE.format(SLUGS[fund]))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            data = read_page(r.text)
            label = data["asofDate"]
            as_of = common.parse_date(label, ["%Y-%m-%d"])
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json", json.dumps(data, indent=1))

            rows = [to_row(fund, as_of, label, h) for h in data["holdings"]]
            saved = common.save_holdings(fund, as_of, rows)

            stat, so_note = estimate_stats(fund, as_of, label, rows, data["nav"], data["nav_date"])
            if stat:
                stats.append(stat)
            else:
                waiting = common.stats_current(fund, as_of)
                so_note = ("shares outstanding waiting for the page to finish updating: " if waiting else
                           "shares outstanding NOT estimated: ") + so_note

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
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT estimated" in v]
    if problems:
        report["problems"] = problems
    return report
