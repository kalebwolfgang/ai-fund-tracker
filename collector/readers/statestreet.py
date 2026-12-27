"""State Street / SPDR: two Excel files per fund.

Holdings: https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/holdings-daily-us-en-{ticker}.xlsx
  Top rows: "Fund Name:", "Ticker Symbol:", "Holdings:" "As of 15-Dec-2026".
  Then a header row starting with "Name": Name, Ticker, Identifier (CUSIP,
  or a CINS number for foreign stocks), SEDOL, Weight (percent), Sector,
  Shares Held, Local Currency. TEKX also has Market Value, Notional Value
  and Number of Contracts, so columns are read by header name.
  Disclaimer rows at the bottom have no weight and are skipped.
NAV history: .../navhist-us-en-{ticker}.xlsx
  Date, NAV, Shares Outstanding (exact), Total Net Assets; newest first,
  one row per day since the fund started.

DATE RULE: same day. The file gives no market values, but prices worked out
from the weights (weight x total net assets / shares) match other funds'
Dec 15 closing prices, all about 0.18% high (not Dec 14's).

MARKET VALUE: not published (except TEKX). It is left blank rather than
estimated from the weights, since that estimate runs a little high; weights
and shares are exact.

Line types: Identifier "999USDZ92", "999EURZ94" = currency balance (cash);
a ticker like "IXTH7" with a name ending in a month and year ("XAK
TECHNOLOGY MAR27") = future; names with SPDR / ETF, or starting "STATE STREET" other than State Street
Corp itself (STT), since names are cut at 30 characters = fund
(XLSR holds sector SPDRs); EARNOUT / CVR lines = other.
"""

import io
import re

from collector import common

COMPANY = "State Street"
BASE = "https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/"
HOLDINGS = BASE + "holdings-daily-us-en-{}.xlsx"
NAVHIST = BASE + "navhist-us-en-{}.xlsx"
PDHIST = BASE + "pdhist-us-en-{}.xlsx"     # premium/discount history (SEC Rule 6c-11)
MONTHS = r"(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\d{2}"


def sheet_rows(content):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    rows = [[("" if v is None else str(v).strip()) for v in row] for row in ws.iter_rows(values_only=True)]
    wb.close()
    return rows


def read_holdings(content):
    rows = sheet_rows(content)
    label = None
    header_i = None
    for i, r in enumerate(rows):
        if r and r[0] == "Holdings:" and len(r) > 1:
            label = r[1].replace("As of", "").strip()
        if r and r[0] == "Name":
            header_i = i
            break
    if header_i is None or not label:
        raise RuntimeError("holdings header or date not found")
    header = rows[header_i]
    out = []
    for r in rows[header_i + 1:]:
        d = dict(zip(header, r))
        if d.get("Name") and d.get("Weight") not in (None, "", "-"):
            out.append(d)
    return label, out


def read_navhist(content):
    """Latest row and a dict of all rows by date: {date: (nav, shares, net_assets)}."""
    rows = sheet_rows(content)
    by_date = {}
    started = False
    for r in rows:
        if r and r[0] == "Date":
            started = True
            continue
        if started and r and r[0]:
            try:
                d = common.parse_date(r[0], ["%d-%b-%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"])
            except ValueError:
                continue
            by_date[d] = tuple(common.to_number(x) for x in r[1:4])
    return by_date


