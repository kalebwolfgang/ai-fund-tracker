"""Checks the paper trading itself, on every run (called by collector/alarm.py). A rule that quietly
stops recording, or a score that can't be right, turns the run red like a missing fund does.

  CRASHED   a paper-trading page couldn't be built (the rest of the site still was)
  STALLED   a basket rule hasn't recorded a day for 3 trading days in a row
  LEDGER    a basket was recorded twice, or before its day was over
  SCORE     a finished basket made or lost more than 40% in a week, or never got its last prices
  TRENDS    the same kinds of trouble in the 100 topic scores and the account that trades them
  ACCOUNT   the same kinds of trouble in the three-team account, the one being tested
  PRICES    SPY or QQQ is missing a day, so nothing can be compared; or too many prices aren't the ones in the fund files (collector/pricecheck.py)
  HELD BACK a stock was passed over because one of its numbers can't be trusted yet (collector/pickcheck.py)
Plain Python, no AI.
"""
import csv
import datetime as dt
import json
import os

from collector import baskets, common, company_news, k8, managers, market, niches, pair, pickcheck, pricecheck, reports, paused, trends, k7, trio, votes
from collector.health import trading_days

CRASH_LOG = os.path.join(common.DATA, "status", "paper_crash.txt")
STALLED = 3
TOO_MUCH = 40


