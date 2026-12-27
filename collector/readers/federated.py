"""Federated Hermes: one data answer per fund with every holding, and one with its price.

Holdings: https://www.federatedhermes.com/external/open/corpwebsite/v1/api/EtfDailyHoldings?productId={id}
  {"asOfDate": "20261224", "Holdings": [{ticker, name, securityType ("Common Stock", "Foreign
  Stock", "Money Market", "Net Current Assets", "Cash"), sharesNumberOfContracts, marketValue,
  price, ISIN, SEDOL, CUSIP, marketValueWeight (percent), posDate}]}
Price: https://www.federatedhermes.com/external/open/corpwebsite/v1/api/ProductDetailMeasure?productId={id}
  data.NAV and data.NAVDate (20261223).

TWO DAYS IN ONE ANSWER: on Dec 26, 2026 every line came twice, in random order, both marked
Dec 24: once at Dec 24 closing prices and once at Dec 23's. Nothing in a line names its day,
but value / weight gives the fund's total that day ($1,246.85M or $1,234.83M), so the lines
fall into two clean sets. Each set has to add up to its own total, or nothing is saved.

DATE RULE: never taken from the label alone. A set belongs to the day whose closing prices it
carries, checked against other companies' saved files. The newest set is saved. With no other
file to check against yet, the run says it is waiting.

SHARES OUTSTANDING: not published. Estimate = a day's total / the NAV of that same day. The
NAV on the page is often a day behind, so that day's saved holdings are used. The NAV is
rounded to 1 cent.
"""

import csv
import glob
import json
import math
import os

from collector import common

COMPANY = "Federated Hermes"
API = "https://www.federatedhermes.com/external/open/corpwebsite/v1/api/"
IDS = {"FDV": 17671}
TYPES = {"common stock": "stock", "foreign stock": "stock", "preferred stock": "stock", "money market": "money_market",
         "net current assets": "cash", "cash": "cash"}


