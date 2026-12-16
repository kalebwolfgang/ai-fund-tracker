"""Global X: every holding is built into each fund's web page.

Page: https://www.globalxetfs.com/funds/{ticker}/

The page is a Next.js site. Its data sits in script blocks that look like
self.__next_f.push([1,"..."]). Joined together, those blocks contain:
  - "holdings":[{...}]  with ticker, name, sedol, shares, marketValue,
    netAssets (weight, already in percent) and securityType
  - the holdings date: the last "asOfDate" before the holdings list
  - {"label":"NAV","value":"$$54.74",...,"asOfDate":"Dec 15, 2026"}
Money values start with "$$" (the site's way of writing "$").

Shares outstanding is in the page's plain text:
  "Fund Details As of Dec 15, 2026 ... Shares Outstanding 162,310,002"
It is reported exactly. The page's Net Assets figure is rounded ($8.89B),
so net assets is worked out as shares outstanding x NAV (same date).

DATE RULE: same-day labeling. The Dec 15 file shows holdings at the Dec 15 close.
"""

import json
import time
import re
import html

from collector import common

COMPANY = "Global X"
PAGE = "https://www.globalxetfs.com/funds/{}/"

TYPE_MAP = {
    "Stock - Common": "stock",
    "Stock - Foreign": "stock",
    "Stock - Preferred": "stock",
    "Total Return Swaps": "swap",
    "Treasury Bill": "bond",
    "Cash": "cash",
    "Currency": "cash",
    "Mutual Fund": "fund",
    "Right": "other",
}

PUSH = re.compile(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)')


def page_data(raw):
    """Join the page's hidden data blocks into one text."""
    return "".join(json.loads(m.group(1)) for m in PUSH.finditer(raw))


def money(text):
    return common.to_number(str(text or "").replace("$$", "$"))


def read_fund(fund):
    url = PAGE.format(fund.lower())
    r = common.get(url)
    if r.status_code != 200:
        title = re.search(r"<title>(.*?)</title>", r.text or "", re.S)
        raise RuntimeError(
            f"HTTP {r.status_code} from server '{r.headers.get('server', '?')}', "
            f"retry-after {r.headers.get('retry-after', 'none')}, "
            f"page title {title.group(1).strip()[:80] if title else 'none'!r}"
        )
    raw = r.text
    data = page_data(raw)

    start = data.find('"holdings":[')
    if start < 0:
        raise RuntimeError("holdings list not found in page")
    holdings, _ = json.JSONDecoder().raw_decode(data, start + len('"holdings":'))

    dates = [m.group(1) for m in re.finditer(r'"asOfDate":"([A-Z][a-z]{2} \d{1,2}, \d{4})"', data[:start])]
    if not dates:
        raise RuntimeError("holdings date not found")
    label = dates[-1]
    as_of = common.parse_date(label, ["%b %d, %Y"])

    nav = nav_label = None
    m = re.search(r'"label":"NAV","value":"\$*([\d.,]+)"[^}]*?"asOfDate":"([^"]+)"', data)
    if m:
        nav, nav_label = common.to_number(m.group(1)), m.group(2)

    text = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", raw)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))
    so = so_label = None
    m = re.search(r"Fund Details As of ([A-Z][a-z]{2} \d{1,2}, \d{4}).{0,400}?Shares Outstanding ([\d,]+)", text)
    if m:
        so_label, so = m.group(1), common.to_number(m.group(2))

    return url, raw, as_of, label, holdings, {"so": so, "so_label": so_label, "nav": nav, "nav_label": nav_label}


def to_row(fund, as_of, label, h):
    sec_type = h.get("securityType") or ""
    name = h.get("name") or ""
    line_type = TYPE_MAP.get(sec_type) or common.guess_line_type(name, sec_type, h.get("ticker"))
    if sec_type.startswith("Future"):
        line_type = "future"
    currency = ""
    if line_type == "cash":
        currency = common.currency_from_name(name) or "USD"
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=h.get("ticker") or "",
        ids=[h.get("sedol")],
        shares=common.to_number(h.get("shares")),
        market_value_usd=money(h.get("marketValue")),
        weight_pct=common.weight_to_pct(h.get("netAssets"), is_fraction=False),
        currency=currency,
        line_type=line_type,
    )


def run():
    report = {"source": PAGE.format("{ticker}"), "funds": {}}
    stats = []

    for i, fund in enumerate(common.funds_for(COMPANY)):
        if i:
            time.sleep(3)  # go at a gentle, visitor-like pace
        try:
            url, raw, as_of, label, holdings, facts = read_fund(fund)
            # The full page is ~400 KB, so keep just the part we read from it.
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json",
                            json.dumps({"page": url, "facts": facts, "holdings": holdings}, indent=1))
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            if facts["so"] and facts["so_label"]:
                so_date = common.parse_date(facts["so_label"], ["%b %d, %Y"])
                nav = facts["nav"] if facts["nav_label"] == facts["so_label"] else None
                stats.append(common.stats_row(
                    fund, so_date, facts["so_label"],
                    shares_outstanding=facts["so"],
                    net_assets_usd=round(facts["so"] * nav, 2) if nav else None,
                    nav=nav,
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {facts['so']:,.0f} as of {so_date}"
            else:
                so_note = "shares outstanding NOT found on page"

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


def from_inbox(fund, label, facts, holdings):
    """Data saved by the browser routine (routine/globalx.js): the page's
    holdings list plus facts (so, so_label, nav, nav_label)."""
    as_of = common.parse_date(label, ["%b %d, %Y"])
    rows = [to_row(fund, as_of, label, h) for h in holdings]
    stat, so_note = None, "shares outstanding NOT found on page"
    so = common.to_number(facts.get("so"))
    if so and facts.get("so_label"):
        d = common.parse_date(facts["so_label"], ["%b %d, %Y"])
        nav = common.to_number(facts.get("nav")) if facts.get("nav_label") == facts["so_label"] else None
        stat = common.stats_row(
            fund, d, facts["so_label"], shares_outstanding=so,
            net_assets_usd=round(so * nav, 2) if nav else None, nav=nav,
            shares_method="reported", shares_margin="exact", source=COMPANY,
        )
        so_note = f"shares out {so:,.0f} as of {d}"
    return as_of, rows, stat, so_note
