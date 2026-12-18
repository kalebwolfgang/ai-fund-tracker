"""Data health: which days are missing, which files look wrong, and how each source is doing.

Built with the website data (collector/site_data.py). Plain checks, no AI. Nothing
is deleted or changed here: problems are only listed, so a person can look.
"""

import csv
import datetime as dt
import os
import re
from collections import defaultdict

from collector import common


# ---------------------------------------------------------------- NYSE trading calendar
def _easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    month = (h + l_ - 7 * m + 114) // 31
    return dt.date(y, month, ((h + l_ - 7 * m + 114) % 31) + 1)


def _nth(y, month, weekday, n):
    d = dt.date(y, month, 1)
    d += dt.timedelta((weekday - d.weekday()) % 7)
    return d + dt.timedelta(7 * (n - 1))


def _last(y, month, weekday):
    d = dt.date(y, month + 1, 1) - dt.timedelta(1) if month < 12 else dt.date(y, 12, 31)
    return d - dt.timedelta((d.weekday() - weekday) % 7)


def _observed(d):
    return d - dt.timedelta(1) if d.weekday() == 5 else d + dt.timedelta(1) if d.weekday() == 6 else d


def nyse_holidays(y):
    """The New York Stock Exchange's full-day holidays (regular rules)."""
    days = {
        _nth(y, 1, 0, 3),                       # Martin Luther King Jr. Day
        _nth(y, 2, 0, 3),                       # Presidents' Day
        _easter(y) - dt.timedelta(2),           # Good Friday
        _last(y, 5, 0),                         # Memorial Day
        _observed(dt.date(y, 7, 4)),
        _nth(y, 9, 0, 1),                       # Labor Day
        _nth(y, 11, 3, 4),                      # Thanksgiving
        _observed(dt.date(y, 12, 25)),
    }
    ny = dt.date(y, 1, 1)
    if ny.weekday() != 5:                       # a Saturday New Year's Day is not made up on Friday
        days.add(_observed(ny))
    if y >= 2022:
        days.add(_observed(dt.date(y, 6, 19)))  # Juneteenth
    return days


def trading_days(start, end):
    """NYSE trading days from start to end, both included (ISO date strings)."""
    a, b = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    hol = set()
    for y in range(a.year, b.year + 1):
        hol |= nyse_holidays(y)
    out, d = [], a
    while d <= b:
        if d.weekday() < 5 and d not in hol:
            out.append(d.isoformat())
        d += dt.timedelta(1)
    return out


# ---------------------------------------------------------------- index review calendar
def third_friday(y, m):
    return _nth(y, m, 4, 3)


def load_index_calendar():
    path = os.path.join(common.ROOT, "index_calendar.csv")
    rows = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    return rows


def review_windows(dates):
    """Dates that fall in an index review week: from 2 trading days before to 5
    after the third Friday of March, June, September and December (when most
    index funds rebalance), or around a date listed in index_calendar.csv."""
    if not dates:
        return {}
    tds = trading_days(min(dates), (dt.date.fromisoformat(max(dates)) + dt.timedelta(10)).isoformat())
    idx = {d: i for i, d in enumerate(tds)}
    anchors = []
    y0, y1 = int(min(dates)[:4]), int(max(dates)[:4])
    for y in range(y0, y1 + 1):
        for m in (3, 6, 9, 12):
            anchors.append((third_friday(y, m).isoformat(), "Quarterly index reviews (third Friday)"))
    for r in load_index_calendar():
        if r.get("effective"):
            anchors.append((r["effective"], f"{r['index']}: {r.get('note', '')}".strip(": ")))
    out = {}
    for a, why in anchors:
        # nearest trading day on or before the anchor
        near = max((d for d in tds if d <= a), default=None)
        if near is None:
            continue
        i = idx[near]
        for d in tds[max(0, i - 2): i + 6]:
            out.setdefault(d, why)
    return {d: out[d] for d in dates if d in out}


# ---------------------------------------------------------------- checks
def manifest_repeats():
    path = os.path.join(common.DATA, "raw", "manifest.csv")
    out = defaultdict(list)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("repeat_of"):
                    out[r["company"]].append({"as_of": r["as_of"], "file": r["file"], "same_as": r["repeat_of"]})
    return out


def run_history():
    path = os.path.join(common.DATA, "status", "history.csv")
    last = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last[r["company"]] = r
    return last