def day_sets(holdings):
    """Split the lines into one set per day, by the fund total each line implies. A small line's
    percent is too rounded to tell, so its place is taken by whichever set lacks it.
    -> [[line]], each adding up to its own total (within 0.05%)."""
    def total(h):
        v, w = common.to_number(h.get("marketValue")), common.to_number(h.get("marketValueWeight"))
        return v / w * 100 if v and w and abs(w) >= 0.5 else None
    known = sorted(t for t in map(total, holdings) if t)
    if not known:
        raise RuntimeError("no line has both a value and a weight")
    groups = [[known[0]]]
    for t in known[1:]:
        if t / groups[-1][-1] - 1 > 0.0005:
            groups.append([])
        groups[-1].append(t)
    middles = [g[len(g) // 2] for g in groups]
    sets = [[] for _ in middles]
    def key(h):
        return h.get("CUSIP") or h.get("ISIN") or h.get("name")
    for h in holdings:
        t = total(h)
        if t:
            sets[min(range(len(middles)), key=lambda i: abs(middles[i] - t))].append(h)
    small = {}
    for h in holdings:
        if not total(h):
            small.setdefault(key(h), []).append(h)
    for lines in small.values():
        def off(i, h):
            v, w = common.to_number(h.get("marketValue")) or 0, common.to_number(h.get("marketValueWeight")) or 0
            return abs(v / middles[i] * 100 - w)
        free = list(range(len(middles)))
        for h in sorted(lines, key=lambda h: -(common.to_number(h.get("marketValueWeight")) or 0)):
            i = min(free or range(len(middles)), key=lambda i: off(i, h))
            sets[i].append(h)
            if i in free:
                free.remove(i)
    for middle, s in zip(middles, sets):
        got = sum(common.to_number(h.get("marketValue")) or 0 for h in s)
        names = [key(h) for h in s]
        if abs(got / middle - 1) > 0.0005 or len(names) != len(set(names)):
            raise RuntimeError(f"the lines could not be split by day: {len(s)} lines add up to {got:,.0f}, not {middle:,.0f}")
    return sets


def known_prices(day, skip=()):
    """ticker -> closing price on that day, from every other company's saved US holdings."""
    out = {}
    for path in glob.glob(os.path.join(common.DATA, "holdings", "*", f"{day.isoformat()}.csv")):
        if os.path.basename(os.path.dirname(path)) in skip:
            continue
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                t = (r["ticker"] or "").replace(" US", "").replace("/", ".").strip()
                p = common.to_number(r.get("price_usd"))
                if r["line_type"] == "stock" and t and p and " " not in t:
                    out.setdefault(t, p)
    return out


def day_of(lines, label_day, skip=()):
    """The trading day whose closing prices these lines carry: the label's day or one of the two before it."""
    mine = {(h.get("ticker") or "").replace("/", ".").strip(): common.to_number(h.get("price")) for h in lines if "stock" in (h.get("securityType") or "").lower()}
    day = common.market_day(label_day)
    for _ in range(3):
        saved = known_prices(day, skip)
        both = [t for t in mine if t and mine[t] and t in saved]
        same = sum(abs(mine[t] - saved[t]) < 0.006 for t in both)
        if len(both) >= 8 and same >= 0.8 * len(both):
            return day
        day = common.previous_trading_day(day)
    return None


def to_row(fund, as_of, label, h):
    kind = (h.get("securityType") or "").strip()
    line_type = TYPES.get(kind.lower())
    cash = line_type == "cash"
    return common.holding_row(
        fund, as_of, label, name=(h.get("name") or "").strip(), ticker="" if cash else (h.get("ticker") or "").strip(),
        ids=[] if cash else [x for x in (h.get("ISIN"), h.get("CUSIP"), h.get("SEDOL")) if x],
        shares=None if cash else common.to_number(h.get("sharesNumberOfContracts")), market_value_usd=common.to_number(h.get("marketValue")),
        weight_pct=common.weight_to_pct(h.get("marketValueWeight"), is_fraction=False), currency="USD" if cash else "",
        line_type=line_type, security_type=kind)


def total_on(fund, day):
    """What the saved holdings of that day add up to, or None."""
    path = os.path.join(common.DATA, "holdings", fund, f"{day.isoformat()}.csv")
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as f:
        return sum(common.to_number(r["market_value_usd"]) or 0 for r in csv.DictReader(f))


def run():
    report = {"source": API + "EtfDailyHoldings?productId={id}", "funds": {}}
    stats, mine = [], set(common.funds_for(COMPANY))
    for fund in sorted(mine):
        try:
            r = common.get(f"{API}EtfDailyHoldings?productId={IDS[fund]}")
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            answer = r.json() or {}
            label, holdings = str(answer.get("asOfDate") or ""), answer.get("Holdings") or []
            if not label or not holdings:
                raise RuntimeError("holdings not found in answer")
            label_day = common.parse_date(label, ["%Y%m%d"])
            sets = [(day_of(s, label_day, mine), s) for s in day_sets(holdings)]
            totals = {d: sum(common.to_number(h["marketValue"]) or 0 for h in s) for d, s in sets if d}
            common.save_raw(COMPANY, max(totals) if totals else label_day, f"{fund}_holdings.json", json.dumps(answer, indent=1))
            if not totals:
                report["funds"][fund] = f"waiting: no other company's prices to date the file {label} by yet"
                continue
            as_of = max(totals)
            rows = [to_row(fund, as_of, label, h) for h in dict(sets)[as_of]]
            saved = common.save_holdings(fund, as_of, rows)
            p = common.get(f"{API}ProductDetailMeasure?productId={IDS[fund]}")
            facts = (p.json() or {}).get("data") or {} if p.status_code == 200 else {}
            nav, nav_day = common.to_number(facts.get("NAV")), str(facts.get("NAVDate") or "")
            nav_day = common.parse_date(nav_day, ["%Y%m%d"]) if nav_day else None
            total = (totals.get(nav_day) or total_on(fund, nav_day)) if nav and nav_day else None
            if total:
                shares = total / nav
                margin = int(math.ceil(shares * 0.005 / nav / 100) * 100)
                stats.append(common.stats_row(
                    fund, nav_day, nav_day.isoformat(), shares_outstanding=round(shares), net_assets_usd=round(total, 2), nav=nav,
                    shares_method="estimated", shares_margin=f"+/- {margin:,} shares", source=f"{COMPANY} (holdings total / NAV)"))
                so_note = f"estimated shares out {shares:,.0f} +/- {margin:,} as of {nav_day}"
            elif nav and nav_day:
                so_note = f"shares outstanding waiting: the NAV is for {nav_day}, no holdings saved for that day"
            else:
                so_note = "shares outstanding NOT found"
            weights = sum(x["weight_pct"] or 0 for x in rows)
            report["funds"][fund] = (f"{'saved' if saved else 'already had'} {len(rows)} lines for {as_of} (label {label}, {len(sets)} day(s) in the answer), "
                                     f"weights {weights:.2f}%; {so_note}")
        except Exception as e:
            report["funds"][fund] = f"FAILED: {type(e).__name__}: {e}"
    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
