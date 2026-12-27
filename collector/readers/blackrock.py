"""BlackRock / iShares: one "latest holdings" CSV per fund.

File: https://www.ishares.com/us/products/{product id}/{slug}/latest-holdings.csv
  Top lines: fund name, Fund Holdings as of,"Dec 15, 2026",
  Shares Outstanding,"318,840,000.00" (exact, same date as the holdings).
  Then the table: Ticker, Name, Sector, Asset Class, Market Value,
  Weight (%), Notional Value, Quantity, Price, Location, Exchange, Currency,
  FX Rate, Market Currency, Accrual Date. Then a long disclaimer.

DATE RULE: same day. "Dec 15, 2026" carries Dec 15 closing prices (ANT
129.22 and AVGO 349.95 match Baron's and Goldman's Dec 15 files). Each file
updates on its own during the day, so the date is read from each file.

STOCK IDS: the file has no CUSIP, ISIN or SEDOL, only ticker and exchange.
So the reader turns the exchange into its Bloomberg exchange code and writes
the ticker in that form ("6857 JP", "RR/ LN", "BRK/B US"), which the stock
ID step looks up. US stocks keep a plain ticker ("AVGO"). Lines "NO MARKET (E.G. UNLISTED)" are private or locked-up
lots ("ANTHROPIC LKUP 5 Prvt", "OPENAI SERIES C PREF EQ Prvt"): no ticker
lookup, marked restricted; company_links.csv links the Anthropic ones.

Line types: Equity = stock; Money Market = money_market; Cash and "Cash
Collateral and Margins" = cash; Futures = future (market value 0, as
given); FX and Forwards (currency forwards) = other.
"""

import csv
import io
import re

from collector import common

COMPANY = "BlackRock"
URL = "https://www.ishares.com/us/products/{}/latest-holdings.csv"
PATHS = {
    "BAI": "339081/ishares-a-i-innovation-and-tech-active-etf",
    "TEK": "339083/ishares-technology-opportunities-active-etf",
    "RBTX": "354128/ishares-future-robotics-and-related-technologies-active-etf",
    "BILT": "345073/ishares-infrastructure-active-etf",
    "IDEF": "343529/ishares-defense-industrials-and-tech-active-etf",
    "THRO": "325384/ishares-u-s-thematic-rotation-active-etf",
    "SOXX": "239705/ishares-semiconductor-etf",
    "IGV": "239771/ishares-expanded-tech-software-sector-etf",
    "IHAK": "307352/ishares-cybersecurity-and-tech-etf",
    "ARTY": "297905/ishares-future-ai-tech-etf",
    "AIBF": "353593/ishares-future-ai-beneficiaries-etf",
    "IDGT": "239770/ishares-u-s-digital-infrastructure-and-real-estate-etf",
    "POWR": "239653/ishares-u-s-power-infrastructure-etf",
    "IDRV": "307332/ishares-self-driving-ev-and-tech-etf",
}

# iShares exchange name -> Bloomberg exchange code used by OpenFIGI.
EXCHANGES = {
    "NASDAQ": "US", "NYSE": "US", "CBOE BZX": "US", "NYSE MKT LLC": "US", "NYSE ARCA": "US",
    "TOKYO STOCK EXCHANGE": "JP",
    "TAIWAN STOCK EXCHANGE": "TT", "GRETAI SECURITIES MARKET": "TT",
    "KOREA EXCHANGE (STOCK MARKET)": "KS", "KOREA EXCHANGE (KOSDAQ)": "KQ",
    "HONG KONG EXCHANGES AND CLEARING LTD": "HK",
    "SHANGHAI STOCK EXCHANGE": "CH", "SHENZHEN STOCK EXCHANGE": "CH",
    "LONDON STOCK EXCHANGE": "LN",
    "XETRA": "GR",
    "NYSE EURONEXT - EURONEXT PARIS": "FP",
    "EURONEXT AMSTERDAM": "NA",
    "BORSA ITALIANA": "IM",
    "SIX SWISS EXCHANGE": "SW",
    "OSLO BORS ASA": "NO",
    "OMX NORDIC EXCHANGE COPENHAGEN A/S": "DC",
    "NASDAQ OMX NORDIC": "SS",
    "NASDAQ OMX HELSINKI LTD.": "FH",
    "TORONTO STOCK EXCHANGE": "CN", "TSX VENTURE EXCHANGE": "CN",
    "ASX - ALL MARKETS": "AU",
    "SINGAPORE EXCHANGE": "SP",
    "TEL AVIV STOCK EXCHANGE": "IT",
    "BURSA MALAYSIA": "MK",
    "INDONESIA STOCK EXCHANGE": "IJ",
    "ABU DHABI SECURITIES EXCHANGE": "UH",
    "STANDARD-CLASSICA-FORTS": "RM",
    "BOLSA DE MADRID": "SM",
    "NYSE EURONEXT - EURONEXT BRUSSELS": "BB", "NYSE EURONEXT - EURONEXT LISBON": "PL",
    "NEW ZEALAND EXCHANGE LTD": "NZ",
}
NORDIC = {"SS", "DC", "FH", "NO"}