def _rows(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _page(name):
    path = next((p for p in (os.path.join(common.DATA, "workings", name), os.path.join(common.ROOT, "docs", "data", name)) if os.path.exists(p)), "")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def trend_problems(due, page=None, second=None):
    """[text] about the 100 topics and their account (collector/trends.py), or the second one (collector/niches.py)."""
    word = "TRENDS (second account)" if second else "TRENDS"
    out, scores, orders, owned = [], trends.recorded(second and second.SCORES), _rows((second or trends).LEDGER), {}
    early = lambda r: dt.datetime.fromisoformat(r["known_at"].replace("Z", "+00:00")) < common.closes_at(dt.date.fromisoformat(r["date"]))
    keys, days = set(), set()
    for r in scores:
        if (r["date"], r["topic"]) in keys:
            out.append(f"{word}: {r['topic']} was scored twice for {r['date']}")
        keys.add((r["date"], r["topic"]))
        days.add(r["date"])
        if not 0 <= float(r["score"]) <= 1:
            out.append(f"{word}: {r['topic']} has a score of {r['score']} for {r['date']}")
    if any(early(r) for r in scores + orders):
        out.append(f"{word}: something was recorded before its day was over")
    newest = max(days, default="")
    missing = [d for d in trading_days(trends.START, due) if d > newest] if due >= trends.START else []
    if len(missing) >= STALLED:
        out.append(f"{word}: STALLED, no topic scores since {newest or 'the start'}")
    gone = [d for d in trading_days(trends.START, newest) if d not in days] if newest >= trends.START else []
    if gone:
        out.append(f"{word}: no scores saved for {', '.join(gone)}")
    area = {t["topic"]: t["area"] for t in (second or trends).topics()}
    for r in orders:
        name = r["topic"]
        if (r["action"] == "buy") == (name in owned):
            out.append(f"{word}: {name} was {'bought while owned' if r['action'] == 'buy' else 'sold but not owned'} on {r['date']}")
        owned.pop(name, None) if r["action"] == "sell" else owned.update({name: area.get(name, "")})
        most = max((list(owned.values()).count(a) for a in owned.values()), default=0)
        if len(owned) > trends.SPOTS or most > trends.PER_AREA:
            out.append(f"{word}: {len(owned)} topics owned and {most} from one area after {r['date']}")
    page = page if page is not None else _page("niches.json" if second else "trends.json")
    for name, line in ((page or {}).get("lines") or {}).items():
        for (_, a), (d, b) in zip(line, line[1:]):
            if abs((1 + b / 100) / (1 + a / 100) - 1) > 0.15:
                out.append(f"{word}: {name} moved from {a}% to {b}% in one day, {d}")
    if page and page["through"] < newest:
        out.append(f"{word}: the page stops at {page['through']} but scores go to {newest}")
    return out


def pair_problems(due, page=None, ledger=None, name="pair.json", word="SECOND ACCOUNT", first=pair.START):
    """[text] about the second account, two teams side by side (collector/pair.py), or the third (trio.py)."""
    out, rows, seen, by = [], _rows(ledger or pair.LEDGER), set(), {}
    for r in rows:
        picks, key = r["stocks"].split(), (r["version"], r["date"])
        if key in seen:
            out.append(f"{word}: {r['version']} checked twice on {r['date']}")
        seen.add(key)
        by.setdefault(r["version"], []).append(r["date"])
        if dt.datetime.fromisoformat(r["known_at"].replace("Z", "+00:00")) < common.closes_at(dt.date.fromisoformat(r["date"])):
            out.append(f"{word}: {r['version']} for {r['date']} was recorded before that day was over")
        if len(picks) != pair.STOCKS or len(set(picks)) < len(picks):
            out.append(f"{word}: {r['version']} for {r['date']} can't be right: {len(picks)} stocks")
    page = page if page is not None else _page(name) or {}
    why = page.get("problem")
    start = min((r["date"] for r in rows), default=first)
    for v in pair.VERSIONS:
        done = by.get(v["key"], [])
        since = votes.next_check(v, done, start, start) if done else start
        if due >= since and len(trading_days(since, due)) > STALLED:
            out.append(f"{word}: STALLED, {v['key']} should have checked on {since}" + (f" ({why})" if why else ""))
            break
    for k, line in (page.get("lines") or {}).items():
        for (_, a), (d, b) in zip(line, line[1:]):
            if abs((1 + b / 100) / (1 + a / 100) - 1) > 0.15:
                out.append(f"{word}: {k} moved from {a}% to {b}% in one day, {d}")
    return out


def k7_problems(due, page=None, rows=None, second=False):
    """[text] about K7 Fresh, or K7 Continuation (collector/k7.py)."""
    word, versions = ("K7 CONTINUATION", k7.continued()[0]) if second else ("K7 FRESH", k7.VERSIONS)
    out, rows, seen, by = [], _rows(k7.LEDGER2 if second else k7.LEDGER) if rows is None else rows, set(), {}
    for r in rows:
        picks, key = r["stocks"].split(), (r["version"], r["date"])
        if key in seen:
            out.append(f"{word}: {r['version']} checked twice on {r['date']}")
        seen.add(key)
        by.setdefault(r["version"], []).append(r["date"])
        if dt.datetime.fromisoformat(r["known_at"].replace("Z", "+00:00")) < common.closes_at(dt.date.fromisoformat(r["date"])):
            out.append(f"{word}: {r['version']} for {r['date']} was recorded before that day was over")
        if len(set(picks)) != k7.BIG[r["part"]][0] or len(set(picks)) < len(picks):
            out.append(f"{word}: {r['version']} for {r['date']} can't be right: {len(picks)} stocks")
    page = page if page is not None else _page("k7_continued.json" if second else "k7.json") or {}
    start, why = min((r["date"] for r in rows), default=k7.START), page.get("problem")
    for v in versions:
        done = ([v["begin"]] if "begin" in v and rows else []) + by.get(v["key"], [])
        since = votes.next_check(v, done, v.get("begin") or start, start) if done else start
        if due >= since and len(trading_days(since, due)) > STALLED:
            out.append(f"{word}: STALLED, {v['key']} should have checked on {since}" + (f" ({why})" if why else ""))
            break
    return out + bought_problems(due, word, page, rows, by, _rows(k7.LEDGER) if second else rows)


def bought_problems(due, word, page, rows, by, first_rows):
    """Did it really buy? Every list known two closes ago or longer has to be filled, and what it owns has to add up to its value. The same for K7 and K8. first_rows: the ledger whose first list decides the day it begins."""
    out = []
    through = page.get("through") or ""
    if rows and through:
        first = min((r["known_at"] for r in first_rows), default="9999-01-01T00:00:00Z")          # Continuation begins together with Fresh
        ready = [d for d in trading_days(first[:10], through) if common.closes_at(dt.date.fromisoformat(d)) > dt.datetime.fromisoformat(first.replace("Z", "+00:00"))]
        if len(ready) >= 2 and not page.get("held"):
            out.append(f"{word}: DID NOT BUY, its first list was known before the close of {ready[0]} but it owns nothing")
    if page.get("held"):
        total = sum(h["usd"] for h in page["held"])
        if not 0.97 < total / page["value"] < 1.03:
            out.append(f"{word}: what it owns adds up to {total:,.0f} dollars, not to its value of {page['value']:,.0f}")
        newest = {}
        for r in rows:
            if common.closes_at(dt.date.fromisoformat(through)) > dt.datetime.fromisoformat(r["known_at"].replace("Z", "+00:00")) + dt.timedelta(days=4):
                newest[r["version"]] = max(r, newest.get(r["version"], r), key=lambda q: q["date"])
        have = {h["t"] for h in page["held"]}
        gone = sorted({s for k, r in newest.items() if r["date"] == max(by[k]) for s in r["stocks"].split()} - have)
        if gone:
            out.append(f"{word}: DID NOT BUY {', '.join(gone[:8])}, on its list for days")
    line = (page.get("lines") or {}).get("k7", [])
    for (_, a), (d, b) in zip(line, line[1:]):
        if abs((1 + b / 100) / (1 + a / 100) - 1) > 0.15:
            out.append(f"{word}: moved from {a}% to {b}% in one day, {d}")
    return out


def k8_problems(due, page=None, rows=None, second=False):
    """[text] about K8 Fresh, or K8 Continuation: its extra stakes (collector/k8.py). The rest of it is K7's."""
    word, versions = ("K8 CONTINUATION", k8.continued()[0]) if second else ("K8 FRESH", k8.VERSIONS)
    rows = _rows(k8.LEDGER2 if second else k8.LEDGER) if rows is None else rows
    page = page if page is not None else _page("k8_continued.json" if second else "k8.json") or {}
    if not rows:
        return [f"{word}: no list at all"] if _rows(k7.LEDGER) and page else []
    out, seen, by = [], set(), {}
    for r in rows:
        picks, all_, key = r["stocks"].split(), r["agree"].split(), (r["version"], r["date"])
        if key in seen:
            out.append(f"{word}: {r['version']} checked twice on {r['date']}")
        seen.add(key)
        by.setdefault(r["version"], []).append(r["date"])
        if dt.datetime.fromisoformat(r["known_at"].replace("Z", "+00:00")) < common.closes_at(dt.date.fromisoformat(r["date"])):
            out.append(f"{word}: {r['version']} for {r['date']} was recorded before that day was over")
        if len(picks) > k8.MOST or len(set(picks)) < len(picks) or set(picks) - set(all_) or (all_ and len(picks) < min(len(all_) // 2, k8.MOST)):
            out.append(f"{word}: {r['version']} for {r['date']} can't be right: {len(picks)} of {len(all_)} stocks")
    start, why = min(r["date"] for r in rows), page.get("problem")
    for v in versions:
        done = ([v["begin"]] if "begin" in v else []) + by.get(v["key"], [])
        since = votes.next_check(v, done, v.get("begin") or start, start) if done else start
        if due >= since and len(trading_days(since, due)) > STALLED:
            out.append(f"{word}: STALLED, {v['key']} should have checked on {since}" + (f" ({why})" if why else ""))
            break
    return out + bought_problems(due, word, page, rows, by, _rows(k7.LEDGER))


def slow_problems():
    """[text] about the weekly data (collector/slow.py; not imported here, it needs more programs than the daily run has)."""
    try:
        with open(os.path.join(common.DATA, "status", "slow.json"), encoding="utf-8") as f:
            s = json.load(f)
    except (OSError, ValueError):
        return []
    age = lambda d: (dt.date.fromisoformat(common.COLLECTED_AT[:10]) - dt.date.fromisoformat(d[:10])).days
    out = [f"SLOW DATA: not made since {s['ran'][:10]}"] if age(s["ran"]) > 16 else []
    if age(s["news_to"]) > 30:
        out.append(f"SLOW DATA: the news counts end on {s['news_to']}")
    if age(s["company_reports_to"]) > 150:
        out.append(f"SLOW DATA: the open copy of company reports ends on {s['company_reports_to']}")
    return out + [f"SLOW DATA: refused, {x}" for x in s["refused"]]


def vote_problems(due, page=None):
    """[text] about the pretend account being tested (collector/votes.py)."""
    out, rows, splits, seen, by = [], _rows(votes.LEDGER), _rows(votes.SPLITS), set(), {}
    early = lambda r: dt.datetime.fromisoformat(r["known_at"].replace("Z", "+00:00")) < common.closes_at(dt.date.fromisoformat(r["date"]))
    for r in rows:
        v, picks, key = votes.BY_KEY.get(r["version"]), r["stocks"].split(), (r["version"], r["date"])
        if key in seen:
            out.append(f"ACCOUNT: {r['version']} checked twice on {r['date']}")
        seen.add(key)
        by.setdefault(r["version"], []).append(r["date"])
        if early(r):
            out.append(f"ACCOUNT: {r['version']} for {r['date']} was recorded before that day was over")
        if not v or v["team"] != r["team"] or len(picks) > v["stocks"] or len(set(picks)) < len(picks) or not picks:
            out.append(f"ACCOUNT: {r['version']} for {r['date']} can't be right: {len(picks)} stocks")
    for r in splits:
        if early(r) or abs(sum(float(r[k]) for k in votes.TEAMS) - 1) > 0.001 or min(float(r[k]) for k in votes.TEAMS) < 0.05:
            out.append(f"ACCOUNT: the money split of {r['date']} can't be right: {', '.join(r[k] for k in votes.TEAMS)}")
    if len({r["date"] for r in splits}) < len(splits):
        out.append("ACCOUNT: the money was split twice on one day")
    why = (page if page is not None else _page("votes.json") or {}).get("problem")
    why = f" ({why})" if why else ""
    start = min((r["date"] for r in rows), default=votes.START)
    for v in votes.VERSIONS:
        done = by.get(v["key"], [])
        since = votes.next_check(v, done, start, start) if done else start
        if due >= since and len(trading_days(since, due)) > STALLED:
            out.append(f"ACCOUNT: STALLED, version {v['key']} should have checked on {since}{why}")
            break
    if rows and due >= start and votes.split_due(splits, start, due):
        n = len(trading_days(start, due)) - 1
        if n % votes.SPLIT_EVERY >= STALLED or not splits:
            out.append(f"ACCOUNT: STALLED, the money should have been split again by now{why}")
    page = page if page is not None else _page("votes.json")
    for name, line in ((page or {}).get("lines") or {}).items():
        for (_, a), (d, b) in zip(line, line[1:]):
            if abs((1 + b / 100) / (1 + a / 100) - 1) > 0.15:
                out.append(f"ACCOUNT: {name} moved from {a}% to {b}% in one day, {d}")
    news = max(company_news.saved(), default="")
    if rows and news and len(trading_days(news, due)) > company_news.LATE + 1:
        out.append(f"ACCOUNT: no company news since {news}")
    through = managers.saved()[1]
    if through and (int(due[:4]) - int(through[:4])) * 12 + int(due[5:7]) - int(through[5:7]) >= votes.OLD:
        out.append(f"ACCOUNT: the manager reports stop at {through}. Run the SEC fund history workflow (managers) and see if newer ones are out")
    return out


def problems(due, page=None, trend_page=None, niche_page=None, vote_page=None):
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
        if len(missing) >= STALLED and not paused.off("baskets"):
            out.append(f"STALLED: {name} has recorded nothing since {newest or 'it started'}")
    page = _page("baskets.json") if page is None else page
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
    return out + trend_problems(due, trend_page) + trend_problems(due, niche_page, niches) + vote_problems(due, vote_page) + pair_problems(due) + pair_problems(due, None, trio.LEDGER, "trio.json", "THIRD ACCOUNT", trio.START) + k7_problems(due) + k7_problems(due, second=True) + k8_problems(due) + k8_problems(due, second=True) + reports.problems() + slow_problems() + ["PRICES: " + x for x in pricecheck.trouble()] + pickcheck.troubles()
