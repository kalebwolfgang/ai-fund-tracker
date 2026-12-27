"""Outside daily closing prices for paper-trade stocks no fund holds anymore.

The funds' own files are the main price source, but once every tracked fund
sells a stock its price stops, so exit signals couldn't be scored. Every run,
this finds the stocks in the paper-trade log (data/paper/signals.csv) from the
last 60 days that no fund held in its latest file, and saves their daily closes
from Yahoo Finance's chart service (it answers GitHub; Stooq, Nasdaq, Google and
MarketWatch don't, see data/status/price_probe.json) to data/prices/outside.csv.

Prices are in the stock's own currency. Paper trading only uses them for a
trade when both ends of it can come from here, so currencies never mix.
Plain Python, no AI, no API key.
"""
import csv
import datetime as dt
import glob
import os
import time

import requests
from zoneinfo import ZoneInfo

from collector import common

PATH = os.path.join(common.DATA, "prices", "outside.csv")
COLUMNS = ["date", "id", "ticker", "symbol", "close", "currency"]
DAYS_BACK = 60
# Bloomberg-style exchange codes in the funds' files -> Yahoo symbol endings
SUFFIX = {"JP": ".T", "JT": ".T", "TT": ".TW", "GR": ".DE", "GY": ".DE", "HK": ".HK", "KS": ".KS", "KQ": ".KQ",
          "FP": ".PA", "NO": ".OL", "IT": ".TA", "IJ": ".JK", "LN": ".L", "CN": ".TO", "AU": ".AX", "IM": ".MI",
          "SW": ".SW", "SE": ".SW", "NA": ".AS", "SS": ".ST", "DC": ".CO", "FH": ".HE", "SM": ".MC", "BB": ".BR",
          "AV": ".VI", "ID": ".IR", "PL": ".LS", "SP": ".SI", "MK": ".KL", "TB": ".BK", "IN": ".NS", "IS": ".NS",
          "C1": ".SS", "CH": ".SS", "CG": ".SS", "CS": ".SZ", "NZ": ".NZ", "BZ": ".SA", "MM": ".MX", "PW": ".WA"}
US = {"US", "UQ", "UN", "UW", "UA", "UR", "UP", "UF", "UV"}
ET = ZoneInfo("America/New_York")
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/131.0.0.0 Safari/537.36"}


def yahoo_symbol(ticker):
    t = (ticker or "").strip().upper()
    if not t:
        return None
    parts = t.split()
    if len(parts) == 2 and (parts[1] in SUFFIX or parts[1] in US):
        base, ex = parts
        if ex in US:
            return base.replace("/", "-").replace(".", "-")
        end = SUFFIX[ex]
        base = base.rstrip(".")                              # "BP. LN" is BP.L
        if ex == "CN" and base.endswith("-U"):
            base += "N"                                      # Canadian trusts: "REI-U CN" is REI-UN.TO
        if end == ".HK":
            base = base.zfill(4)                             # Hong Kong numbers have at least 4 digits
        if end in (".SS", ".SZ") and base.isdigit():
            end = ".SS" if base[0] in "69" else ".SZ"        # Shanghai starts with 6, Shenzhen with 0, 2 or 3
        return base + end
    if len(parts) == 1 and parts[0].replace("/", "").replace(".", "").isalpha():
        return parts[0].replace("/", "-").replace(".", "-")
    return None


