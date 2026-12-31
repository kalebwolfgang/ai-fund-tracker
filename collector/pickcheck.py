"""Checks every number behind a pick before it is bought, and writes down where each came from (Kaleb, Dec 30, 2026: "I want to fix all of those"). Plain Python, no AI. The formula doesn't change: a stock with an odd number is passed over until the number is right or something else says the same. One already owned isn't sold for it.

A stock is held back when
  exchange   it doesn't trade on the NYSE or Nasdaq (over the counter, abroad)
  price      Yahoo and the fund files don't agree on its price in the last 5 trading days (collector/pricecheck.py), or it moved more than half in a day and no fund file confirms it
  size, research   its share count or research spending jumped without a second number that says so (data/labels/odd_numbers.csv, made every Saturday by collector/slow.py)
  report     the sales read in its press release aren't the official ones at the SEC (more than 3% apart), or its forecast is out of all proportion (tech companies)
  jump       a forecast jump also needs its sales confirmed: by the income table's own number for a year ago, or by the official report
A number that was looked at and is right goes into data/labels/checked_by_hand.csv (ticker, what, until, why) and counts as fine until that day.

  data/status/held_back.csv    every pick that was passed over: day, ticker, for which list, what is odd. A new one turns the daily run red, so that GitHub sends an email.
  data/paper/picks_sources.csv  for every stock when it is picked: price, size, research, sales, news, managers, forecast, each with its source, its day, and for forecasts and sales the line it was read from
"""
import datetime as dt
import os
from collections import defaultdict

import numpy as np

from collector import common, market
from collector.health import trading_days

P = lambda *a: os.path.join(common.DATA, *a)
HELD, SOURCES = P("status", "held_back.csv"), P("paper", "picks_sources.csv")
HELD_COLUMNS = ["date", "ticker", "list", "why", "noted"]
SOURCE_COLUMNS = ["date", "ticker", "list", "number", "value", "of", "source", "line"]
L = lambda n: market._read(P("labels", n))
APART = .03
SEC = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={}&type=10-&dateb=&owner=include&count=10"


