"""U.S. Global Investors: the holdings table and fund numbers are on the fund page.

Page: https://usglobaletfs.com/fund/{ticker, lower case}/
  - "Holdings" section: "Data as of MM/DD/YYYY", then a table with % Net Assets, Name,
    CUSIP (a SEDOL for foreign stocks), Country, Ticker, Shares Held, Market ($).
  - "Fund Details" section: its own "Data as of", net assets and shares outstanding (exact).
  - "Prices" section: its own "Data as of", and NAV.

DATE RULE: same day. The table dated 12/17/2026 has Micron at 859.81 and the one dated
12/18/2026 at 806.37: the closes of those same days in other funds' files (checked Dec 21, 2026).
"""
import html
import json
import re

from collector import common

COMPANY = "U.S. Global"
PAGE = "https://usglobaletfs.com/fund/{}/"
COLUMNS = ["% net assets", "name", "cusip", "country", "ticker", "shares held", "market ($)"]


def _cells(row):
    cells = re.findall(r"(?is)<t[dh]\b[^>]*>(.*?)</t[dh]>", row)
    return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip() for c in cells]


def read_table(raw_html):
    """The holdings table's rows as dicts (the page repeats the column name inside each cell on phones)."""
    for table in re.findall(r"(?is)<table\b.*?</table>", raw_html):
        rows = [_cells(r) for r in re.findall(r"(?is)<tr\b.*?</tr>", table)]
        rows = [r for r in rows if r]
        if not rows or [c.lower() for c in rows[0]] != COLUMNS:
            continue
        out = []
        for r in rows[1:]:
            if len(r) != len(COLUMNS):
                raise RuntimeError(f"a holdings row has {len(r)} columns, not {len(COLUMNS)}: {r}")
            out.append({k: re.sub(r"(?i)^" + re.escape(k) + r"\s*", "", v) for k, v in zip(COLUMNS, r)})
        return out
    raise RuntimeError("holdings table not found")


def dated(text, section):
    """(date, the text after it) for a section that starts with its name and 'Data as of'."""
    m = re.search(section + r"\s+Data as of\s+(\d\d?/\d\d?/\d{4})", text, re.I)
    if not m:
        return None, ""
    return common.parse_date(m.group(1), ["%m/%d/%Y"]), text[m.end():m.end() + 1500]


def number(text, label):
    m = re.search(r"\b" + label + r"\s+\$?([\d,]+(?:\.\d+)?)", text, re.I)
    return common.to_number(m.group(1)) if m else None


def run():
    report = {"source": PAGE, "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(PAGE.format(fund.lower()))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            text = common.page_text(r.text)
            as_of, _ = dated(text, "Holdings")
            if not as_of:
                raise RuntimeError("holdings date not found")
            label = as_of.strftime("%m/%d/%Y")
            table = read_table(r.text)
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.json", json.dumps({"as_of": label, "holdings": table}, indent=1))
            rows = [common.holding_row(
                fund, as_of, label, name=h["name"], ticker="" if h["cusip"].upper().startswith("CASH") else h["ticker"],
                ids=[] if h["cusip"].upper().startswith("CASH") else [h["cusip"]],
                shares=common.to_number(h["shares held"]), market_value_usd=common.to_number(h["market ($)"]),
                weight_pct=common.weight_to_pct(h["% net assets"], is_fraction=False),
                line_type="cash" if h["cusip"].upper().startswith("CASH") else None) for h in table]
            saved = common.save_holdings(fund, as_of, rows)

            day, details = dated(text, "Fund Details")
            assets, out = number(details, "Net Assets"), number(details, "Shares Outstanding")
            nav_day, prices = dated(text, "Prices")
            nav = number(prices, "NAV") if nav_day == day else None
            if not nav and assets and out:
                nav = round(assets / out, 4)
            note = "shares outstanding NOT found"
            if day and out:
                stats.append(common.stats_row(fund, day, day.strftime("%m/%d/%Y"), shares_outstanding=out, net_assets_usd=assets,
                                              nav=nav, shares_method="reported", shares_margin="exact", source=f"{COMPANY} fund page"))
                note = f"shares out {out:,.0f} for {day}, NAV {nav}"
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of}, weights {weights:.2f}%; {note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
