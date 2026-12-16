"""Fidelity: a daily holdings PDF per fund, from Fidelity's document library.

Three steps per fund (plain page downloads):
  1. https://fundresearch.fidelity.com/prospectus/eproredirect?clientId=Fidelity&applicationId=ETF&securityIdType=CUSIP&critical=N&securityId={CUSIP}
     forwards to the document page (ComplianceEnvelope.htm) with a small
     script (window.location.href = '...'), which the reader follows.
  2. That page lists each document with getDocumentMenu('Fidelity','ETF',
     'DALY','application/pdf','{CUSIP}','CUSIP','{collection id}',...,
     'December 16, 2026',...). DALY is the Daily Holdings Report. The
     collection id changes every day, so it is read fresh each run.
  3. https://www.actionsxchangerepository.fidelity.com/ShowDocument/documentPDF.htm?...&collectionId={id}
     returns the PDF.

The PDF starts with "Holding as of: 15-DEC-26" and "Current Shares
Outstanding: 4,905,492" (exact), then a table: Ticker, Live Cusip, ISIN,
SEDOL, Security Name, Security Type, Currency, Coupon, Effective Date,
Maturity, # Contracts, Par Value, Quantity Held, Notional Value, Market Value,
% of Net Assets, and a "Total: $ ..." line (net assets). The table has no
lines, so each word is placed in its column by its position under the
header (the header repeats on each page; column positions differ by file).

DATE RULE: same day. "Holding as of: 15-DEC-26" carries Dec 15 prices
(NVDA 119.22 and AMZN 250.87 match other funds' Dec 15 files). The
document's posting date ("December 16, 2026") is the day after.

NAV saved = Total / shares outstanding (derived from exact numbers).

The raw PDF is always kept in data/raw/Fidelity/ (under the posting date if
it could not be read), so it can be re-read if the layout changes.
"""

import datetime as dt
import io
import os
import re

from collector import common

COMPANY = "Fidelity"
STEP1 = ("https://fundresearch.fidelity.com/prospectus/eproredirect?clientId=Fidelity"
         "&applicationId=ETF&securityIdType=CUSIP&critical=N&securityId={}")
STEP3 = ("https://www.actionsxchangerepository.fidelity.com/ShowDocument/documentPDF.htm"
         "?clientId=Fidelity&applicationId=ETF&securityId={}&docType=DALY&docFormat=pdf"
         "&securityIdType=CUSIP&collectionId={}&criticalIndicator=Y&pdfReaderStatus=Y")
CUSIPS = {
    "FBOT": "316092170",
    "FDTX": "316092139",
    "FDCF": "316092162",
    "FCLD": "316092246",
    "FDRV": "316092220",
    "FTEC": "316092808",
    "FRNW": "316092253",
}


def find_daily(page_html, cusip):
    """Collection id and posting date of the Daily Holdings Report."""
    for args in re.findall(r"getDocumentMenu\(([^)]*)\)", page_html):
        parts = re.findall(r"'([^']*)'", args)
        if len(parts) >= 12 and parts[2] == "DALY" and parts[4] == cusip:
            return parts[6], parts[11]
    raise RuntimeError("Daily Holdings Report not listed on the document page")


def fetch_pdf(cusip):
    import requests
    s = requests.Session()
    s.headers.update(common.HEADERS)
    r = s.get(STEP1.format(cusip), timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"redirect page HTTP {r.status_code}")
    # The first page forwards with a script: window.location.href = '...'
    m = re.search(r"window\.location\.href\s*=\s*'([^']+)'", r.text)
    if m:
        r = s.get(m.group(1), timeout=60)
        if r.status_code != 200:
            raise RuntimeError(f"document page HTTP {r.status_code}")
    try:
        collection, posted = find_daily(r.text, cusip)
    except RuntimeError:
        common.save_raw(COMPANY, common.today_eastern(), f"debug_step1_{cusip}.html",
                        f"<!-- final url: {r.url} | history: {[h.status_code for h in r.history]} -->\n" + r.text)
        raise
    r = s.get(STEP3.format(cusip, collection), timeout=60)
    if r.status_code != 200 or not r.content.startswith(b"%PDF"):
        raise RuntimeError(f"PDF not returned (HTTP {r.status_code}, starts {r.content[:20]!r})")
    return r.content, collection, posted


