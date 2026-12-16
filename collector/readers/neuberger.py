"""Neuberger Berman: one detailed holdings Excel file per fund.

File: https://www.nb.com/api/marketing/downloadetfdetailedholdingsxls?compositecode={code}
  (NBDS = 3632, NBET = 3634). Top rows: fund name, "As of" 12/15/2026,
  "Total Net Assets" ($154.58 million, rounded), "NET ASSET VALUE" $35.10,
  "Shares Outstanding" 4,404,000 (exact). Then: Ticker, ISIN, Security
  description, Industry(Sector), Market Value, Weight (percent), Number of
  Shares, Price, Location, Currency. Cash lines: "SSC GOVERNMENT MM GVMXX"
  (money market, "CASH EQUIVALENT") and "NET OTHER ASSETS".

The site turns away scripts (Vercel bot check), so the file is read inside
the page in a real browser by the browser routine (routine/neuberger.js) and
reaches this reader through the inbox (collector/readers/inbox.py).

DATE RULE: same day. "As of 12/15/2026" carries Dec 15 prices (NVDA 119.22,
AMZN 250.87 match other funds' Dec 15 files, checked Dec 16, 2026).
"""

import re
from collector import common

COMPANY = "Neuberger Berman"
CODES = {"NBDS": "3632", "NBET": "3634"}


def to_row(fund, as_of, label, h):
    name = (h.get("Security description") or "").strip()
    sector = (h.get("Industry(Sector)") or "").strip().upper()
    ticker = (h.get("Ticker") or "").strip()
    line_type = None
    currency = (h.get("Currency") or "").strip()
    shares = common.to_number(h.get("Number of Shares"))
    cash_code = common.currency_from_name(re.sub(r"\s+CURRENCY$", "", name.upper()))
    if name.upper().startswith("NET OTHER ASSETS"):
        line_type, shares = "cash", None
    elif cash_code:
        # e.g. "EURO CURRENCY": a foreign cash balance, not a money market fund
        line_type, currency = "cash", cash_code
    elif sector == "CASH EQUIVALENT" or " MM " in f" {name.upper()} ":
        line_type = "money_market"
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=[h.get("ISIN")],
        shares=shares,
        market_value_usd=common.to_number(h.get("Market Value")),
        weight_pct=common.weight_to_pct(h.get("Weight"), is_fraction=False),
        currency=currency,
        line_type=line_type,
    )


def from_inbox(fund, label, facts, holdings):
    """facts: so (exact), nav, tna_text ("$154.58 million")."""
    as_of = common.parse_date(label, ["%m/%d/%Y"])
    rows = [to_row(fund, as_of, label, h) for h in holdings]
    stat, so_note = None, "shares outstanding NOT found"
    so = common.to_number(facts.get("so"))
    if so:
        nav = common.to_number(facts.get("nav"))
        stat = common.stats_row(
            fund, as_of, label, shares_outstanding=so,
            net_assets_usd=round(so * nav, 2) if nav else None, nav=nav,
            shares_method="reported", shares_margin="exact", source=COMPANY,
        )
        so_note = f"shares out {so:,.0f}"
    return as_of, rows, stat, so_note


def run():
    raise RuntimeError("Neuberger Berman is collected by the browser routine (see BROWSER_ROUTINE.md)")
