"""First Trust: two plain pages per fund.

Holdings: https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker={TICKER}
  - <table class="fundSilverGrid">: Security Name, Identifier, CUSIP,
    Classification, Shares / Quantity, Market Value, Weighting. Some funds
    (FPWR) have no Classification column, so columns are read by header name.
  - Identifier is a Bloomberg-style ticker: "AMZN", "700.HK", "QQ/.LN",
    "BEP-U.CN". The reader writes it as "700 HK" for the stock ID step.
    CUSIP is a CUSIP for US stocks and a CINS number for foreign ones.
  - Currency balances: Identifier "$USD", "$KRW", ... (no CUSIP) = cash.
  - The page says "as of 12/15/2026".

Fund data: https://www.ftportfolios.com/Retail/Etf/EtfSummary.aspx?Ticker={TICKER}
  "Current Fund Data (as of 12/15/2026)" block: Closing NAV, Total Net
  Assets, Outstanding Shares (exact).

DATE RULE: same day. Holdings "as of 12/15/2026" carry Dec 15 prices
(AMZN 250.87 matches other funds' Dec 15 files).
"""

import html as htmllib
import json
import re

from collector import common

COMPANY = "First Trust"
HOLDINGS = "https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker={}"
SUMMARY = "https://www.ftportfolios.com/Retail/Etf/EtfSummary.aspx?Ticker={}"


def _text(cell_html):
    t = re.sub(r"<[^>]+>", " ", cell_html)
    return re.sub(r"\s+", " ", htmllib.unescape(t)).strip()


def read_holdings(raw):
    m = re.search(r'<table[^>]*class="fundSilverGrid"[^>]*>(.*?)</table>', raw, re.S)
    if not m:
        raise RuntimeError("holdings table not found")
    rows = []
    header = None
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", m.group(1), re.S):
        cells = [_text(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if not cells:
            continue
        if header is None:
            header = cells
            continue
        if len(cells) == len(header):
            rows.append(dict(zip(header, cells)))
    if header is None or "Identifier" not in header or "Weighting" not in header:
        raise RuntimeError(f"unexpected columns: {header}")
    dates = re.findall(r"as of (\d{1,2}/\d{1,2}/\d{4})", raw, re.I)
    if not dates:
        raise RuntimeError("holdings date not found")
    return dates[0], rows


def read_summary(raw):
    m = re.search(r"Current Fund Data \(as of (\d{1,2}/\d{1,2}/\d{4})\)", raw)
    facts = {"date": m.group(1) if m else None}
    block = raw[m.start():m.start() + 20000] if m else raw
    for key, label in (("nav", r"Closing NAV"), ("net_assets", r"Total Net Assets"),
                       ("shares", r"Outstanding Shares")):
        m2 = re.search(label + r".*?</td>\s*<td[^>]*>\s*([^<]+?)\s*</td>", block, re.S)
        facts[key] = common.to_number(m2.group(1)) if m2 else None
    return facts


def stock_ticker(identifier):
    """'700.HK' -> '700 HK'; 'QQ/.LN' -> 'QQ/ LN'; 'AMZN' -> 'AMZN'."""
    t = identifier.strip()
    m = re.fullmatch(r"(.+)\.([A-Z]{2})", t)
    return f"{m.group(1)} {m.group(2)}" if m else t


def to_row(fund, as_of, label, h):
    name = h.get("Security Name", "").strip()
    ident = h.get("Identifier", "").strip()
    cusip = h.get("CUSIP", "").strip()
    line_type = None
    currency = ""
    ticker = stock_ticker(ident)
    ids = [cusip]
    shares = common.to_number(h.get("Shares / Quantity"))
    if ident.startswith("$"):
        line_type, currency, ticker, ids, shares = "cash", ident[1:].upper(), "", [], None
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=ids,
        shares=shares,
        market_value_usd=common.to_number(h.get("Market Value")),
        weight_pct=common.weight_to_pct(h.get("Weighting"), is_fraction=False),
        currency=currency,
        line_type=line_type,
        security_type=h.get("Classification", ""),
    )


def run():
    report = {"source": HOLDINGS.format("{TICKER}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(HOLDINGS.format(fund))
            if r.status_code != 200:
                raise RuntimeError(f"holdings page HTTP {r.status_code}")
            label, holdings = read_holdings(r.text)
            if not holdings:
                raise RuntimeError("holdings table is empty")
            as_of = common.parse_date(label, ["%m/%d/%Y"])

            facts = {}
            s = common.get(SUMMARY.format(fund))
            if s.status_code == 200:
                facts = read_summary(s.text)

            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json",
                            json.dumps({"label": label, "holdings": holdings, "fund": facts}, indent=1))
            rows = [to_row(fund, as_of, label, h) for h in holdings]
            saved = common.save_holdings(fund, as_of, rows)

            if facts.get("shares") and facts.get("date"):
                d = common.parse_date(facts["date"], ["%m/%d/%Y"])
                stats.append(common.stats_row(
                    fund, d, facts["date"], shares_outstanding=facts["shares"],
                    net_assets_usd=facts.get("net_assets"), nav=facts.get("nav"),
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {facts['shares']:,.0f} as of {d}"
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
