"""Checks the paper trading itself, on every run (called by collector/alarm.py). A rule that quietly
stops recording, or a score that can't be right, turns the run red like a missing fund does.

  CRASHED   a paper-trading page couldn't be built (the rest of the site still was)
  STALLED   a basket rule hasn't recorded a day for 3 trading days in a row
  LEDGER    a basket was recorded twice, or before its day was over
  SCORE     a finished basket made or lost more than 40% in a week, or never got its last prices
  PRICES    SPY or QQQ is missing a day, so nothing can be compared
Plain Python, no AI.
"""
import csv
import datetime as dt
import json
import os

from collector import baskets, common, market
from collector.health import trading_days

CRASH_LOG = os.path.join(common.DATA, "status", "paper_crash.txt")
STALLED = 3
TOO_MUCH = 40


def _rows(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def problems(due, page=None):
    """[text]. `due` is the newest trading day whose data should be in by now."""
    out = []
    if os.path.exists(CRASH_LOG):
        with open(CRASH_LOG, encoding="utf-8") as f:
            out.append("CRASHED: " + f.read().strip())
    rows, seen, last = _rows(baskets.LEDGER), set(), {}
    for r in rows:
        key = (r["rule"], r["date"])
        if key in seen:
            out.append(f"LEDGER: {r['rule']} for {r['date']} was recorded twice")
        seen.add(key)
        if dt.datetime.fromisoformat(r["known_at"].replace("Z", "+00:00")) < common.closes_at(dt.date.fromisoformat(r["date"])):
            out.append(f"LEDGER: {r['rule']} for {r['date']} was recorded before that day was over")
        last[r["rule"]] = max(r["date"], last.get(r["rule"], ""))
    for rule, name, _ in baskets.RULES:
        newest = last.get(rule, "")
        missing = [d for d in trading_days(baskets.START, due) if d > newest] if due >= baskets.START else []
        if len(missing) >= STALLED:
            out.append(f"STALLED: {name} has recorded nothing since {newest or 'it started'}")
    if page is None:
        path = os.path.join(common.ROOT, "docs", "data", "baskets.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                page = json.load(f)
    for t in (page or {}).get("trades", []):
        if t["status"] == "done" and abs(t["ret"]) > TOO_MUCH:
            out.append(f"SCORE: {t['rule']} for {t['date']} shows {t['ret']}% in a week")
        if t["status"] == "prices coming" and len(trading_days(t["buy"], max(due, t["buy"]))) > baskets.HOLD + 14:
            out.append(f"SCORE: {t['rule']} for {t['date']} never got its last prices")
    have = market.total_returns({"SPY", "QQQ"})
    for s in ("SPY", "QQQ"):
        gone = [d for d in trading_days(max(baskets.START, (dt.date.fromisoformat(due) - dt.timedelta(20)).isoformat()), due) if d not in have.get(s, {})] if due >= baskets.START else []
        if gone:
            out.append(f"PRICES: {s} has no price for {', '.join(gone)}")
    return out
