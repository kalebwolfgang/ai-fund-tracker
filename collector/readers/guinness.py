"""Guinness Atkinson (the SmartETFs funds): one page per fund with every holding for the last two days.

Page: https://www.gafunds.com/{ticker}/
  Two tables, newest first, each captioned "DIVS holdings as of 12/24/2026": Net Assets %,
  Ticker (no exchange, or Bloomberg style, "SU.FP"), Name, Description ("COMMON STOCK",
  "CASH"), Market Price ($), Shares Held, Market Value ($), CUSIP (a CINS number for
  foreign stocks). "NAV ( 12/24/2026 ) $33.20" is on the same page.

DATE RULE: same day. The table "as of 12/24/2026" carries Dec 24 closing prices (21 of 22
stocks that other companies' Dec 24 files hold match) and the one "as of 12/23/2026" Dec 23's
(21 of 24; checked Dec 26, 2026). A foreign stock's bare ticker can be another company's in
the US ("ROP" is Roche here, "BN" is Danone), so each gets its home exchange, told by the first
letter of its CINS number.

SHARES OUTSTANDING: not published. Estimate = net assets / NAV of the same day. The lines can
add up to more than the fund (104.12% on Dec 24, 2026: money it owes isn't listed), so net
assets = the lines' total / the lines' percents. The NAV is rounded to 1 cent, the percents to 0.01.
"""

import html
import json
import math
import re

from collector import common

COMPANY = "Guinness Atkinson"
PAGE = "https://www.gafunds.com/{}/"
COLUMNS = ["Net Assets %", "Ticker", "Name", "Description", "Market Price ($)", "Shares Held", "Market Value ($)", "CUSIP"]


# First letter of a CINS number -> the home exchange (Bloomberg's code). G is Britain, Ireland and the
# islands: London, unless the ticker is a number (Hong Kong) or the company moved to New York.
HOME = {"H": "SW", "F": "FP", "D": "GR", "W": "SS", "N": "NA", "G": "LN", "T": "IM", "E": "SM", "B": "BB", "K": "DC", "R": "NO", "J": "JP", "Q": "AU"}
RENAMED = {"BKT": "RKT"}     # Reckitt trades as RKT in London
NEW_YORK = {"ACN", "AON", "ETN", "JCI", "LIN", "MDT", "STE", "TT", "WTW"}


def full_ticker(ticker, code):
    """("NESN", "H57312649") -> "NESN SW", ("SU.FP", ...) -> "SU FP", ("AVGO", "11135F101") -> "AVGO"."""
    named = re.fullmatch(r"(.+)\.([A-Z]{2})", ticker)
    if named:
        return f"{named.group(1)} {named.group(2)}"
    if not re.match(r"[A-Z]", code) or ticker in NEW_YORK:
        return ticker
    if ticker.isdigit():
        return f"{ticker} HK" if len(ticker) <= 4 else ""
    home = HOME.get(code[0])
    return f"{RENAMED.get(ticker, ticker)} {home}" if home else ""


def _cells(line):
    return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in re.findall(r"<t[dh][ >].*?</t[dh]>", line, re.S)]


def read_page(raw):
    """({label: [[8 cells]]}, (NAV day, NAV) or None)"""
    tables = {}
    for t in re.findall(r"<table.*?</table>", raw, re.S):
        day = re.search(r"holdings as of (\d\d?/\d\d?/\d{4})", t)
        if not day:
            continue
        lines = [_cells(x) for x in re.findall(r"<tr[ >].*?</tr>", t, re.S)]
        if lines[0] != COLUMNS:
            raise RuntimeError(f"the columns changed: {lines[0]}")
        tables[day.group(1)] = [x for x in lines[1:] if len(x) == 8]
    if not tables:
        raise RuntimeError("holdings tables not found")
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    nav = re.search(r"NAV ?\( ?(\d\d?/\d\d?/\d{4}) ?\) ?\$([\d.,]+)", text)
    return tables, (nav.group(1), common.to_number(nav.group(2))) if nav else None


def to_row(fund, as_of, label, r):
    weight, ticker, name, kind, _, shares, value, code = r
    cash = kind.upper() == "CASH"
    return common.holding_row(
        fund, as_of, label, name=name, ticker="" if cash else full_ticker(ticker, code),
        ids=[] if cash else [code], shares=None if cash else common.to_number(shares), market_value_usd=common.to_number(value),
        weight_pct=common.weight_to_pct(weight, is_fraction=False), currency="USD" if cash else "",
        line_type="cash" if cash else "stock" if "STOCK" in kind.upper() or "ADR" in kind.upper() else None, security_type=kind)


def run():
    report = {"source": PAGE.format("{ticker}"), "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(PAGE.format(fund.lower()))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            tables, nav = read_page(r.text)
            days = sorted((common.parse_date(label, ["%m/%d/%Y"]), label) for label in tables)
            common.save_raw(COMPANY, days[-1][0], f"{fund}_holdings.json", json.dumps({"nav": nav, "tables": tables}, indent=1, ensure_ascii=False))
            notes = []
            for as_of, label in days:
                rows = [to_row(fund, as_of, label, x) for x in tables[label]]
                saved = common.save_holdings(fund, as_of, rows)
                weights = sum(x["weight_pct"] or 0 for x in rows)
                notes.append(f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of}, weights {weights:.2f}%")
                if nav and nav[0] == label and 90 < weights < 115:
                    total = sum(x["market_value_usd"] or 0 for x in rows) / weights * 100
                    shares = total / nav[1]
                    margin = int(math.ceil(shares * (0.005 / nav[1] + 0.005 * math.sqrt(len(rows)) / weights) / 100) * 100)
                    stats.append(common.stats_row(
                        fund, as_of, label, shares_outstanding=round(shares), net_assets_usd=round(total, 2), nav=nav[1],
                        shares_method="estimated", shares_margin=f"+/- {margin:,} shares", source=f"{COMPANY} (value / percent / NAV)"))
                    notes.append(f"estimated shares out {shares:,.0f} +/- {margin:,}")
            if not nav:
                notes.append("shares outstanding NOT found")
            report["funds"][fund] = "; ".join(notes)
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
