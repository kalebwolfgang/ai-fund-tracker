"""KraneShares: one CSV per fund, named by date.

File: https://kraneshares.com/csv/MM_DD_YYYY_{ticker}_holdings.csv
  Line 1: "AGIX Holdings","As of 2026-12-15","Holdings Are Subject To Change"
  Line 2: Rank,"Company Name","% of Net Assets",Ticker,Identifier,"Shares Held","Market Value($)"
  Identifier is an ISIN ("–" when none). Weight is already in percent.
  Only the newest file is kept online, so the reader looks for today's date
  and steps back a day at a time.

DATE RULE: same-day labeling. "As of 2026-12-15" = holdings at the Dec 15 close.

Fund page: https://kraneshares.com/etf/{ticker}/
  "Fund Details Data as of 12/15/2026 ... Net Assets $356,334,841
   Shares Outstanding 9,700,002" (both exact).

Private companies (e.g. Anthropic pre-IPO shares) use an internal code like
"1892140D" in the Ticker column; that is kept as other_id, not as a ticker.
"""

import csv
import datetime as dt
import html
import io
import re
import time

from collector import common

COMPANY = "KraneShares"
CSV_URL = "https://kraneshares.com/csv/{}_{}_holdings.csv"
PAGE = "https://kraneshares.com/etf/{}/"


def fetch_csv(fund):
    day = common.today_eastern()
    for back in range(7):
        d = day - dt.timedelta(days=back)
        if not common.is_trading_day(d):
            continue                    # no file is ever posted for these: don't ask
        time.sleep(1)                   # the site limits how fast it can be asked (429 on Dec 21, 2026)
        url = CSV_URL.format(d.strftime("%m_%d_%Y"), fund.lower())
        r = common.get(url)
        if r.status_code == 200 and "Holdings" in r.text[:60] and "As of" in r.text[:80]:
            return url, r.text
    raise RuntimeError("No holdings file found in the last 7 days")


def read_page(fund):
    r = common.get(PAGE.format(fund.lower()))
    if r.status_code != 200:
        raise RuntimeError(f"fund page HTTP {r.status_code}")
    t = re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>", " ", r.text)
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    m = re.search(r"Fund Details Data as of (\d\d/\d\d/\d{4}).{0,400}?Net Assets \$([\d,.]+) "
                  r"Shares Outstanding ([\d,]+)", t)
    if not m:
        return {}
    return {
        "label": m.group(1),
        "as_of": common.parse_date(m.group(1), ["%m/%d/%Y"]),
        "net_assets_usd": common.to_number(m.group(2)),
        "shares_outstanding": common.to_number(m.group(3)),
    }


def to_row(fund, as_of, label, r):
    name = r.get("Company Name") or ""
    ticker = (r.get("Ticker") or "").strip()
    ident = (r.get("Identifier") or "").strip().replace("–", "")
    ids = [ident]
    line_type = None
    currency = ""
    if not ticker and not ident:
        c = common.currency_from_name(name)
        if c or name.strip().upper() in ("CASH", "CASH & OTHER", "OTHER ASSETS & LIABILITIES"):
            line_type, currency = "cash", c or "USD"
    return common.holding_row(
        fund, as_of, label,
        name=name,
        ticker=ticker,
        ids=ids,
        shares=common.to_number(r.get("Shares Held")),
        market_value_usd=common.to_number(r.get("Market Value($)")),
        weight_pct=common.weight_to_pct(r.get("% of Net Assets"), is_fraction=False),
        currency=currency,
        line_type=line_type,
    )


def run():
    report = {"source": CSV_URL.format("MM_DD_YYYY", "{ticker}"), "funds": {}}
    stats = []

    for fund in common.funds_for(COMPANY):
        try:
            url, text = fetch_csv(fund)
            lines = text.lstrip("﻿").splitlines()
            m = re.search(r"As of (\d{4}-\d{2}-\d{2})", lines[0])
            if not m:
                raise RuntimeError(f"no date on line 1: {lines[0][:80]!r}")
            label = m.group(1)
            as_of = dt.date.fromisoformat(label)
            common.save_raw(COMPANY, as_of, url.rsplit("/", 1)[-1], text)

            rows = [to_row(fund, as_of, label, r)
                    for r in csv.DictReader(io.StringIO("\n".join(lines[1:])))
                    if (r.get("Company Name") or "").strip()]
            saved = common.save_holdings(fund, as_of, rows)

            facts = read_page(fund)
            if facts:
                stats.append(common.stats_row(
                    fund, facts["as_of"], facts["label"],
                    shares_outstanding=facts["shares_outstanding"],
                    net_assets_usd=facts["net_assets_usd"],
                    shares_method="reported", shares_margin="exact", source=COMPANY,
                ))
                so_note = f"shares out {facts['shares_outstanding']:,.0f} as of {facts['as_of']}"
            else:
                so_note = "shares outstanding NOT found on fund page"

            types = {}
            for x in rows:
                types[x["line_type"]] = types.get(x["line_type"], 0) + 1
            report["funds"][fund] = (
                f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}; {so_note}"
            )
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