def exchanges():
    """stock ID -> the exchange codes it trades on ({'US'}, {'JP'} ...), from data/securities.csv."""
    out = {}
    path = os.path.join(common.DATA, "securities.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                code = (r["exch_code"] or "").split(" ")[0]
                if code:
                    out.setdefault(r["security_id"], set()).add(code)
    return out


def listings():
    """stock ID -> its official (ticker, exchange) pairs, from data/securities.csv."""
    out = {}
    path = os.path.join(common.DATA, "securities.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                code = (r["exch_code"] or "").split(" ")[0]
                if code and r["ticker"]:
                    out.setdefault(r["security_id"], set()).add((r["ticker"].upper(), code))
    return out


def with_exchange(ticker, pairs):
    """A ticker a fund gives without its exchange, with the exchange it belongs to. The same letters can be
    another company's in the US: Capital Group writes AIR for Airbus (AIR in Paris, EADSF in the US), and AIR
    here is AAR Corp. "" when it is a foreign ticker on an exchange without prices.
    pairs: the stock's official (ticker, exchange) pairs."""
    t = (ticker or "").strip().upper()
    if not t or " " in t or not pairs:
        return ticker
    plain = lambda x: x.replace("/", ".").replace("-", ".").rstrip(".")
    mine = {x for name, x in pairs if plain(name) == plain(t)}
    if not mine:                                         # spelled another way: go by where the company trades
        mine = {x for _, x in pairs}
    if mine & US:
        return ticker
    return next((f"{t} {x}" for x in sorted(mine) if x in SUFFIX), "")


CUTOFF = dt.timedelta(minutes=30)     # data in half an hour before the close leaves time to act: 3:30pm, 12:30pm on half days


def first_close(at, days, abroad=False):
    """The first of `days` whose market close could really have been traded, for data that came in
    at `at` (UTC text). Goes by when the tracker GOT the data, never the date on the holdings.
    Stocks abroad: Asia's day is already over in the US morning, so only a later date counts."""
    if not at or not at[:1].isdigit():
        return None
    t = dt.datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(ET)
    d0 = t.date().isoformat()
    same_day = not abroad and common.is_trading_day(t.date()) and t < common.closes_at(t.date()) - CUTOFF
    return next((d for d in days if d > d0 or (d == d0 and same_day)), None)


def watch_list():
    """Paper-trade stocks from the last 60 days that no fund held in its latest file."""
    ledger = os.path.join(common.DATA, "paper", "signals.csv")
    if not os.path.exists(ledger):
        return {}
    since = (dt.date.today() - dt.timedelta(days=DAYS_BACK)).isoformat()
    want = {}
    with open(ledger, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["kind"] == "stock" and r["date"] >= since:
                want[r["id"]] = r["ticker"]
    held = set()
    for fund_dir in glob.glob(os.path.join(common.DATA, "holdings", "*")):
        files = sorted(glob.glob(os.path.join(fund_dir, "*.csv")))
        if not files:
            continue
        with open(files[-1], encoding="utf-8") as f:
            held |= {r["security_id"] for r in csv.DictReader(f) if r["line_type"] == "stock"}
    return {k: t for k, t in want.items() if k not in held}


def fetch(symbol):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=3mo&interval=1d"
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    tz = dt.timezone(dt.timedelta(seconds=res["meta"].get("gmtoffset", 0)))
    cur = res["meta"].get("currency", "")
    out = []
    for ts, c in zip(res.get("timestamp") or [], res["indicators"]["quote"][0].get("close") or []):
        if c:
            out.append((dt.datetime.fromtimestamp(ts, tz).date().isoformat(), round(c, 4), cur))
    return out


def main():
    rows = {}
    if os.path.exists(PATH):
        with open(PATH, encoding="utf-8") as f:
            rows = {(r["date"], r["id"]): r for r in csv.DictReader(f)}
    wl = watch_list()
    got, missed = 0, []
    for sid, ticker in sorted(wl.items()):
        sym = yahoo_symbol(ticker)
        if not sym:
            missed.append(ticker or sid)
            continue
        try:
            for d, c, cur in fetch(sym):
                rows[(d, sid)] = {"date": d, "id": sid, "ticker": ticker, "symbol": sym, "close": c, "currency": cur}
            got += 1
        except Exception:
            missed.append(sym)
        time.sleep(0.5)
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(sorted(rows.values(), key=lambda r: (r["id"], r["date"])))
    print(f"outside prices: {len(wl)} stocks to watch, {got} fetched, missed: {missed}")


if __name__ == "__main__":
    main()
