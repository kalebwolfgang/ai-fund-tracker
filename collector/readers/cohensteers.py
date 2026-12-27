"""Cohen & Steers: the answer that fills the fund page has every holding and the fund's size.

Source: https://www.cohenandsteers.com/wp-admin/admin-ajax.php?action=load_fund&id={post id}
  - meta.fullHoldings: [{holdingName, ticker, isin, cusip, sedol, securityType ("Common Stock",
    "Cash", "Currency Forward", "Other Assets"), accountWeight (percent), shares, marketValue,
    asOfDate "2026-12-24T00:00:00"}]
  - meta.shareClasses[0].characteristics: SharesOutstandingByShareClass (exact) and
    FundAssetsByShareClass, dated meta.fundDates.dailyAdditionalCharacteristicsUpdatedDate.

DATE RULE: next day. The holdings labeled Dec 24 carry Dec 23 closing prices (all 18 stocks
that other companies' Dec 23 files hold match, none match Dec 24; checked Dec 26, 2026). So
as_of = the trading day before the label. The size and share count carry their real date.

The holdings can add up to a little more or less than the fund's size: they already include
shares bought with money that came in that day (Dec 23, 2026: $916.0M against $904.2M).
"""

import json
import re

from collector import common

COMPANY = "Cohen & Steers"
URL = "https://www.cohenandsteers.com/wp-admin/admin-ajax.php?action=load_fund&id={}"
IDS = {"CSRE": 15098, "CSIO": 19412, "CSNR": 15081}
TYPES = {"common stock": "stock", "cash": "cash", "other assets": "cash", "currency forward": "other",
         "preferred stock": "stock", "reit": "stock", "adr": "stock", "american depository receipt": "stock",
         "warrant": "other", "accrued income": "cash", "etf": "fund"}


def ticker_of(t):
    """"LAND.LN" and "REI-U.CN" are a ticker and its exchange: saved as "LAND LN" and "REI-U CN", like everyone else's."""
    return re.sub(r"^(.+)\.([A-Z]{2})$", r"\1 \2", (t or "").strip())


def to_row(fund, as_of, label, h):
    kind = (h.get("securityType") or "").strip()
    line_type = TYPES.get(kind.lower())
    plain = line_type in ("cash", "other")
    return common.holding_row(
        fund, as_of, label, name=(h.get("holdingName") or "").strip(), ticker="" if plain else ticker_of(h.get("ticker")),
        ids=[] if plain else [x for x in (h.get("isin"), h.get("cusip"), h.get("sedol")) if x],
        shares=None if plain else common.to_number(h.get("shares")), market_value_usd=common.to_number(h.get("marketValue")),
        weight_pct=common.weight_to_pct(h.get("accountWeight"), is_fraction=False), currency="USD" if line_type == "cash" else "",
        line_type=line_type, security_type=kind)


def read(meta):
    """(label, holdings, facts)"""
    holdings = meta.get("fullHoldings") or []
    days = {(h.get("asOfDate") or "")[:10] for h in holdings}
    if len(days) != 1 or not holdings or "" in days:
        raise RuntimeError(f"holdings not found, or they carry several dates: {sorted(days)}")
    c = ((meta.get("shareClasses") or [{}])[0].get("characteristics")) or {}
    facts = {"date": ((meta.get("fundDates") or {}).get("dailyAdditionalCharacteristicsUpdatedDate") or "")[:10],
             "shares": common.to_number(c.get("SharesOutstandingByShareClass")), "assets": common.to_number(c.get("FundAssetsByShareClass"))}
    return days.pop(), holdings, facts


def run():
    report = {"source": URL.format("{id}"), "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(URL.format(IDS[fund]))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, holdings, facts = read((json.loads(r.text) or {}).get("meta") or {})
            as_of = common.previous_trading_day(common.parse_date(label, ["%Y-%m-%d"]))
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json", json.dumps({"label": label, "holdings": holdings, "fund": facts}, indent=1))
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)
            if facts["date"] and facts["shares"] and facts["assets"]:
                stats.append(common.stats_row(
                    fund, common.parse_date(facts["date"], ["%Y-%m-%d"]), facts["date"], shares_outstanding=facts["shares"],
                    net_assets_usd=facts["assets"], nav=round(facts["assets"] / facts["shares"], 6),
                    shares_method="reported", shares_margin="exact", source=COMPANY))
                so_note = f"shares out {facts['shares']:,.0f} as of {facts['date']}"
            else:
                so_note = "shares outstanding NOT found"
            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} (label {label}) {types}, weights {weights:.2f}%; {so_note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
