"""Daily market prices and volume, saved so any later idea has them.

Run with:  python -m collector.market

  data/market/etf/{year}.csv        every tracked fund, plus market gauges (SPY, sectors, bonds,
                                    gold, oil, dollar, volatility ...): open, high, low, close, volume
  data/market/stocks/{year-month}.csv   every stock any tracked fund holds or recently held:
                                    high, low, close, volume, in the stock's own currency
                                    (US ones every day since Dec 24, 2026: the baskets need fresh volume)
  data/market/events.csv            dividends and splits
  data/market/adjustments.csv       a saved close that the source later changed (first and later value)
  data/market/stocks_state.csv      when each stock was last fetched, and which can't be found

Source: Yahoo Finance's chart service (the one free price source that answers GitHub).
Funds are fetched once a day; the first time, two years back. US stocks are fetched once a day too,
and stocks abroad about once a week, a month at a time; a run stops after
STOCK_SECONDS and the next run carries on. From 8pm Eastern until some time in the night the source
leaves the day that just ended blank; its summary of the last session is used instead (see session), and
if that is missing too, the run skips the stocks that only wait for that day. A day is only saved once its trading is over.
Rows are only ever added. Plain Python, no AI, no key.
"""
import csv
import datetime as dt
import glob
import os
import time
from collections import defaultdict
from zoneinfo import ZoneInfo

import requests

from collector import common, prices

ET = ZoneInfo("America/New_York")
ROOT = os.path.join(common.DATA, "market")
GAUGES = {
    "SPY": "S&P 500", "QQQ": "Nasdaq-100", "RSP": "S&P 500, every company equal", "IWM": "Small companies", "DIA": "Dow",
    "XLK": "Technology", "XLC": "Communication", "XLY": "Consumer, wants", "XLP": "Consumer, needs", "XLF": "Financials",
    "XLV": "Health care", "XLI": "Industrials", "XLE": "Energy", "XLB": "Materials", "XLU": "Utilities", "XLRE": "Real estate",
    "XBI": "Biotech", "MTUM": "Momentum stocks", "VUG": "Growth stocks", "VTV": "Value stocks",
    "EFA": "Developed markets abroad", "EEM": "Emerging markets", "FXI": "China", "EWJ": "Japan", "EWY": "South Korea",
    "EWT": "Taiwan", "TLT": "Long US bonds", "IEF": "7-10 year US bonds", "HYG": "Risky company bonds", "LQD": "Safe company bonds",
    "GLD": "Gold", "USO": "Oil", "CPER": "Copper", "UUP": "US dollar", "^VIX": "Expected S&P 500 swings (VIX)",
    "^TNX": "10-year US interest rate", "BTC-USD": "Bitcoin",
}
ETF_COLUMNS = ["date", "symbol", "open", "high", "low", "close", "volume", "collected_at"]
STOCK_COLUMNS = ["date", "id", "symbol", "high", "low", "close", "volume", "currency"]
EVENT_COLUMNS = ["date", "symbol", "kind", "value", "noticed"]
STATE_COLUMNS = ["symbol", "fetched", "status", "exchange"]
VENUE = {}                                      # {symbol: the exchange it trades on, as the price source names it}: only stocks of the NYSE and Nasdaq can be bought (collector/pickcheck.py)
STOCK_EVERY = 6            # days between fetches of one stock abroad (each fetch covers a month)
STOCK_SECONDS = 840        # enough for every US stock in one run (about 1,800 at 0.4 seconds each)
NOT_YET = 25               # US stocks in a row without the newest day: the source doesn't have it yet
PAUSE = 0.3
SISTER = {".TW": ".TWO", ".KS": ".KQ", ".KQ": ".KS"}     # Taiwan and Korea each have two exchanges


class SlowDown(Exception):
    """The source asked us to stop for now."""


def fetch(symbol, span):
    """([{date, open, high, low, close, volume}], [(date, kind, value)], currency), finished days only."""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={span}&interval=1d&events=div%2Csplit"
    r = requests.get(url, headers=prices.HEADERS, timeout=20)
    if r.status_code in (429, 503):
        raise SlowDown(symbol)
    r.raise_for_status()
    return parse(r.json(), dt.datetime.now(ET))