def f_(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


def official(name, filed, rows):
    """The SEC's number for the quarter a press release of day `filed` is about: (sales, sales a year ago, report) or None. rows: data/labels/sec_quarters.csv of that company."""
    d = dt.date.fromisoformat(filed)
    for r in rows:
        end, public = dt.date.fromisoformat(r["quarter_end"]), dt.date.fromisoformat(r["public"])
        if 5 <= (d - end).days <= 80 and -5 <= (public - d).days <= 60:
            return f_(r["sales"]), f_(r["sales_ago"]), r["report"]
    return None


def report_troubles():
    """{ticker name: [(filed, what is wrong)]} and {(name, filed): sales confirmed?} for every press release read by itself."""
    sec = defaultdict(list)
    for r in L("sec_quarters.csv"):
        sec[r["name"]].append(r)
    bad, sure = defaultdict(list), {}
    for r in L("k7_reports.csv"):
        v, o = f_(r["revenue"]), official(r["name"], r["filed"], sec.get(r["name"], ()))
        sure[r["name"], r["filed"]] = r["sales_sure"] == "1"
        if o and o[0] > 0 and v > 0:
            off = v / o[0] - 1
            sure[r["name"], r["filed"]] = abs(off) <= APART
            if abs(off) > APART:
                bad[r["name"]].append((r["filed"], f"report: its press release was read as {v:.3f} billion of sales, the official report says {o[0]:.3f}"))
        p = f_(r["promise"])
        base = v if v == v else o[0] if o else np.nan
        if p > 0 and base > 0 and not .6 < p / base < 1.7:
            bad[r["name"]].append((r["filed"], f"report: a forecast of {p:.3f} billion after {base:.3f} doesn't look right"))
    return bad, sure


def fine_by_hand(day):
    return {(r["ticker"], r["what"]) for r in L("checked_by_hand.csv") if r["until"] >= day}


def odd(day, symbols, raw):
    """{ticker: [what is odd]} on the close of `day`, for the stocks K7 thinks about."""
    from collector import coverage
    out, ex = defaultdict(list), coverage.exchanges()
    for s in symbols:
        if not coverage.buyable(s, ex):
            out[s].append(f"exchange: it trades on {ex.get(coverage.plain(s), 'no US exchange').replace('other: ', '')}, not on the NYSE or Nasdaq")
    days = sorted({d for s in ("AAPL", "MSFT", "JPM") for d in raw.get(s, {}) if d <= day})[-6:]
    lately = days[-5:]
    newest = defaultdict(dict)
    plain = {coverage.plain(s): s for s in symbols}
    for r in market._read(P("status", "price_differences.csv")):
        s = plain.get(coverage.plain(r["ticker"]))
        if s and r["date"] in lately:
            newest[s][r["date"]] = r
    for s, by in newest.items():
        r = by[max(by)]
        out[s].append(f"price: Yahoo says {r['yahoo']}, {r['companies']} fund companies say {r['funds']} for {r['date']}")
    seen = {r["symbol"] for r in market._read(os.path.join(market.ROOT, "stocks_state.csv")) if r["status"] == "ok"}
    splits = {(r["symbol"], r["date"]) for r in market._read(P("market", "events.csv")) if r["kind"] == "split"}
    try:
        from collector import pricecheck
        confirmed = {(coverage.plain(t), d) for d in lately for t in pricecheck.funds(d)}
    except Exception:
        confirmed = set()
    for s in symbols:
        v = raw.get(s, {})
        for a, b in zip(days, days[1:]):
            if a in v and b in v and abs(np.log(v[b][0] / v[a][0])) > np.log(1.5) and (coverage.plain(s), b) not in confirmed and (s, b) not in splits:
                out[s].append(f"price: it went from {v[a][0]:.2f} to {v[b][0]:.2f} on {b} and no fund file confirms it")
    have = set(symbols)
    for r in L("odd_numbers.csv"):
        if r["ticker"] in have:
            out[r["ticker"]].append(f"{r['what']}: {r['why']}")
    bad, _ = report_troubles()
    who = names()
    for name, rows in bad.items():
        t = who.get(name)
        newest_ = max((r["filed"] for r in L("k7_reports.csv") if r["name"] == name and r["filed"] <= day), default="")
        for filed, why in rows:
            if t in have and filed == newest_:
                out[t].append(why)
    ok = fine_by_hand(day)
    out = {s: [w for w in ws if (s, w.split(":")[0]) not in ok] for s, ws in out.items()}
    return {s: ws for s, ws in out.items() if ws}


def names():
    """{name of a report file: the ticker of today}"""
    from collector import reports
    size, out = {r["cik"].zfill(10): r["ticker"] for r in L("company_size.csv") + L("k7_more.csv")}, {}
    for cik, n in reports.companies().items():
        if cik in size or n not in out:
            out[n] = size.get(cik, out.get(n, n))
    return out


def confirmed(day):
    """{(ticker, day of the press release): are its sales confirmed?}, for the forecast jumps. Checked by hand counts as confirmed."""
    who, ok = names(), fine_by_hand(day)
    return {(who.get(n, n), filed): yes or bool({(who.get(n, n), "jump"), (who.get(n, n), "report")} & ok) for (n, filed), yes in report_troubles()[1].items()}


def waited(ticker, since):
    """Did a forecast jump of this company have to wait for its numbers since that day?"""
    return any(r["ticker"] == ticker and r["list"] == "forecast jump" and r["date"] >= since for r in market._read(HELD))


def note(day, which, passed, why):
    """Writes down the picks that were passed over; the same one with the same reason only once in 25 days."""
    since = (dt.date.fromisoformat(day) - dt.timedelta(25)).isoformat()
    have = {(r["ticker"], r["list"], r["why"].split(":")[0]) for r in market._read(HELD) if r["date"] >= since}
    market._append(HELD, HELD_COLUMNS, [dict(date=day, ticker=s, list=which, why="; ".join(why[s]), noted=common.COLLECTED_AT) for s in passed if (s, which, why[s][0].split(":")[0]) not in have])


def troubles(day=None):
    """[text] for the alarm: picks passed over in this run (the website is built in a step of its own, a few minutes before the alarm)."""
    since = (dt.datetime.fromisoformat(common.COLLECTED_AT.replace("Z", "+00:00")) - dt.timedelta(minutes=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return [f"HELD BACK: {r['ticker']} ({r['list']}) wasn't bought: {r['why']}" for r in market._read(HELD) if r["noted"] >= since]


def sources(day, picks, raw):
    """Rows for data/paper/picks_sources.csv. picks: {ticker: names of the lists it is newly on}."""
    size = {r["ticker"]: r for r in L("k7_more.csv") + L("company_size.csv")}
    fame, clue = {r["ticker"]: r for r in L("k7_more.csv") + L("company_fame.csv")}, {r["ticker"]: r for r in L("k7_clues.csv")}
    who, rep = names(), {}
    for r in L("k7_reports.csv"):
        if r["filed"] <= day:
            rep[who.get(r["name"], r["name"])] = r
    news_to = next((r["news_to"] for r in L("company_fame.csv")), "")
    held_to = next((r["managers_to"] for r in L("company_fame.csv")), "")
    rows = []
    for s, lists in sorted(picks.items()):
        q, m, c, r = size.get(s, {}), fame.get(s, {}), clue.get(s, {}), rep.get(s)
        d = max((x for x in raw.get(s, {}) if x <= day), default="")
        link = f"https://www.sec.gov/Archives/edgar/data/{int(q['cik'])}/{q['report'].replace('-', '')}/" if q.get("report") else SEC.format(q.get("cik", ""))
        put = lambda number, value, of, source, line="": rows.append(dict(date=day, ticker=s, list=" ".join(lists), number=number, value=value, of=of, source=source, line=line)) if value not in ("", None) else None
        put("price", raw[s][d][0] if d else "", d, "Yahoo Finance, compared with the fund files")
        put("shares", q.get("shares", ""), q.get("public", ""), link)
        put("research, a year", q.get("research", ""), q.get("public", ""), link)
        put("news stories, a year", m.get("news_year", ""), news_to, "GDELT")
        put("place with managers", m.get("managers_place", ""), held_to, "13F reports at the SEC")
        put("sales speeding up, place 0 to 1", c.get("speeding", ""), c.get("as_of", ""), link)
        if r:
            put("sales of the quarter, billions", r["revenue"], r["filed"], r["url"], r.get("sales_line", ""))
            put("its forecast, billions", r["promise"], r["filed"], r["url"], r.get("forecast_line", ""))
    return rows
