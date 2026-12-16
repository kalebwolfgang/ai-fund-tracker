"""Janus Henderson: a plain HTML "full holdings" table per fund.

Holdings: https://www.janushenderson.com/en-us/investor/product/{slug}/full-holdings/
  One table. Heading: "Full Portfolio Holdings (As of December 15, 2026)".
  Columns: name, Ticker ("TSM US"), Cusip, Underlying Security, Strike Price,
  Quantity, Notional Value, Market Value, Weight %, Current Market Value.
  We use Market Value (the value on the holdings date). "Current Market Value"
  is re-priced later and is not used.
  Cash shows as "US DOLLARS | USD | MD_142224".

DATE RULE: same-day labeling ("As of December 15, 2026" = Dec 15 close).

Fund page: https://www.janushenderson.com/en-us/investor/product/{slug}/
  "NAV $26.53 As of 12/15/2026", "Total Net Assets (As of 12/15/2026 ) $23.87M",
  "Shares Outstanding 0.90M" (rounded to 10,000, so not used directly).

SHARES OUTSTANDING: ESTIMATED as Total Net Assets / NAV (same date).
Total Net Assets is rounded to the nearest $10,000, so the estimate can be off
by up to $5,000 / NAV shares; that range is written to shares_margin.
"""

import html
import math
import re

from collector import common

COMPANY = "Janus Henderson"
BASE = "https://www.janushenderson.com/en-us/investor/product/{}/"
SLUGS = {
    "JHAI": "global-artificial-intelligence-etf-jhai",
    "JXX": "transformational-growth-etf-jxx",
}


def page(url):
    r = common.get(url)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code} for {url}")
    return r.text


def cell_text(c):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()


def read_table(raw):
    start = raw.find("<table")
    if start < 0:
        raise RuntimeError("holdings table not found")
    table = raw[start:raw.find("</table>", start)]
    rows = []
    for tr in re.findall(r"<tr[\s\S]*?</tr>", table):
        cells = [cell_text(c) for c in re.findall(r"<t[hd][^>]*>([\s\S]*?)</t[hd]>", tr)]
        if cells:
            rows.append(cells)
    heading = rows[0][0] if rows else ""
    m = re.search(r"As of ([A-Z][a-z]+ \d{1,2}, \d{4})", heading)
    if not m:
        raise RuntimeError(f"holdings date not found in heading {heading[:80]!r}")
    return m.group(1), [r for r in rows[1:] if len(r) >= 9 and r[0]]


def read_facts(raw):
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", raw)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    out = {}
    m = re.search(r"\bNAV \$([\d,.]+) As of (\d\d/\d\d/\d{4})", t)
    if m:
        out["nav"], out["nav_date"] = common.to_number(m.group(1)), m.group(2)
    m = re.search(r"Total Net Assets \(As of (\d\d/\d\d/\d{4}) ?\) \$([\d,.]+)\s?([KMB])", t)
    if m:
        mult = {"K": 1e3, "M": 1e6, "B": 1e9}[m.group(3)]
        out["tna"], out["tna_date"] = common.to_number(m.group(2)) * mult, m.group(1)
        # Rounded to 2 decimals of the unit shown, e.g. $23.87M = nearest $10,000.
        out["tna_step"] = mult / 100
    return out


def to_row(fund, as_of, label, c):
    name, ticker, cusip = c[0], c[1], c[2]
    currency = common.currency_from_name(name)
    line_type = "cash" if currency or (re.fullmatch(r"[A-Z]{3}", ticker) and cusip.startswith("MD_")) else None
    if line_type == "cash":
        currency = currency or ticker
        ids = []
    else:
        ids = [cusip]
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker="" if line_type == "cash" else ticker,
        ids=ids,
        shares=common.to_number(c[5]),
        market_value_usd=common.to_number(c[7]),
        weight_pct=common.weight_to_pct(c[8], is_fraction=False),
        currency=currency,
        line_type=line_type,
    )


def run():
    report = {"source": BASE.format("{slug}") + "full-holdings/", "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            slug = SLUGS[fund]
            raw = page(BASE.format(slug) + "full-holdings/")
            label, table = read_table(raw)
            as_of = common.parse_date(label, ["%B %d, %Y"])
            start = raw.find("<table")
            common.save_raw(COMPANY, as_of, f"{fund}_full_holdings.html", raw[start:raw.find("</table>", start) + 8])

            rows = [to_row(fund, as_of, label, c) for c in table]
            saved = common.save_holdings(fund, as_of, rows)

            f = read_facts(page(BASE.format(slug)))
            if f.get("nav") and f.get("tna") and f["nav_date"] == f["tna_date"]:
                est = round(f["tna"] / f["nav"])
                margin = int(math.ceil((f["tna_step"] / 2) / f["nav"] / 10.0) * 10)
                stats.append(common.stats_row(
                    fund, common.parse_date(f["nav_date"], ["%m/%d/%Y"]), f["nav_date"],
                    shares_outstanding=est,
                    net_assets_usd=f["tna"],
                    nav=f["nav"],
                    shares_method="estimated", shares_margin=f"+/- {margin} shares",
                    source=COMPANY,
                ))
                so_note = f"shares out about {est:,} (+/- {margin}) as of {f['nav_date']}"
            else:
                so_note = f"shares outstanding NOT estimated (facts found: {sorted(f)})"

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [k for k, v in report["funds"].items() if "FAILED" in v or "NOT" in v]
    if problems:
        report["problems"] = problems
    return report