def bloomberg_ticker(ticker, exchange):
    """'RR.' on London -> 'RR/ LN'; 'BRK B' on NYSE -> 'BRK/B US';
    'SAAB B' in Stockholm -> 'SAABB SS'. Returns '' if the exchange is unknown."""
    code = EXCHANGES.get((exchange or "").strip().upper())
    t = (ticker or "").strip().upper()
    if not code or not t or t == "-":
        return ""
    if code in NORDIC:
        t = t.replace(" ", "")
    else:
        t = re.sub(r"[ .]", "/", t)
    return t if code == "US" else f"{t} {code}"


def parse(text):
    """Returns (label, shares_outstanding_text, list of row dicts)."""
    lines = text.lstrip("﻿").splitlines()
    label = so = None
    start = None
    for i, line in enumerate(lines):
        if line.startswith("Fund Holdings as of"):
            label = next(csv.reader([line]))[1]
        elif line.startswith("Shares Outstanding"):
            so = next(csv.reader([line]))[1]
        elif line.startswith("Ticker,Name,"):
            start = i
            break
    if start is None or not label:
        raise RuntimeError("holdings table or date not found")
    end = start + 1
    while end < len(lines) and lines[end].strip():
        end += 1
    rows = list(csv.DictReader(io.StringIO("\n".join(lines[start:end]))))
    return label, so, rows


def to_row(fund, as_of, label, h):
    name = (h.get("Name") or "").strip()
    asset = (h.get("Asset Class") or "").strip().upper()
    exchange = (h.get("Exchange") or "").strip()
    ticker = (h.get("Ticker") or "").strip()
    currency = (h.get("Market Currency") or "").strip()
    shares = common.to_number(h.get("Quantity"))
    restricted = False
    line_type = {
        "EQUITY": "stock", "MONEY MARKET": "money_market", "CASH": "cash",
        "CASH COLLATERAL AND MARGINS": "cash", "FUTURES": "future", "FX": "other", "FORWARDS": "other",
    }.get(asset)
    if line_type is None:
        line_type = common.guess_line_type(name, asset, ticker)

    if line_type == "stock":
        if "NO MARKET" in exchange.upper():
            # Private or locked-up lot: never look it up by ticker.
            restricted = True
            ticker = ""
            if "DUMMY" in name.upper():
                line_type = "other"   # placeholder line (e.g. "ACCTON ... DUMMY")
        else:
            ticker = bloomberg_ticker(ticker, exchange)
    else:
        ticker = "" if line_type in ("cash", "other") else ticker
    if line_type == "cash" or asset in ("FX", "FORWARDS"):
        shares = None
        if not currency or currency == "-":
            currency = "USD"
    row = common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        shares=shares,
        market_value_usd=common.to_number(h.get("Market Value")),
        weight_pct=common.weight_to_pct(h.get("Weight (%)"), is_fraction=False),
        currency=currency if currency != "-" else "",
        line_type=line_type,
    )
    if restricted:
        row["restricted"] = "yes"
    return row


def run():
    report = {"source": URL.format("{id}/{slug}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(URL.format(PATHS[fund]))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            text = r.content.decode("utf-8-sig", errors="replace")
            if "Ticker,Name," not in text:
                raise RuntimeError(f"not a holdings file: {text[:120]!r}")
            label, so_text, holdings = parse(text)
            as_of = common.parse_date(label, ["%b %d, %Y"])
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.csv", text)

            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            so = common.to_number(so_text)
            if so:
                stats.append(common.stats_row(
                    fund, as_of, label, shares_outstanding=so,
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {so:,.0f}"
            else:
                so_note = "shares outstanding NOT found"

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
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
