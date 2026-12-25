"""Matthews: the full holdings list is a plain HTML table on each fund page.

Page: https://www.matthewsasia.com/funds/etfs/{slug}/
  - Holdings: <table id="tblDailyTopHoldings"> (its heading says "Top 10
    Holdings" but it lists every holding). Columns: Ticker, Name, SEDOL,
    Market Value, Shares, % Net Assets (one decimal). Cash is a "CASH / CASH
    AND OTHERS" line; currency balances are "CURR" lines named by their code
    ("CNY"). The last line is a "TOTAL" row (top 10 only) and is skipped.
    The date is in the heading just before the table: "(as of 12/16/2026)".
  - Fund data: "Fund Assets" "$144.30 million (12/15/2026)" and the NAV
    block "$40.65" ... "NAV" ... "(as of 12/15/2026)".

DATE RULE: next day. The holdings labeled 12/16/2026 carry Dec 15 closing
prices (TSMC, SK hynix, Samsung, MediaTek match Roundhill's and Amplify's
Dec 15 files to the cent). So as_of = the trading day before the label.

SHARES OUTSTANDING: not published. Estimate = Fund Assets / NAV, only when
both carry the same date. Fund assets are rounded to $10,000 and the NAV to
1 cent; the margin is worked out from that.

Watch: on Dec 16, 2026 the holdings for MINV and MKOR added up to about 20%
less than Fund Assets, while the weights still added to 100%. Most likely
shares were redeemed on Dec 15 and the next-day basket already shows it,
while Dec 15 Fund Assets does not. Compare with the next days' data.
"""

import html as htmllib
import json
import math
import re

from collector import common

COMPANY = "Matthews"
PAGE = "https://www.matthewsasia.com/funds/etfs/{}/"
SLUGS = {
    "MINV": "asia-innovators-active-etf",
    "MCHS": "china-innovators-active-etf",
    "MKOR": "korea-active-etf",
    "MEMS": "emerging-markets-discovery-active-etf",
}


def _text(cell_html):
    t = re.sub(r"<[^>]+>", " ", cell_html)
    return re.sub(r"\s+", " ", htmllib.unescape(t)).strip()


def read_page(raw):
    start = raw.find('id="tblDailyTopHoldings"')
    if start < 0:
        raise RuntimeError("holdings table not found")
    table_start = raw.rfind("<table", 0, start)
    table_end = raw.find("</table>", start)
    table = raw[table_start:table_end]

    # Holdings date: the last "(as of MM/DD/YYYY)" in the Holdings section
    # before the table.
    section = raw.rfind("Holdings", 0, table_start)
    dates = re.findall(r"\(as of (\d\d/\d\d/\d{4})\)", raw[max(section - 3000, 0):table_start])
    if not dates:
        raise RuntimeError("holdings date not found")
    label = dates[-1]

    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.S):
        cells = [_text(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if len(cells) < 6 or cells[0].upper() in ("TICKER", "TOTAL"):
            continue
        rows.append(dict(zip(["ticker", "name", "sedol", "market_value", "shares", "weight"], cells[:6])))

    facts = {}
    m = re.search(r"Fund Assets</td>\s*<td[^>]*>\s*\$?([\d.,]+)\s*(million|billion)?\s*\((\d\d/\d\d/\d{4})\)", raw)
    if m:
        mult = {"million": 1e6, "billion": 1e9}.get((m.group(2) or "").lower(), 1)
        facts["fund_assets"] = round(common.to_number(m.group(1)) * mult, 2)
        facts["fund_assets_date"] = m.group(3)
    m = re.search(r'<p class="value">\s*\$?([\d.,]+)\s*</p>\s*<p class="label">\s*NAV\s*</p>\s*'
                  r'<p class="label">\s*\(as of (\d\d/\d\d/\d{4})\)', raw)
    if m:
        facts["nav"] = common.to_number(m.group(1))
        facts["nav_date"] = m.group(2)
    return label, rows, facts


def to_row(fund, as_of, label, h):
    ticker = h["ticker"].strip()
    name = h["name"].strip()
    line_type = None
    currency = ""
    ids = [h.get("sedol")]
    if ticker.upper() == "CASH":
        line_type, currency, ids = "cash", "USD", []
    elif ticker.upper() == "CURR":
        line_type, currency, ids = "cash", name.upper(), []
    if line_type == "cash":
        ticker = ""
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=ids,
        shares=None if line_type == "cash" else common.to_number(h["shares"]),
        market_value_usd=common.to_number(h["market_value"]),
        weight_pct=common.weight_to_pct(h["weight"], is_fraction=False),
        currency=currency,
        line_type=line_type,
    )


def estimate_stats(fund, facts):
    nav, assets = facts.get("nav"), facts.get("fund_assets")
    nav_date, assets_date = facts.get("nav_date"), facts.get("fund_assets_date")
    if not (nav and assets and nav_date and nav_date == assets_date):
        return None, f"NAV ({nav_date}) and fund assets ({assets_date}) missing or not the same date"
    shares = assets / nav
    margin = 5000 / nav + shares * 0.005 / nav
    margin = int(math.ceil(margin / 100.0) * 100)
    d = common.parse_date(nav_date, ["%m/%d/%Y"])
    stat = common.stats_row(
        fund, d, nav_date,
        shares_outstanding=round(shares), net_assets_usd=assets, nav=nav,
        shares_method="estimated", shares_margin=f"+/- {margin:,} shares",
        source=f"{COMPANY} (fund assets / NAV)",
    )
    return stat, f"estimated shares out {round(shares):,} +/- {margin:,} as of {d}"


def run():
    report = {"source": PAGE.format("{slug}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(PAGE.format(SLUGS[fund]))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, holdings, facts = read_page(r.text)
            if not holdings:
                raise RuntimeError("holdings table is empty")
            as_of = common.previous_trading_day(common.parse_date(label, ["%m/%d/%Y"]))
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json",
                            json.dumps({"label": label, "holdings": holdings, "fund": facts}, indent=1))

            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            stat, so_note = estimate_stats(fund, facts)
            if stat:
                stats.append(stat)
            else:
                waiting = common.stats_current(fund, common.previous_trading_day(as_of))
                so_note = ("shares outstanding waiting for the page to finish updating: " if waiting else
                           "shares outstanding NOT estimated: ") + so_note

            total = sum(x["market_value_usd"] or 0 for x in rows)
            if stat and abs(total / stat["net_assets_usd"] - 1) > 0.05:
                so_note += f"; note: holdings add to ${total:,.0f}, {total / stat['net_assets_usd'] - 1:+.0%} vs fund assets"

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} (label {label}) {types}, "
                f"weights {weights:.1f}%; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT estimated" in v]
    if problems:
        report["problems"] = problems
    return report