HEADER = [["Ticker"], ["Live", "Cusip"], ["ISIN"], ["SEDOL"], ["Security", "Name"],
          ["Security", "Type"], ["Currency"], ["Coupon"], ["Effective", "Date"], ["Maturity"],
          ["#", "Contracts"], ["Par", "Value"], ["Quantity", "Held"], ["Notional", "Value"],
          ["Market", "Value"], ["%", "of", "Net", "Assets"]]
COLS = ["ticker", "cusip", "isin", "sedol", "name", "type", "currency", "coupon", "effective",
        "maturity", "contracts", "par", "quantity", "notional", "market_value", "weight"]
TEXT_COLS = 7   # the first 7 columns are text, left-aligned; the rest are right-aligned numbers

# Fidelity's currency names -> codes (anything else falls back to common.currency_from_name).
CURRENCIES = {
    "US DOLLAR": "USD", "EUROPEAN MONETARY UNIT (EURO)": "EUR", "UK POUND": "GBP",
    "NEW TAIWAN DOLLAR": "TWD", "JAPANESE YEN": "JPY", "ISRAEL SHEKEL": "ILS", "ISRAEL SHECKEL": "ILS",
    "HONG KONG DOLLAR": "HKD", "AUSTRALIAN DOLLAR": "AUD", "CANADIAN DOLLAR": "CAD",
    "KOREAN CURRENCY": "KRW", "SWISS FRANC": "CHF", "NEW ZEALAND DOLLAR": "NZD",
    "NORWEGIAN KRONE": "NOK", "NORWEGIAN KRONA": "NOK", "SWEDISH KRONA": "SEK", "DANISH KRONE": "DKK",
    "SINGAPORE DOLLAR": "SGD", "CHINESE YUAN RENMINBI": "CNY", "INDIAN RUPEE": "INR",
}


def header_columns(words):
    """Find the header line on a page; returns [(x0, x1)] per column, or None."""
    for i, w in enumerate(words):
        if w["text"] != "Ticker" or i + 1 >= len(words) or words[i + 1]["text"] != "Live":
            continue
        line = [x for x in words if abs(x["top"] - w["top"]) < 3]
        line.sort(key=lambda x: x["x0"])
        k = line.index(w)
        spans = []
        for group in HEADER:
            part = line[k:k + len(group)]
            if [x["text"] for x in part] != group:
                return None
            spans.append((part[0]["x0"], part[-1]["x1"]))
            k += len(group)
        return spans, w["top"]
    return None


def split_line(line, spans):
    """Put each word of one table line into its column."""
    cells = {c: [] for c in COLS}
    num_start = spans[TEXT_COLS][0] - 2
    for w in sorted(line, key=lambda x: x["x0"]):
        if w["text"] == "$":
            continue
        if w["x0"] < num_start:
            col = 0
            for i in range(TEXT_COLS):
                if w["x0"] >= spans[i][0] - 2:
                    col = i
        else:
            # right-aligned: nearest column by right edge
            col = min(range(TEXT_COLS, len(COLS)), key=lambda i: abs(spans[i][1] - w["x1"]))
        cells[COLS[col]].append(w["text"])
    return {c: " ".join(v) for c, v in cells.items()}


def read_pdf(content):
    """Returns (label, shares_outstanding, total_net_assets, list of line dicts)."""
    import pdfplumber
    lines_out = []
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        text = "\n".join((p.extract_text() or "") for p in pdf.pages)
        for page in pdf.pages:
            words = page.extract_words()
            found = header_columns(words)
            if not found:
                continue
            spans, header_top = found
            rows = {}
            for w in words:
                if w["top"] > header_top + 3:
                    rows.setdefault(round(w["top"]), []).append(w)
            for top in sorted(rows):
                if any(w["text"] == "Total:" for w in rows[top]):
                    continue
                cells = split_line(rows[top], spans)
                if not cells["weight"].endswith("%"):
                    continue   # not a holdings line (footnotes, page number)
                if not (cells["ticker"] or cells["name"] or cells["type"]):
                    continue   # the "Total:" amounts (printed a little off the "Total:" word's line)
                lines_out.append(cells)
    m = re.search(r"Holding as of:\s*(\d{1,2}-[A-Z]{3}-\d{2})", text)
    if not m:
        raise RuntimeError("holdings date not found in PDF")
    label = m.group(1)
    m = re.search(r"Current Shares Outstanding:\s*([\d,]+)", text)
    so = common.to_number(m.group(1)) if m else None
    m = re.search(r"Total:\s*\$?\s*(-?[\d,]+\.\d+)", text)
    total = common.to_number(m.group(1)) if m else None
    if not lines_out:
        raise RuntimeError("no holdings lines read from PDF")
    return label, so, total, lines_out