def read_pdhist(fund, t):
    """Premium/discount history: closing market price and premium or discount
    to NAV by day. Columns are found by their header words."""
    try:
        r = common.get(PDHIST.format(t))
        if r.status_code != 200 or not r.content.startswith(b"PK"):
            return f"not returned (HTTP {r.status_code})"
        rows = sheet_rows(r.content)
        hi = next((i for i, x in enumerate(rows) if x and x[0].strip().lower() == "date"), None)
        if hi is None:
            return "header not found; first rows " + str(rows[:4])[:200]
        head = [h.lower() for h in rows[hi]]

        def col(*words):
            return next((i for i, h in enumerate(head) if all(w in h for w in words)), None)
        c_nav, c_mkt = col("nav"), col("market") if col("market") is not None else col("closing")
        c_pd = col("premium") if col("premium") is not None else col("discount")
        out = []
        for x in rows[hi + 1:]:
            if not x or not x[0]:
                continue
            try:
                d = common.parse_date(x[0], ["%d-%b-%Y", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%m/%d/%Y"])
            except ValueError:
                continue
            g = lambda c: common.to_number(x[c]) if c is not None and c < len(x) else None
            out.append({"fund": fund, "as_of": d.isoformat(), "collected_at": common.COLLECTED_AT, "nav": g(c_nav),
                        "market_price": g(c_mkt), "premium_discount_pct": g(c_pd), "source": f"{COMPANY} premium/discount file"})
        added = common.save_trading(out)
        return f"{len(out)} days, {added} new (columns: {rows[hi]})"
    except Exception as e:
        return f"FAILED: {type(e).__name__}: {e}"


def is_currency(ident):
    return bool(re.fullmatch(r"999[A-Z]{3}Z\d\d", ident or ""))


def to_row(fund, as_of, label, h):
    name = (h.get("Name") or "").strip()
    ticker = (h.get("Ticker") or "").strip()
    ident = (h.get("Identifier") or "").strip()
    sedol = (h.get("SEDOL") or "").strip()
    local = (h.get("Local Currency") or "").strip()
    ticker = "" if ticker == "-" else ticker
    line_type = None
    currency = local if local != "-" else ""
    ids = [ident, sedol]
    shares = common.to_number(h.get("Shares Held"))
    if is_currency(ident):
        line_type, ticker, ids, shares = "cash", "", [], None
        currency = ident[3:6]
    elif re.search(MONTHS + r"$", name.upper().replace(" ", "")) and re.fullmatch(r"[A-Z0-9]{1,4}[FGHJKMNQUVXZ]\d", ticker):
        line_type, ids = "future", []
        contracts = common.to_number(h.get("Number of Contracts"))
        shares = contracts if contracts else shares
    elif re.search(r"\bSPDR\b|\bETF\b", name.upper()) or (name.upper().startswith("STATE STREET ") and ticker != "STT"):
        line_type = "fund"        # other ETFs held inside the fund (XLSR holds sector SPDRs)
    elif re.search(r"^CONTRA |EARNOUT|\bCVR\b(?! ENERGY| PARTNERS)|CONTINGENT", name.upper()):
        line_type = "other"       # contingent rights, e.g. "OMNIAB INC 12.5 EARNOUT"
    mv = common.to_number(h.get("Market Value"))   # TEKX only
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=[x for x in ids if x and x != "-"],
        shares=shares,
        market_value_usd=mv,
        weight_pct=common.weight_to_pct(h.get("Weight"), is_fraction=False),
        currency=currency,
        line_type=line_type,
    )


def run():
    report = {"source": HOLDINGS.format("{ticker}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            t = fund.lower()
            r = common.get(HOLDINGS.format(t))
            if r.status_code != 200 or not r.content.startswith(b"PK"):
                raise RuntimeError(f"holdings file not returned (HTTP {r.status_code})")
            label, holdings = read_holdings(r.content)
            as_of = common.parse_date(label, ["%d-%b-%Y"])
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.xlsx", r.content)
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            n = common.get(NAVHIST.format(t))
            history = read_navhist(n.content) if n.status_code == 200 and n.content.startswith(b"PK") else {}
            # Every day in the NAV history file, back to the fund's start (once; then only restatements).
            hist_added, restated = common.save_stats_history(fund, history, f"{COMPANY} NAV history file")
            trading = read_pdhist(fund, t)
            if as_of in history and history[as_of][1]:
                nav, so, tna = history[as_of]
                stats.append(common.stats_row(
                    fund, as_of, as_of.strftime("%d-%b-%Y"), shares_outstanding=so,
                    net_assets_usd=tna, nav=nav,
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = (f"shares out {so:,.0f}; NAV history has {len(history):,} days, {hist_added} added, "
                           f"{restated} restated; premium/discount: {trading}")
            else:
                so_note = "shares outstanding NOT found for the holdings date"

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

    # SPY is a State Street fund: its NAV history is the website's S&P 500 comparison line.
    try:
        n = common.get(NAVHIST.format("spy"))
        history = read_navhist(n.content) if n.status_code == 200 and n.content.startswith(b"PK") else {}
        recent = {d: v[0] for d, v in history.items() if d.isoformat() >= "2023-01-01"}
        added = common.save_benchmark("SPY", recent)
        report["benchmark SPY"] = f"{len(recent)} days of NAV since 2023, {added} new"
    except Exception as e:
        report["benchmark SPY"] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