def parse(js, now):
    res = js["chart"]["result"][0]
    if res["meta"].get("symbol") and res["meta"].get("exchangeName"):
        VENUE[res["meta"]["symbol"]] = res["meta"]["exchangeName"]
    tz = dt.timezone(dt.timedelta(seconds=res["meta"].get("gmtoffset", 0)))
    day = lambda ts: dt.datetime.fromtimestamp(ts, tz).date().isoformat()
    # Today's row keeps changing until trading is over (6pm Eastern to be safe).
    last = now.date() if now.hour >= 18 else now.date() - dt.timedelta(days=1)
    q = res["indicators"]["quote"][0]
    rows, seen = [], set()
    for i, ts in enumerate(res.get("timestamp") or []):
        d = day(ts)
        c = (q.get("close") or [])[i]
        if c is None or d > last.isoformat() or d in seen:
            continue
        seen.add(d)
        num = lambda k: None if (q.get(k) or [None] * (i + 1))[i] is None else q[k][i]
        rows.append({"date": d, "close": round(c, 4), "volume": num("volume"),
                     **{k: None if num(k) is None else round(num(k), 4) for k in ("open", "high", "low")}})
    late = session(res["meta"], last, {r["date"] for r in rows}, day)
    if late:
        rows.append(late)
    ev = res.get("events") or {}
    events = [(day(x["date"]), "dividend", round(x["amount"], 6)) for x in (ev.get("dividends") or {}).values()]
    events += [(day(x["date"]), "split", round(x["numerator"] / x["denominator"], 6))
               for x in (ev.get("splits") or {}).values() if x.get("denominator")]
    return rows, [e for e in events if e[0] <= last.isoformat()], res["meta"].get("currency", "")


def session(meta, last, have, day):
    """The newest finished US trading day from the answer's own summary, for when its daily row is blank.
    From 8pm Eastern the source blanks that row, and on Dec 23, 2026 it stayed blank until 8pm the next
    day. The summary keeps the final price, high, low and volume until the next open. If the daily row
    later says something else, Notes.close writes it down and total_returns uses the later number."""
    when, close = meta.get("regularMarketTime"), meta.get("regularMarketPrice")
    if not when or not close or meta.get("exchangeTimezoneName") != "America/New_York":
        return None
    d = day(when)
    if d in have or d > last.isoformat() or d < max(have, default="") or not common.is_trading_day(dt.date.fromisoformat(d)):
        return None
    hi, lo = meta.get("regularMarketDayHigh"), meta.get("regularMarketDayLow")
    if not hi or not lo or not lo * 0.999 <= close <= hi * 1.001:
        hi = lo = None
    return {"date": d, "close": round(close, 4), "volume": meta.get("regularMarketVolume"), "open": None,
            "high": None if hi is None else round(hi, 4), "low": None if lo is None else round(lo, 4)}


