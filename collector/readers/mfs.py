"""MFS: a web page with every holding, and the fund page for price.

Holdings: https://www.mfs.com/en-us/individual-investor/product-strategies/exchange-traded-funds/daily-holdings/{page}.html
  A table: CUSIP/SEDOL, Ticker ("AMZN US"), Securities "(on 12-24-26)", Shares or Par
  Amount, Value, Percent of Net Assets, GICS Sectors, Country.
  Cash is listed twice: "CASH" is the total of "SWEEP" and "CASHUSD" (with it, the weights
  add up to 100.8%), so the total is skipped when its parts are there.
Fund page: the same address without "daily-holdings/". A data block names the NAV, its day
  and the change: "dailyNav":{"value":"29.09","changeValue":"0.24","asOfDate":[2026,12,24]}.

DATE RULE: same day. The page "on 12-24-26" carries Dec 24 closing prices (58 of 59 stocks
that other companies' Dec 24 files hold match; checked Dec 26, 2026).

SHARES OUTSTANDING: not published (Net Assets is rounded to $1M). Estimate = the lines'
total / NAV of the same day. The NAV is rounded to 1 cent.
"""

import csv
import html
import json
import math
import os
import re

from collector import common

COMPANY = "MFS"
SITE = "https://www.mfs.com/en-us/individual-investor/product-strategies/exchange-traded-funds/"
PAGES = {"MFSV": "MFSV-active-value-etf", "MMID": "MMID-active-mid-cap-etf"}
COLUMNS = ["CUSIP/SEDOL", "Ticker", "Securities", "Shares or Par Amount", "Value", "Percent of Net Assets"]


def read_holdings(raw):
    """(label, [[id, ticker, name, shares, value, weight, sector, country]])"""
    day = re.search(r"\(on (\d\d?-\d\d?-\d\d)\)", raw)
    lines = [[re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in re.findall(r"<t[dh].*?</t[dh]>", x, re.S)]
             for x in re.findall(r"<tr.*?</tr>", raw, re.S)]
    lines = [x for x in lines if len(x) == 8]
    if not day or not lines:
        raise RuntimeError("holdings table not found")
    if any(not have.startswith(want) for have, want in zip(lines[0], COLUMNS)):
        raise RuntimeError(f"the columns changed: {[c[:30] for c in lines[0]]}")
    rows = lines[1:]
    if any(r[0] in ("SWEEP", "CASHUSD") for r in rows):
        rows = [r for r in rows if r[0] != "CASH"]
    return day.group(1), rows


def read_page(raw):
    """(day of the NAV, NAV, change from the trading day before) from the fund page."""
    t = html.unescape(raw)
    m = re.search(r'"dailyNav":\{"value":"([\d.,]+)","changeValue":"(-?[\d.,]+)","asOfDate":\[(\d{4}),(\d\d?),(\d\d?)\],"isShowUpArrow":(true|false)', t)
    if not m:
        return None
    move = abs(common.to_number(m.group(2))) * (1 if m.group(6) == "true" else -1)
    return common.parse_date(f"{m.group(3)}-{m.group(4)}-{m.group(5)}", ["%Y-%m-%d"]), common.to_number(m.group(1)), move


def official_names():
    """CUSIP -> the stock's official name, from data/securities.csv. MFS runs words together
    ("COCA COLAEUROPACIFIC PARTNE", "MICROSOFTCORP"), so the official name is used once it is known."""
    path = os.path.join(common.DATA, "securities.csv")
    if not os.path.exists(path):
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        return {r["lookup"].split(":")[1]: r["name"] for r in csv.DictReader(f) if r["lookup"].startswith(("ID_CUSIP:", "ID_CINS:")) and r["name"]}


def to_row(fund, as_of, label, r, names=None):
    code, ticker, name, shares, value, weight = r[:6]
    name = (names or {}).get(code) or name
    cash = ticker == "CASH"
    return common.holding_row(
        fund, as_of, label, name=name, ticker="" if cash else re.sub(r" US$", "", ticker), ids=[] if cash else [code],
        shares=None if cash else common.to_number(shares), market_value_usd=common.to_number(value),
        weight_pct=common.weight_to_pct(weight, is_fraction=False), currency="USD" if cash else "",
        line_type="cash" if cash else "stock" if ticker not in ("", "-") else None)


def run():
    from collector.readers.capitalgroup import nav_on
    report = {"source": SITE + "daily-holdings/{page}.html", "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(f"{SITE}daily-holdings/{PAGES[fund]}.html")
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            label, holdings = read_holdings(r.text)
            as_of = common.parse_date(label, ["%m-%d-%y"])
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json", json.dumps({"on": label, "holdings": holdings}, indent=1, ensure_ascii=False))
            rows = [to_row(fund, as_of, label, h, official_names()) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)
            p = common.get(f"{SITE}{PAGES[fund]}.html")
            page = read_page(p.text) if p.status_code == 200 else None
            nav = nav_on(as_of, page)
            total = sum(x["market_value_usd"] or 0 for x in rows)
            weights = sum(x["weight_pct"] or 0 for x in rows)
            if nav and abs(weights - 100) < 0.6:
                shares = total / nav
                margin = int(math.ceil(shares * 0.005 / nav / 100) * 100)
                stats.append(common.stats_row(
                    fund, as_of, label, shares_outstanding=round(shares), net_assets_usd=round(total, 2), nav=nav,
                    shares_method="estimated", shares_margin=f"+/- {margin:,} shares", source=f"{COMPANY} (holdings total / NAV)"))
                so_note = f"estimated shares out {shares:,.0f} +/- {margin:,}"
            elif common.stats_current(fund, as_of):
                so_note = "shares outstanding already saved for this day"
            elif page and page[0] < as_of:
                so_note = "shares outstanding waiting for the page's price to catch up"
            else:
                so_note = f"shares outstanding NOT estimated (page says {page}, weights {weights:.1f}%)"
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of}, weights {weights:.2f}%; {so_note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT estimated" in v]
    if problems:
        report["problems"] = problems
    return report
