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
Outstanding: 4,905,492" (exact), then a table of holdings with CUSIP, ISIN
and SEDOL. Its layout is read in read_pdf() below.

The raw PDF is always saved first (data/raw/Fidelity/), so it can be
re-read if the layout changes.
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


def pdf_text(content):
    import pdfplumber
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        return "\n".join((p.extract_text() or "") for p in pdf.pages)


def read_pdf(content):
    """Returns (label, shares_outstanding, rows). Raises if the layout is not understood."""
    text = pdf_text(content)
    m = re.search(r"Holding as of:\s*(\d{1,2}-[A-Z]{3}-\d{2})", text)
    if not m:
        raise RuntimeError("holdings date not found in PDF")
    label = m.group(1)
    m = re.search(r"Current Shares Outstanding:\s*([\d,]+)", text)
    so = common.to_number(m.group(1)) if m else None
    raise RuntimeError("table layout not read yet (raw PDF saved)")


def run():
    report = {"source": STEP1.format("{cusip}"), "funds": {}}
    stats = []
    today = common.today_eastern()

    for fund in common.funds_for(COMPANY):
        try:
            cusip = CUSIPS[fund]
            content, collection, posted = fetch_pdf(cusip)
            # Save the PDF before reading it, under the day it was posted.
            posted_day = common.parse_date(posted, ["%B %d, %Y"]) if posted else today
            common.save_raw(COMPANY, posted_day, f"{fund}_daily_holdings_{collection}.pdf", content)

            label, so, rows_in = read_pdf(content)
            as_of = common.parse_date(label, ["%d-%b-%y"])
            rows = [common.holding_row(fund, as_of, label, **r) for r in rows_in]
            saved = common.save_holdings(fund, as_of, rows)
            if so:
                stats.append(common.stats_row(fund, as_of, label, shares_outstanding=so,
                                              shares_method="reported", shares_margin="exact",
                                              source=COMPANY))
            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}, "
                f"weights {weights:.2f}%; shares out {so:,.0f}" if so else "shares outstanding NOT found"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