def _read(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _append(path, columns, rows):
    if not rows:
        return
    new = not os.path.exists(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        if new:
            w.writeheader()
        for r in rows:
            w.writerow({k: "" if r.get(k) is None else r.get(k, "") for k in columns})


class Notes:
    """Dividends, splits and changed closes: each written down once."""

    def __init__(self):
        self.events = {(r["date"], r["symbol"], r["kind"]) for r in _read(os.path.join(ROOT, "events.csv"))}
        self.changed = {(r["date"], r["symbol"]): r["later"] for r in _read(os.path.join(ROOT, "adjustments.csv"))}
        self.new_events, self.new_changes = [], []

    def event(self, symbol, events):
        for d, kind, v in events:
            if (d, symbol, kind) not in self.events:
                self.events.add((d, symbol, kind))
                self.new_events.append({"date": d, "symbol": symbol, "kind": kind, "value": v, "noticed": common.COLLECTED_AT})

    def close(self, symbol, d, saved, now):
        was = float(self.changed.get((d, symbol)) or saved)
        if was and abs(now / was - 1) > 0.002:
            self.changed[(d, symbol)] = now
            self.new_changes.append({"date": d, "symbol": symbol, "first": saved, "later": now, "noticed": common.COLLECTED_AT})

    def save(self):
        _append(os.path.join(ROOT, "events.csv"), EVENT_COLUMNS, sorted(self.new_events, key=lambda r: (r["date"], r["symbol"])))
        _append(os.path.join(ROOT, "adjustments.csv"), ["date", "symbol", "first", "later", "noticed"], self.new_changes)


def funds_and_gauges(notes):
    """Every tracked fund and gauge that doesn't have the newest finished day yet."""
    with open(os.path.join(common.ROOT, "funds.csv"), encoding="utf-8") as f:
        want = [r["ticker"] for r in csv.DictReader(f)]
    want = list(dict.fromkeys(["SPY"] + list(GAUGES) + want))
    have = defaultdict(dict)
    for p in sorted(glob.glob(os.path.join(ROOT, "etf", "*.csv"))):
        for r in _read(p):
            have[r["symbol"]][r["date"]] = float(r["close"])
    now = dt.datetime.now(ET)
    newest = now.date() if common.is_trading_day(now.date()) and now.hour >= 18 else common.previous_trading_day(now.date())
    add, missed = [], []
    for s in want:
        mine = have[s]
        if mine and max(mine) >= newest.isoformat():
            continue
        gap = (now.date() - dt.date.fromisoformat(max(mine))).days if mine else 999
        try:
            rows, events, _ = fetch(s, "2y" if gap > 85 else "3mo" if gap > 25 else "1mo")
        except SlowDown:
            missed.append(s + " (asked to slow down)")
            break
        except Exception as e:
            missed.append(f"{s} ({type(e).__name__})")
            continue
        for r in rows:
            if r["date"] in mine:
                notes.close(s, r["date"], mine[r["date"]], r["close"])
            elif not mine or r["date"] > min(mine):
                add.append(dict(r, symbol=s, collected_at=common.COLLECTED_AT))
        notes.event(s, events)
        time.sleep(PAUSE)
    by_year = defaultdict(list)
    for r in sorted(add, key=lambda r: (r["date"], r["symbol"])):
        by_year[r["date"][:4]].append(r)
    for y, rows in by_year.items():
        _append(os.path.join(ROOT, "etf", y + ".csv"), ETF_COLUMNS, rows)
    print(f"funds and gauges: {len(want)} wanted, {len(add)} rows added, missed: {missed}")


def stock_list():
    """symbol -> (stock ID, {day: price a fund's own file gave}) for every stock in any fund's last 10 files."""
    out, listed, official = {}, prices.exchanges(), prices.listings()
    # Stocks whose price symbol can't be spelled from their ticker (data/labels/price_symbols.csv: India,
    # Nordic share classes, Shenzhen ...). Found on Dec 27, 2026 by checking the symbol's prices against the funds' own.
    named = {r["id"]: r["symbol"] for r in _read(os.path.join(common.DATA, "labels", "price_symbols.csv"))}
    for folder in glob.glob(os.path.join(common.DATA, "holdings", "*")):
        for p in sorted(glob.glob(os.path.join(folder, "*.csv")))[-10:]:
            for r in _read(p):
                if r["line_type"] == "stock" and not r["security_id"].startswith(("PRIVATE:", "UNMATCHED:")):
                    t, on = r["ticker"], listed.get(r["security_id"], {"US"})
                    num = t.split(" ")[0]
                    if num.isdigit() and "US" not in on:      # a number is an Asian stock, never a German ticker
                        on = on - {"GR", "GY"}
                        t = num if t.endswith((" GR", " GY")) else t
                    if t and " " not in t:                          # a stock with no exchange given
                        t = prices.with_exchange(t, official.get(r["security_id"]))
                    s = named.get(r["security_id"]) or prices.yahoo_symbol(t)
                    if s:
                        px = out.setdefault(s, (r["security_id"], {}))[1]
                        if r["price_usd"]:
                            px[r["as_of"]] = float(r["price_usd"])
    return out


def picks():
    """Symbols of stocks the combos pretend to own: these get fresh prices on every run."""
    return {r["symbol"] for r in _read(os.path.join(common.DATA, "paper", "combos.csv"))
            if r.get("kind") == "stock" and r["symbol"] and (dt.date.today() - dt.date.fromisoformat(r["date"])).days < 60}


def keep_topics(ids, saved):
    """Adds the stocks of the 100 topics and of the pretend accounts that no fund holds anymore but that had
    prices until lately, so a topic's score and a pretend trade don't lose a stock halfway.
    saved: symbol -> stock ID, from the saved prices."""
    want = {s for r in _read(os.path.join(common.DATA, "labels", "topics.csv")) for s in r["main"].split()}
    want |= {s for n in ("trends.csv", "niches.csv", "teams.csv", "pair.csv", "trio.csv", "k7.csv", "k7_continued.csv", "k8.csv", "k8_continued.csv") for r in _read(os.path.join(common.DATA, "paper", n)) for s in r["stocks"].split()}
    want |= {s for n in ("k7.csv", "k7_continued.csv") for r in _read(os.path.join(common.DATA, "paper", n)) for s in r["safe"].split()} | {r["stock"] for r in _read(os.path.join(common.DATA, "labels", "k7_continue.csv"))} | {r["ticker"] for r in _read(os.path.join(common.DATA, "paper", "k7_jumps.csv"))}
    for s in want & set(saved) - set(ids):
        ids[s] = (saved[s], {})
    # The companies among the 1,000 biggest that no fund we track owns: K7 may buy them too (collector/k7.py).
    for r in _read(os.path.join(common.DATA, "labels", "k7_more.csv")):
        if r["ticker"] not in ids:
            ids[r["ticker"]] = (saved.get(r["ticker"], "K7:" + r["ticker"]), {r["price_day"]: float(r["price"])} if r["price"] else {})
    return ids


def right_company(rows, currency, known):
    """A bare ticker can belong to a different company on a US exchange. If the fetched price is
    far from the one in the funds' own files on the same day, it's the wrong company."""
    pairs = [(r["close"], known[r["date"]]) for r in rows if known.get(r["date"])]
    return currency != "USD" or not pairs or any(0.8 < a / b < 1.25 for a, b in pairs)


def stocks(notes, seconds=STOCK_SECONDS):
    path = os.path.join(ROOT, "stocks_state.csv")
    state = {r["symbol"]: r for r in _read(path)}
    ids = stock_list()
    today = dt.datetime.now(ET).date()
    first = picks()
    now = dt.datetime.now(ET)
    newest = (today if common.is_trading_day(today) and now.hour >= 18 else common.previous_trading_day(today)).isoformat()
    have, latest, saved = {}, {}, {}
    for p in sorted(glob.glob(os.path.join(ROOT, "stocks", "*.csv")))[-3:]:
        for r in _read(p):
            have[(r["symbol"], r["date"])] = float(r["close"])
            latest[r["symbol"]] = max(r["date"], latest.get(r["symbol"], ""))
            saved[r["symbol"]] = r["id"]
    ids = keep_topics(ids, saved)
    home = lambda s: "." not in s and state.get(s, {}).get("status") == "ok"
    # One that can't be found is tried again after a month, or every day while it had a price lately
    # (the source sometimes loses a stock for a day).
    lately = (today - dt.timedelta(days=21)).isoformat()
    wait = lambda s: STOCK_EVERY if state[s]["status"] == "ok" else 1 if latest.get(s, "") > lately else 30
    due = lambda s: latest.get(s, "") < newest if home(s) else s not in state or s in first and state[s]["status"] == "ok" or \
        (today - dt.date.fromisoformat(state[s]["fetched"])).days >= wait(s)
    todo = sorted((s for s in ids if due(s)), key=lambda s: (s not in first, not home(s), state.get(s, {}).get("fetched", ""), s))
    start, add, done, lost, later, without = time.time(), [], 0, 0, 0, 0
    before = common.previous_trading_day(dt.date.fromisoformat(newest)).isoformat()
    for s in todo:
        if time.time() - start > seconds:
            break
        if without >= NOT_YET and home(s) and latest.get(s, "") >= before:
            continue
        try:
            try:
                rows, events, cur = fetch(s, "1mo")
            except requests.HTTPError as e:
                if e.response is not None and e.response.status_code >= 500:
                    raise
                end = next((x for x in SISTER if s.endswith(x)), None)
                if not end:
                    raise
                rows, events, cur = fetch(s[:-len(end)] + SISTER[end], "1mo")
            if not right_company(rows, cur, ids[s][1]):
                raise LookupError
            for r in rows:
                if (s, r["date"]) in have:
                    notes.close(s, r["date"], have[(s, r["date"])], r["close"])
                else:
                    add.append(dict(r, symbol=s, id=ids[s][0], currency=cur))
            if home(s) and rows:
                without = 0 if rows[-1]["date"] >= newest else without + 1 if without < NOT_YET else without
            notes.event(s, events)
            state[s] = {"symbol": s, "fetched": today.isoformat(), "status": "ok", "exchange": VENUE.get(s) or state.get(s, {}).get("exchange", "")}
            done += 1
        except SlowDown:
            print("stocks: asked to slow down, stopping for this run")
            break
        except (requests.ConnectionError, requests.Timeout):
            later += 1                       # a hiccup, not a missing stock: still due on the next run
        except Exception as e:
            if isinstance(e, requests.HTTPError) and e.response is not None and e.response.status_code >= 500:
                later += 1
                continue
            state[s] = {"symbol": s, "fetched": today.isoformat(), "exchange": state.get(s, {}).get("exchange", ""),
                        "status": "different company" if isinstance(e, LookupError) and not isinstance(e, (KeyError, IndexError))
                        else type(e).__name__}
            lost += 1
        time.sleep(PAUSE)
    by_month = defaultdict(list)
    for r in sorted(add, key=lambda r: (r["date"], r["symbol"])):
        by_month[r["date"][:7]].append(r)
    for m, rows in by_month.items():
        _append(os.path.join(ROOT, "stocks", m + ".csv"), STOCK_COLUMNS, rows)
    if without >= NOT_YET:
        print(f"stocks: the source doesn't have {newest} yet, left for the next run")
    os.makedirs(ROOT, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=STATE_COLUMNS)
        w.writeheader()
        w.writerows(state[s] for s in sorted(state))
    print(f"stocks: {len(ids)} held, {len(todo)} due, {done} fetched, {lost} not found, {later} to retry, {len(add)} rows added")


def symbols_by_id():
    """stock ID -> the symbol to use for its prices (one that was found, a US one if there is one)."""
    ok = {r["symbol"]: r["status"] == "ok" for r in _read(os.path.join(ROOT, "stocks_state.csv"))}
    out = {}
    for s, (k, _) in stock_list().items():
        rank = (not ok.get(s, True), s not in ok, "." in s, s)
        if k not in out or rank < out[k][0]:
            out[k] = (rank, s)
    return {k: v[1] for k, v in out.items()}


def old_scales():
    """symbol -> [(first day, last day, times)]: closes saved for those days have to be divided by `times`.
    Either they are from before a split, or the source later corrected that one day. A split is known for sure from data/market/adjustments.csv: after a split the source
    changes every earlier close by exactly that much. (A close the source had already adjusted when it
    was first saved has no such change, so it is left alone.)"""
    value, steps, splits = {}, defaultdict(list), defaultdict(list)
    for r in _read(os.path.join(ROOT, "adjustments.csv")):
        k, now = (r["date"], r["symbol"]), float(r["later"])
        was = value.get(k, float(r["first"]))
        value[k] = now
        if was and now:
            steps[r["symbol"]].append((r["date"], was / now, r["noticed"][:10]))
    out = defaultdict(list)
    for r in _read(os.path.join(ROOT, "events.csv")):
        if r["kind"] == "split" and float(r["value"]) > 0:
            k = float(r["value"])
            splits[r["symbol"]].append((r["date"], k))
            old = [d for d, x, seen in steps[r["symbol"]] if d < r["date"] <= seen and abs(x / k - 1) < 0.02]
            if old:
                out[r["symbol"]].append(("", max(old), k))
    for s, changes in steps.items():
        left = [c for c in changes if not any(c[0] < when <= c[2] and abs(c[1] / k - 1) < 0.02 for when, k in splits[s])]
        for seen in sorted({c[2] for c in left}):
            now = [c for c in left if c[2] == seen]
            times = sorted(c[1] for c in now)[len(now) // 2]
            if len(now) >= 3 and abs(times - 1) > 0.15 and all(abs(c[1] / times - 1) < 0.02 for c in now):
                # Many days changed by the same amount at once: a split whose notice isn't in yet. It
                # counts for every earlier day too, or the first changed day would look like a huge jump.
                out[s].append(("", max(c[0] for c in now), times))
            else:
                out[s] += [(d, d, x) for d, x, _ in now]
    return out


def splits_by_id(recs=()):
    """stock ID -> [(day, times)]: every split known. For stocks the price source doesn't have, the ones
    seen in the funds' own share counts (recs: site_data's fund-day comparisons)."""
    seen = defaultdict(list)
    for r in _read(os.path.join(ROOT, "events.csv")):
        if r["kind"] == "split" and float(r["value"]) > 0:
            seen[r["symbol"]].append((r["date"], float(r["value"])))
    out = {k: seen[s] for k, s in symbols_by_id().items() if s in seen}
    own = defaultdict(dict)
    for c in recs:
        for x in c.get("splits") or []:
            r = x["ratio"]
            own[x["id"]].setdefault(c["date"], round(r) if r > 1.8 else 1 / round(1 / r) if r < 0.55 else r)
    for k, by in own.items():
        out.setdefault(k, sorted(by.items()))
    return out


def before_splits(splits, k, d):
    """What stock k's price on day d (as it was that day) has to be divided by to be on today's scale."""
    by = 1.0
    for day, times in splits.get(k, ()):
        if d < day:
            by *= times
    return by


def scale(scales, symbol, d):
    """What a price saved for day d has to be divided by to be on today's scale."""
    by = 1.0
    for a, b, times in scales.get(symbol, ()):
        if a <= d <= b:
            by *= times
    return by


def total_returns(symbols, kind="etf"):
    """symbol -> {date: value of $1 with dividends put back in}. Splits are taken out, whether or
    not the source had already adjusted the saved closes for them."""
    closes, scales = defaultdict(dict), old_scales()
    for p in sorted(glob.glob(os.path.join(ROOT, kind, "*.csv"))) if symbols else []:
        for r in _read(p):
            if r["symbol"] in symbols and float(r["close"]) > 0:
                closes[r["symbol"]][r["date"]] = float(r["close"]) / scale(scales, r["symbol"], r["date"])
    div = defaultdict(float)
    for r in _read(os.path.join(ROOT, "events.csv")):
        if r["kind"] == "dividend":
            div[(r["symbol"], r["date"])] += float(r["value"]) / scale(scales, r["symbol"], r["date"])
    out = {}
    for s, by in closes.items():
        level, prev, out[s] = 1.0, None, {}
        for d in sorted(by):
            if prev:
                level *= (by[d] + div[(s, d)]) / prev
            out[s][d], prev = level, by[d]
    return out


def carry_stopped(tr, days, after=10):
    """A stock that was bought out or delisted stops having prices. Once it has had none for `after`
    trading days its last price is kept for the days that follow, so a pretend trade in it still
    finishes (dropping it instead would hide the losers that went away)."""
    for s, by in tr.items():
        if by and len(days) > after and max(by) < days[-after]:
            end = max(by)
            by.update({d: by[end] for d in days if d > end})
    return tr


def main():
    notes = Notes()
    try:
        funds_and_gauges(notes)
        stocks(notes)
    finally:
        notes.save()


if __name__ == "__main__":
    main()