def build(funds, fund_dates, stats, all_dates, loaded_latest, histories):
    """loaded_latest: fund -> (date, lines, stocks) for its two newest files [(d, lines, stocks), ...]."""
    end = all_dates[-1] if all_dates else None
    fund_rows = []
    for fund, dates in fund_dates.items():
        info = funds[fund]
        row = {"fund": fund, "company": info["company"], "bucket": info["bucket"], "days": len(dates),
               "first": dates[0] if dates else None, "latest": dates[-1] if dates else None, "missing": [], "checks": []}
        if dates and end:
            expected = trading_days(dates[0], end)
            have = set(dates)
            row["missing"] = [d for d in expected if d not in have]
            off = [d for d in dates if d not in set(expected)]
            if off:
                row["checks"].append(f"files dated on non-trading days: {', '.join(off[-3:])}")
        recent = loaded_latest.get(fund) or []
        if recent:
            d, lines, stocks = recent[-1]
            w = sum(x["weight"] or 0 for x in lines)
            if lines and not 97 <= w <= 103:
                row["checks"].append(f"weights add up to {w:.1f}%")
            bad = 0
            for x in lines:
                if x["type"] == "stock" and x["shares"] and x["price"] and x["value"] and not x.get("value_est"):
                    if abs(x["shares"] * x["price"] / x["value"] - 1) > 0.02:
                        bad += 1
            if bad:
                row["checks"].append(f"{bad} lines where shares x price is more than 2% off the value")
            dupes = len(lines) - len({(x["id"], x["shares"], x["value"]) for x in lines})
            if dupes > 0:
                row["checks"].append(f"{dupes} repeated lines")
            st = (stats.get(fund) or {}).get(d) or {}
            if st.get("nav") and st.get("shares_outstanding") and st.get("net_assets_usd") and st.get("size_source") == "reported":
                gap = st["nav"] * st["shares_outstanding"] / st["net_assets_usd"] - 1
                if abs(gap) > 0.01:
                    row["checks"].append(f"NAV x shares out is {gap * 100:+.1f}% off the fund size")
            if len(recent) > 1:
                n0, n1 = len(recent[-2][2]), len(stocks)
                if n0 and abs(n1 / n0 - 1) > 0.3:
                    row["checks"].append(f"number of stocks went from {n0} to {n1}")
        if dates and stats.get(fund):
            # Some companies (KraneShares) post the share count a day after the holdings.
            # A count from the day before is normal; only a longer gap is flagged.
            have = sorted(k for k, v in stats[fund].items() if v.get("shares_outstanding") and k <= dates[-1])
            if not have or len([t for t in trading_days(have[-1], dates[-1]) if t > have[-1]]) > 1:
                row["checks"].append("no shares outstanding for the latest holdings date")
        fund_rows.append(row)

    reps = manifest_repeats()
    runs = run_history()
    by_company = defaultdict(list)
    for r in fund_rows:
        by_company[r["company"]].append(r)
    sources = []
    for comp, rows in sorted(by_company.items()):
        from collector.main import ACTIVE
        key = re.sub(r"[^a-z]", "", comp.lower())
        reader = next((k for k in ACTIVE if k != "inbox" and key.startswith(k)), None)
        run = runs.get(reader or "inbox")        # companies read in the browser come in through the inbox
        latest = max((r["latest"] for r in rows if r["latest"]), default=None)
        behind = len([d for d in all_dates if latest and d > latest])
        status = "ok"
        if run and run.get("ok") == "False":
            status = "error" if run.get("error") else "warning"
        if behind > 2:
            status = "late"
        if reps.get(comp) and reps[comp][-1]["as_of"] == latest:
            status = "repeat"
        sources.append({"company": comp, "bucket": rows[0]["bucket"], "funds": len(rows), "latest": latest,
                        "via": "Chrome add-on" if not reader else "GitHub",
                        "behind": behind, "status": status,
                        "last_run": run["run"] if run else None, "last_error": (run or {}).get("error") or None,
                        "repeats": reps.get(comp, [])[-5:],
                        "missing_days": sum(len(r["missing"]) for r in rows),
                        "flags": sum(len(r["checks"]) for r in rows)})
    windows = review_windows(all_dates)
    return {"end": end, "funds": sorted(fund_rows, key=lambda r: (-len(r["checks"]) - len(r["missing"]), r["fund"])),
            "sources": sources,
            "review_days": [{"date": d, "why": w} for d, w in sorted(windows.items())],
            "calendar": load_index_calendar()}
