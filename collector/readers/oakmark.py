"""Oakmark (Harris Associates): a small CSV with every holding, and the fund page for price and size.

Holdings: https://oakmark.com/wp-content/uploads/etf_data/{ticker}_holdings.csv
  etf_fund, as_of_date ("12/24/26"), ticker, cusip, sedol, isin, issue_name, weight
  (percent), shares_held, base_market_value. "NET OTHER ASSETS" is the cash line.
Page: https://oakmark.com/etfs/{ticker}
  "Daily Nav $30.47 (12/24/2026) ... Fund Assets $1,210,388,271.83 (12/24/2026)".

DATE RULE: the file is what the fund holds at the START of its date, at the last closing
prices. The file dated 12/24/26 carries Dec 23 closing prices (all 35 stocks that other
companies' Dec 23 files hold match, none match Dec 24; checked Dec 26, 2026). So as_of =
the trading day before.

SHARES OUTSTANDING: not published. Estimate = Fund Assets / NAV of the same day. The NAV
is rounded to 1 cent.
"""

import csv
import html
import io
import math
import re

from collector import common

COMPANY = "Oakmark"
FILE = "https://oakmark.com/wp-content/uploads/etf_data/{}_holdings.csv"
PAGE = "https://oakmark.com/etfs/{}"
COLUMNS = {"etf_fund", "as_of_date", "ticker", "cusip", "sedol", "isin", "issue_name", "weight", "shares_held", "base_market_value"}


def read_holdings(text):
    rows = list(csv.DictReader(io.StringIO(text.lstrip("\ufeff"))))
    if not rows or not COLUMNS <= set(rows[0]):
        raise RuntimeError(f"the columns changed: {list(rows[0]) if rows else 'empty file'}")
    days = {r["as_of_date"].strip() for r in rows}
    if len(days) != 1:
        raise RuntimeError(f"the file carries several dates: {sorted(days)}")
    return days.pop(), rows


def read_page(raw):
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    nav = re.search(r"Daily Nav \$([\d.,]+) \((\d\d?/\d\d?/\d{4})\)", t)
    size = re.search(r"Fund Assets \$([\d.,]+) \((\d\d?/\d\d?/\d{4})\)", t)
    if not (nav and size) or nav.group(2) != size.group(2):
        return None
    return {"date": nav.group(2), "nav": common.to_number(nav.group(1)), "assets": common.to_number(size.group(1))}


def to_row(fund, as_of, label, r):
    raw = (r["issue_name"] or "").strip()
    cash = not (r["ticker"] or "").strip() and "NET OTHER ASSETS" in raw.upper()
    # "ACCENTURE PLC CL A COMMON STOCK USD.0000225": the words after the company's name are left out.
    name = re.sub(r"\s+(COMMON STOCK|ORD(INARY)? SHARES?|ADR)\b.*$", "", raw) or raw
    return common.holding_row(
        fund, as_of, label, name=name, ticker=(r["ticker"] or "").strip(), ids=[x for x in (r["isin"], r["cusip"], r["sedol"]) if x],
        shares=None if cash else common.to_number(r["shares_held"]), market_value_usd=common.to_number(r["base_market_value"]),
        weight_pct=common.weight_to_pct(r["weight"], is_fraction=False), currency="USD" if cash else "",
        line_type="cash" if cash else "stock" if (r["ticker"] or "").strip() else None)


def run():
    report = {"source": FILE.format("{ticker}"), "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(FILE.format(fund.lower()))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, holdings = read_holdings(r.content.decode("utf-8", "replace"))
            as_of = common.previous_trading_day(common.parse_date(label, ["%m/%d/%y"]))
            common.save_raw(COMPANY, as_of, f"{fund.lower()}_holdings.csv", r.content)
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)
            p = common.get(PAGE.format(fund.lower()))
            facts = read_page(p.text) if p.status_code == 200 else None
            if facts:
                shares = facts["assets"] / facts["nav"]
                margin = int(math.ceil(shares * 0.005 / facts["nav"] / 100) * 100)
                stats.append(common.stats_row(
                    fund, common.parse_date(facts["date"], ["%m/%d/%Y"]), facts["date"], shares_outstanding=round(shares),
                    net_assets_usd=facts["assets"], nav=facts["nav"], shares_method="estimated", shares_margin=f"+/- {margin:,} shares",
                    source=f"{COMPANY} (fund assets / NAV)"))
                so_note = f"estimated shares out {shares:,.0f} +/- {margin:,} as of {facts['date']}"
            else:
                so_note = "shares outstanding NOT found"
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} (label {label}), weights {weights:.2f}%; {so_note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
