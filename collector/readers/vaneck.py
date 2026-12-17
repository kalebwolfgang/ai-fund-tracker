"""VanEck: two Excel files per fund, found by the fund's page name (slug).

Holdings: https://www.vaneck.com/us/en/investments/{slug}/downloads/holdings/
  First row "Daily Holdings (%)  12/15/2026". Header row starting "Number":
  Number, Ticker, Holding Name, Identifier (FIGI), Shares, Asset Class
  (Stock, Cash Bal, Cash), Market Value (US$), Notional Value, % of Net
  Assets. Holding lines have a number in the first column; a disclaimer
  follows. Cash lines: "-USD CASH-" (Cash Bal, one per currency) and
  "Other/Cash" (Cash).
NAV history: https://www.vaneck.com/us/en/investments/{slug}/downloads/fundhistoprices/
  Date, NAV (4 decimals), Change, % Change, Last Trade, Volume,
  Premium/Discount, % Premium/Discount, AUM (to the cent), Index Level.
  Newest first; weekends repeat the Friday values.

DATE RULE: same day. "12/15/2026" carries Dec 15 prices (NVDA 119.22
matches other funds' Dec 15 files).

SHARES OUTSTANDING: AUM / NAV for the holdings date ("derived"). The NAV has
4 decimals, so the margin is a few shares to a few dozen.

The xlsx files use an "x:" prefix on their internal tags; openpyxl reads them.
"""

import io
import math
import re

from collector import common

COMPANY = "VanEck"
BASE = "https://www.vaneck.com/us/en/investments/{}/downloads/"
SLUGS = {
    "SMH": "semiconductor-etf-smh",
    "SMHX": "fabless-semiconductor-etf-smhx",
    "SMHC": "china-semiconductor-etf-smhc",
    "RACK": "data-center-supply-chain-etf-rack",
    "IBOT": "robotics-etf-ibot",
    "WARP": "space-etf-warp",
    "NLR": "uranium-nuclear-energy-etf-nlr",
    "MOO": "agribusiness-etf-moo",
    "CNXT": "chinext-innovators-etf-cnxt",
}


def sheet_rows(content):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    rows = [[("" if v is None else str(v).strip()) for v in row] for row in ws.iter_rows(values_only=True)]
    wb.close()
    return rows


def clean(v):
    v = (v or "").strip()
    return "" if v in ("--", "-") else v


def read_holdings(content):
    rows = sheet_rows(content)
    m = re.search(r"(\d{1,2}/\d{1,2}/\d{4})", rows[0][0] if rows and rows[0] else "")
    if not m:
        raise RuntimeError("holdings date not found in first row")
    header = next((r for r in rows if r and r[0] == "Number"), None)
    if not header:
        raise RuntimeError("holdings header not found")
    out = []
    for r in rows[rows.index(header) + 1:]:
        if r and re.fullmatch(r"\d+(\.0)?", r[0]):
            out.append(dict(zip(header, r)))
    return m.group(1), out


def read_navhist(content):
    """{date: (nav, aum)} from the NAV history file."""
    out = {}
    for r in sheet_rows(content):
        if not r or not re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", r[0]):
            continue
        d = common.parse_date(r[0], ["%m/%d/%Y"])
        if d not in out:
            out[d] = (common.to_number(r[1]), common.to_number(r[8]) if len(r) > 8 else None)
    return out


def to_row(fund, as_of, label, h):
    ticker = clean(h.get("Ticker"))
    name = clean(h.get("Holding Name"))
    figi = clean(h.get("Identifier (FIGI)"))
    asset = clean(h.get("Asset Class")).upper()
    line_type = None
    currency = ""
    shares = common.to_number(clean(h.get("Shares")))
    m = re.fullmatch(r"-([A-Z]{3}) CASH-", ticker)
    if asset in ("CASH BAL", "CASH") or m:
        line_type = "cash"
        currency = m.group(1) if m else "USD"
        name = name or ticker.strip("-").strip() or "Other/Cash"
        ticker, figi, shares = "", "", None
    elif asset == "STOCK":
        line_type = "stock"
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=[figi] if figi else [],
        shares=shares,
        market_value_usd=common.to_number(clean(h.get("Market Value (US$)"))),
        weight_pct=common.weight_to_pct(clean(h.get("% of Net Assets")), is_fraction=False),
        currency=currency,
        line_type=line_type,
        security_type=asset,
    )


def run():
    report = {"source": BASE.format("{slug}") + "holdings/", "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            base = BASE.format(SLUGS[fund])
            r = common.get(base + "holdings/")
            if r.status_code != 200 or not r.content.startswith(b"PK"):
                raise RuntimeError(f"holdings file not returned (HTTP {r.status_code})")
            label, holdings = read_holdings(r.content)
            as_of = common.parse_date(label, ["%m/%d/%Y"])
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.xlsx", r.content)
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            n = common.get(base + "fundhistoprices/")
            history = read_navhist(n.content) if n.status_code == 200 and n.content.startswith(b"PK") else {}
            # Every day in the NAV history file (shares worked out as assets / NAV, as below).
            full = {d: (n_, round(a_ / n_) if n_ and a_ else None, a_) for d, (n_, a_) in history.items()}
            hist_added, restated = common.save_stats_history(fund, full, f"{COMPANY} NAV history file (AUM / NAV)",
                                                             method="derived", margin="about 0.005%")
            nav, aum = history.get(as_of, (None, None))
            if nav and aum:
                shares = aum / nav
                margin = max(1, int(math.ceil(shares * 0.00005 / nav)))
                stats.append(common.stats_row(
                    fund, as_of, label, shares_outstanding=round(shares), net_assets_usd=aum, nav=nav,
                    shares_method="derived", shares_margin=f"+/- {margin:,} shares",
                    source=f"{COMPANY} (AUM / NAV)",
                ))
                so_note = (f"shares out {round(shares):,} +/- {margin}; NAV history has {len(history):,} days, "
                           f"{hist_added} added, {restated} restated")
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

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
