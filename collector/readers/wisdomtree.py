"""WisdomTree: one holdings feed per fund, plus the fund page for shares outstanding.

Holdings:  https://www.wisdomtree.com/api/fund-holdings/{FUND_ID}
  JSON list. `dt` is the market close the holdings reflect (same-day labeling,
  so as_of = dt). `wgt` is a fraction (0.0175 = 1.75%). `figi` is a real FIGI
  for stocks. Lines with assetGroup "CA" are cash: currency balances, plus the
  Dreyfus Treasury cash management fund (a money market fund).

Fund page: https://www.wisdomtree.com/us/products/megatrends/{ticker}
  Plain HTML with "Product Overview As of MM/DD/YYYY ... Total Assets (000)
  $X Shares Outstanding N" and "As of MM/DD/YYYY NAV $X".
  Shares outstanding is reported exactly.
"""

import datetime as dt
import html
import json
import re

from collector import common

COMPANY = "WisdomTree"
FEED = "https://www.wisdomtree.com/api/fund-holdings/{}"
PAGE = "https://www.wisdomtree.com/us/products/megatrends/{}"

FUND_IDS = {
    "WTAI": 30084865,
    "WCBR": 21564243,
    "WCLD": 3813179,
    "WQTM": 58730141,
    "WDRN": 58730420,
    "WSPC": 58730496,
    "WDNA": 24891703,
}


def fetch(url, referer=None, accept_json=False):
    """Download with normal browser-style headers; on failure, explain who refused."""
    headers = dict(common.HEADERS)
    headers["Accept-Language"] = "en-US,en;q=0.9"
    if accept_json:
        headers["Accept"] = "application/json, text/plain, */*"
    else:
        headers["Accept"] = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    if referer:
        headers["Referer"] = referer
    r = common.requests.get(url, headers=headers, timeout=60)
    common.note_response(url, r)
    if not accept_json:                 # the holdings answer is already saved whole in data/raw
        common.keep_page(url, r)
    if r.status_code != 200:
        who = r.headers.get("server", "?")
        hints = [h for h in ("cf-ray", "x-akamai-transformed", "x-iinfo", "x-cdn") if h in r.headers]
        raise RuntimeError(f"HTTP {r.status_code} from server '{who}' {hints} body starts: {r.text[:120]!r}")
    return r


def page_text(ticker):
    r = fetch(PAGE.format(ticker.lower()))
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", r.text)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)


def read_page(ticker):
    """Shares outstanding, total assets and NAV from the fund page."""
    t = page_text(ticker)
    out = {}
    m = re.search(r"Product Overview As of (\d\d/\d\d/\d{4}).{0,300}?Total Assets \(000\) \$([\d,.]+) "
                  r"Shares Outstanding ([\d,]+)", t)
    if m:
        out["label"] = m.group(1)
        out["as_of"] = common.parse_date(m.group(1), ["%m/%d/%Y"])
        out["net_assets_usd"] = round(common.to_number(m.group(2)) * 1000, 2)
        out["shares_outstanding"] = common.to_number(m.group(3))
    m = re.search(r"As of (\d\d/\d\d/\d{4}) NAV \$([\d,.]+)", t)
    if m:
        out["nav_label"] = m.group(1)
        out["nav"] = common.to_number(m.group(2))
    return out


def to_row(fund, as_of, label, h):
    name = h.get("securityName") or ""
    figi = h.get("figi") or ""
    is_cash_group = (h.get("assetGroup") or "").upper() == "CA"
    line_type = None
    currency = ""
    if is_cash_group:
        currency = common.currency_from_name(name)
        line_type = "cash" if currency else "money_market"
    ids = [figi] if figi.startswith("BBG") else []
    other = [] if ids or not figi else [figi]
    row = common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=h.get("securityTicker") or "",
        ids=ids + other,
        shares=common.to_number(h.get("shares")),
        market_value_usd=common.to_number(h.get("marketValueBase")),
        weight_pct=common.weight_to_pct(h.get("wgt"), is_fraction=True),
        currency=currency,
        line_type=line_type,
    )
    return row


def fix_cash_weights(rows):
    """Some WisdomTree feeds (seen in WSPC) give cash lines a weight that is
    their share of the cash total, not of the fund. If the cash and money
    market lines' weights together are more than 0.5 points off their market
    value share of the fund, recompute all of them from market value."""
    total = sum(r["market_value_usd"] or 0 for r in rows)
    cash = [r for r in rows if r["line_type"] in ("cash", "money_market")
            and r["market_value_usd"] is not None]
    if total <= 0 or not cash:
        return 0
    reported = sum(r["weight_pct"] or 0 for r in cash)
    share = sum(r["market_value_usd"] for r in cash) / total * 100
    if abs(reported - share) <= 0.5:
        return 0
    for r in cash:
        r["weight_pct"] = round(r["market_value_usd"] / total * 100, 6)
    return len(cash)


def run():
    report = {"source": FEED.format("{id}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        fid = FUND_IDS.get(fund)
        if not fid:
            report["funds"][fund] = "no fund ID known"
            continue
        try:
            facts = read_page(fund)   # fund page first, like a visitor would
            r = fetch(FEED.format(fid), referer=PAGE.format(fund.lower()), accept_json=True)
            data = r.json()
            if not data:
                report["funds"][fund] = "feed was empty"
                continue
            dates = sorted({d["dt"][:10] for d in data if d.get("dt")})
            label = dates[-1]
            as_of = dt.date.fromisoformat(label)
            data = [d for d in data if (d.get("dt") or "")[:10] == label]

            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json", json.dumps(data, indent=1))
            rows = [to_row(fund, as_of, label, h) for h in data]
            saved = common.save_holdings(fund, as_of, rows)

            if facts.get("as_of") and facts.get("shares_outstanding"):
                nav = facts.get("nav") if facts.get("nav_label") == facts["label"] else None
                stats.append(common.stats_row(
                    fund, facts["as_of"], facts["label"],
                    shares_outstanding=facts["shares_outstanding"],
                    net_assets_usd=facts.get("net_assets_usd"),
                    nav=nav,
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {facts['shares_outstanding']:,.0f} as of {facts['as_of']}"
            else:
                so_note = "shares outstanding NOT found on fund page"

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    failed = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if failed:
        report["problems"] = failed
    return report


def from_inbox(fund, label, facts, holdings):
    """Data saved by the browser routine (routine/wisdomtree.js): the feed's
    lines plus the fund page's facts (facts_label, assets000, so, nav_label, nav)."""
    as_of = dt.date.fromisoformat(label[:10])
    rows = [to_row(fund, as_of, label, h) for h in holdings]
    fixed = fix_cash_weights(rows)
    stat, so_note = None, "shares outstanding NOT found on fund page"
    so = common.to_number(facts.get("so"))
    if so and facts.get("facts_label"):
        d = common.parse_date(facts["facts_label"], ["%m/%d/%Y"])
        assets = common.to_number(facts.get("assets000"))
        nav = common.to_number(facts.get("nav")) if facts.get("nav_label") == facts["facts_label"] else None
        stat = common.stats_row(
            fund, d, facts["facts_label"], shares_outstanding=so,
            net_assets_usd=round(assets * 1000, 2) if assets else None, nav=nav,
            shares_method="reported", shares_margin="exact", source=COMPANY,
        )
        so_note = f"shares out {so:,.0f} as of {d}"
    if fixed:
        so_note += f"; {fixed} cash weights recomputed from market value"
    return as_of, rows, stat, so_note
