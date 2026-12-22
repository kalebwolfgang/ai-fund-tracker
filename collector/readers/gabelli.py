"""Gabelli: one holdings file per fund, plus NAV and fund size on the fund page.

File: https://gabelli.com/wp-content/uploads/Holdings_{ticker}.csv (same address every day)
  Account Description, Position Date, Stock Ticker, Security Description(Long), Shares/Par,
  Price, Security CUSIP, % of Net Assets. There is no market value, and foreign stocks are
  priced in their own currency. So the fund's size is worked out from the US stocks
  (shares x price / weight), and a line's value is shares x price when that agrees with its
  weight, or weight x fund size when it doesn't (foreign stocks, bills).
Page: https://gabelli.com/ticker/{ticker}/ : NAV and total net assets (rounded to $0.1 million).

DATE RULE: the file is dated the NEXT trading day. The file dated 12/21/2026 has AeroVironment
at 137.33, ATI at 212.02 and Albany at 61.62: the Dec 18 closes (Dec 21's were 143.27 and
216.01). It is saved under Dec 18. The page is same day: its 12/21/2026 market price of 51.24
is that day's close (checked Dec 21, 2026).

SHARES OUTSTANDING: not published. Estimate = net assets on the page / NAV, +/- 0.2% because
the net assets are rounded.
"""
import csv
import io
import re
import statistics

from collector import common

COMPANY = "Gabelli"
FILE = "https://gabelli.com/wp-content/uploads/Holdings_{}.csv"
PAGE = "https://gabelli.com/ticker/{}/"


def read_lines(text):
    lines = [{re.sub(r"\s+", " ", (k or "")).strip().lower(): (v or "").strip() for k, v in r.items()}
             for r in csv.DictReader(io.StringIO(text.lstrip("\ufeff")))]
    lines = [r for r in lines if r.get("position date")]
    if not lines or "shares/par" not in lines[0]:
        raise RuntimeError("the holdings file's layout changed")
    return lines


def fund_size(lines):
    """Net assets from the US stocks: shares x price / weight, middle value."""
    sizes = []
    for r in lines:
        q, p, w = (common.to_number(r[k]) for k in ("shares/par", "price", "% of net assets"))
        if r["stock ticker"] and r["security cusip"][:1].isdigit() and q and p and w and w > 0.5:
            sizes.append(q * p / w * 100)
    if len(sizes) < 5:
        raise RuntimeError("too few US stocks to work out the fund's size")
    return statistics.median(sizes)


def to_row(fund, as_of, label, r, size):
    q, p, w = (common.to_number(r[k]) for k in ("shares/par", "price", "% of net assets"))
    name, ticker = r["security description(long)"], r["stock ticker"].replace("/", ".")
    value = None if w is None else round(size * w / 100, 2)
    if q and p and value and abs(q * p / value - 1) < 0.02:
        value = round(q * p, 2)
    cash = "NET CURRENT ASSETS" in name.upper()
    return common.holding_row(fund, as_of, label, name=name, ticker=ticker, ids=[] if cash else [r["security cusip"]],
                              shares=q, market_value_usd=value, weight_pct=w, line_type="cash" if cash else None)


def page_numbers(text):
    """(day, NAV, net assets) from the page, all for the same day or None."""
    a = re.search(r"Total Net Assets as of\s+(\d\d?/\d\d?/\d{4})\s+\$([\d.,]+)\s*([MB])", text, re.I)
    n = re.search(r"\bNAV as of\s+(\d\d?/\d\d?/\d{4})\s+\$([\d.,]+)", text, re.I)
    if not a or not n or a.group(1) != n.group(1):
        return None
    size = common.to_number(a.group(2)) * (1e9 if a.group(3).upper() == "B" else 1e6)
    return common.parse_date(n.group(1), ["%m/%d/%Y"]), common.to_number(n.group(2)), size


def run():
    report = {"source": FILE, "funds": {}}
    stats = []
    for fund in common.funds_for(COMPANY):
        try:
            r = common.get(FILE.format(fund))
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            lines = read_lines(r.text)
            label = lines[0]["position date"]
            as_of = common.previous_trading_day(common.parse_date(label, ["%m/%d/%Y"]))
            common.save_raw(COMPANY, as_of, f"{fund}_holdings.csv", r.content)
            size = fund_size(lines)
            rows = [to_row(fund, as_of, label, x, size) for x in lines]
            saved = common.save_holdings(fund, as_of, rows)

            page = common.get(PAGE.format(fund))
            got = page_numbers(common.page_text(page.text)) if page.status_code == 200 else None
            note = "shares outstanding NOT estimated: NAV or net assets missing on the page"
            if got:
                day, nav, assets = got
                out = round(assets / nav)
                stats.append(common.stats_row(fund, day, day.strftime("%m/%d/%Y"), shares_outstanding=out, net_assets_usd=assets, nav=nav,
                                              shares_method="estimated", shares_margin="+/- 0.2%", source=f"{COMPANY} (net assets / NAV)"))
                note = f"estimated shares out {out:,} for {day}, NAV {nav}"
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of}, weights {weights:.2f}%; {note}"
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT estimated" in v]
    if problems:
        report["problems"] = problems
    return report