def to_row(fund, as_of, label, c):
    name = c["name"] or c["ticker"]
    sec_type = c["type"].upper()
    ticker = c["ticker"]
    currency = ""
    ids = [c["isin"], c["cusip"], c["sedol"]]
    shares = common.to_number(c["quantity"])
    if not sec_type and name.upper().startswith("NET OTHER ASSETS"):
        line_type = "cash"
    elif sec_type == "CURRENCY":
        line_type = "cash"
    elif sec_type in ("COMMON STOCK", "AMERICAN DEPOSIT RECEIPT", "GLOBAL DEPOSIT RECEIPT", "PREFERRED STOCK"):
        line_type = "stock"
    elif sec_type == "CENTRAL FUND" or "MONEY MARK" in name.upper():
        line_type = "money_market"
    elif "FUTURE" in sec_type:
        line_type = "future"
        shares = common.to_number(c["contracts"]) or shares
    elif "OPTION" in sec_type:
        line_type = "option"
    elif "FUND" in sec_type:
        line_type = "fund"
    elif sec_type == "RIGHT":
        line_type = "other"
    else:
        line_type = common.guess_line_type(name, sec_type, ticker)
    if line_type == "cash":
        ids, ticker, shares = [], "", None
        cur_name = (c["currency"] or name).upper()
        currency = CURRENCIES.get(cur_name) or common.currency_from_name(cur_name) or "USD"
    if ticker.startswith("."):
        ticker = ""   # Fidelity's internal fund codes like ".CFTAX"
    if line_type in ("future", "option"):
        ids = []
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=ids,
        shares=shares,
        market_value_usd=common.to_number(c["market_value"]),
        weight_pct=common.weight_to_pct(c["weight"], is_fraction=False),
        currency=currency,
        line_type=line_type,
    )


def run():
    report = {"source": STEP1.format("{cusip}"), "funds": {}}
    stats = []
    today = common.today_eastern()

    for fund in common.funds_for(COMPANY):
        try:
            cusip = CUSIPS[fund]
            content, collection, posted = fetch_pdf(cusip)
            raw_name = f"{fund}_daily_holdings_{collection}.pdf"
            try:
                label, so, total, lines = read_pdf(content)
                as_of = common.parse_date(label.title(), ["%d-%b-%y"])
            except Exception:
                # Keep the PDF (under the day it was posted) so the layout can be checked.
                posted_day = common.parse_date(posted, ["%B %d, %Y"]) if posted else today
                common.save_raw(COMPANY, posted_day, raw_name, content)
                raise
            common.save_raw(COMPANY, as_of, raw_name, content)
            rows = [to_row(fund, as_of, label, c) for c in lines]
            saved = common.save_holdings(fund, as_of, rows)
            if so:
                stats.append(common.stats_row(
                    fund, as_of, label, shares_outstanding=so, net_assets_usd=total,
                    nav=round(total / so, 4) if total else None,
                    shares_method="reported", shares_margin="exact", source=COMPANY))
                so_note = f"shares out {so:,.0f}"
            else:
                so_note = "shares outstanding NOT found"
            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            weights = sum(x["weight_pct"] or 0 for x in rows)
            value = sum(x["market_value_usd"] or 0 for x in rows)
            check = f", lines add to ${value:,.0f} vs total ${total:,.0f}" if total else ""
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}, "
                f"weights {weights:.2f}%{check}; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
