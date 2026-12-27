"""American Beacon: a dated CSV with every holding, linked from the fund page.

Page: https://americanbeaconfunds.com/products/etfs/{slug}/
  Links the newest file, /downloads/holdings/12232026_MGNR_Holdings.csv, and says "Fund
  Details as of 12/24/2026 ... Shares Outstanding 25,500,001".
File: etfg_date, as_of_date, etf_ticker, constituent_ticker (no exchange), constituent_description,
  constituent_weight (a fraction), constituent_market_value, constituent_cusip,
  constituent_isin, constituent_sedol, shares_held_of_constituent, constituent_notional_value.
  Currency balances have codes like 999NOKZ96.

DATE RULE: same day. The file dated 2026-12-23 carries Dec 23 closing prices (20 of 21
stocks that other companies' Dec 23 files hold match) and the one dated 2026-12-22 Dec 22's
(20 of 20; checked Dec 26, 2026). It is posted later than most.
"""

import csv
import html
import io
import re

from collector import common

COMPANY = "American Beacon"
SITE = "https://americanbeaconfunds.com"
PAGE = SITE + "/products/etfs/{}/"
SLUGS = {"MGNR": "american-beacon-glg-natural-resources-etf"}


def read_page(raw, fund):
    """(address of the newest file, day of the fund facts, shares outstanding)"""
    files = re.findall(r'(/downloads/holdings/(\d\d)(\d\d)(\d{4})_' + fund + r'_Holdings\.csv)', raw)
    if not files:
        raise RuntimeError("no holdings file linked on the page")
    newest = max(files, key=lambda f: (f[3], f[1], f[2]))
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    m = re.search(r"Fund Details as of (\d\d?/\d\d?/\d{4}) .{0,400}?Shares Outstanding ([\d,]+)", text)
    return SITE + newest[0], m.group(1) if m else None, common.to_number(m.group(2)) if m else None


def read_holdings(text, fund):
    rows = [r for r in csv.DictReader(io.StringIO(text.lstrip("\ufeff"))) if r.get("etf_ticker") == fund]
    days = {r["as_of_date"] for r in rows}
    if len(days) != 1:
        raise RuntimeError(f"holdings not found, or they carry several dates: {sorted(days)}")
    return days.pop(), rows


def to_row(fund, as_of, label, r):
    raw, code = r["constituent_description"].strip(), (r["constituent_cusip"] or "").strip()
    balance = re.fullmatch(r"999([A-Z]{3})Z\d\d", code)
    cash = bool(balance) or "NET OTHER ASSETS" in raw.upper()
    name = re.sub(r"\s+(COMMON STOCK|ORD(INARY)? SHARES?|ADR|REIT)\b.*$", "", raw) or raw
    ids = [r["constituent_isin"], code if re.fullmatch(r"\d.{8}|[A-HJ-Z]\d.{7}", code) else "", r["constituent_sedol"]]
    return common.holding_row(
        fund, as_of, label, name=name, ticker="" if cash else (r["constituent_ticker"] or "").strip(), ids=[] if cash else [x for x in ids if x],
        shares=None if cash else common.to_number(r["shares_held_of_constituent"]), market_value_usd=common.to_number(r["constituent_market_value"]),
        weight_pct=common.weight_to_pct(r["constituent_weight"], is_fraction=True), currency=(balance.group(1) if balance else "USD") if cash else "",
        line_type="cash" if cash else None)


def run():
    report = {"source": PAGE.format("{slug}"), "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            p = common.get(PAGE.format(SLUGS[fund]))
            if p.status_code != 200:
                raise RuntimeError(f"HTTP {p.status_code} (page)")
            address, day, shares = read_page(p.text, fund)
            r = common.get(address)
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, holdings = read_holdings(r.content.decode("utf-8-sig", "replace"), fund)
            as_of = common.parse_date(label, ["%Y-%m-%d"])
            common.save_raw(COMPANY, as_of, address.rsplit("/", 1)[-1], r.content)
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)
            if day and shares:
                stats.append(common.stats_row(
                    fund, common.parse_date(day, ["%m/%d/%Y"]), day, shares_outstanding=shares, shares_method="reported", shares_margin="exact", source=COMPANY))
                so_note = f"shares out {shares:,.0f} as of {day}"
            else:
                so_note = "shares outstanding NOT found"
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of}, weights {weights:.2f}%; {so_note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
