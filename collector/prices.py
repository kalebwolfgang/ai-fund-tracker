"""Daily closing prices for every fund in funds.csv plus SPY and QQQ, for the
website's performance charts (fund vs SPY and QQQ).

Run with:  python -m collector.prices      (part of the daily run)

Plain downloads, no AI. Sources, tried in order for each ticker:
  1. Stooq's free daily price file (https://stooq.com/q/d/l/?s=spy.us&i=d)
  2. Nasdaq's public price history (https://api.nasdaq.com/api/quote/SPY/historical)
Prices are market closing prices, not including dividends (price return).

Saves data/prices/{TICKER}.csv with columns date,close (oldest first). Each
run adds the new days; a ticker's full history is fetched the first time.
Writes data/status/prices.json with what worked.
"""

import csv
import io
import json
import os
import sys
import time
from datetime import date, timedelta

import requests

from collector import common

OUT = os.path.join(common.DATA, "prices")
STATUS = os.path.join(common.DATA, "status", "prices.json")
BENCHMARKS = ["SPY", "QQQ"]
START = "2023-01-01"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9"}


def from_stooq(ticker):
    r = requests.get("https://stooq.com/q/d/l/", params={"s": ticker.lower() + ".us", "i": "d"}, headers=UA, timeout=30)
    r.raise_for_status()
    text = r.text.strip()
    if not text.startswith("Date,"):
        raise ValueError("Stooq answered without prices: " + text[:80].replace("\n", " "))
    rows = []
    for row in csv.DictReader(io.StringIO(text)):
        if row.get("Close") not in (None, "", "N/D"):
            rows.append((row["Date"], round(float(row["Close"]), 4)))
    return rows


def from_nasdaq(ticker):
    url = f"https://api.nasdaq.com/api/quote/{ticker}/historical"
    params = {"assetclass": "etf", "fromdate": START, "todate": date.today().isoformat(), "limit": 9999}
    r = requests.get(url, params=params, headers=dict(UA, Origin="https://www.nasdaq.com", Referer="https://www.nasdaq.com/"), timeout=30)
    r.raise_for_status()
    data = (r.json().get("data") or {}).get("tradesTable") or {}
    rows = []
    for row in data.get("rows") or []:
        m, d, y = row["date"].split("/")
        rows.append((f"{y}-{m}-{d}", round(float(row["close"].replace("$", "").replace(",", "")), 4)))
    if not rows:
        raise ValueError("Nasdaq answered without prices")
    return sorted(rows)


SOURCES = [("stooq", from_stooq), ("nasdaq", from_nasdaq)]


def load(ticker):
    path = os.path.join(OUT, ticker + ".csv")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return {r["date"]: float(r["close"]) for r in csv.DictReader(f)}


def save(ticker, prices):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, ticker + ".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "close"])
        for d in sorted(prices):
            w.writerow([d, prices[d]])


def run(tickers=None):
    if tickers is None:
        with open(os.path.join(common.ROOT, "funds.csv"), encoding="utf-8") as f:
            tickers = BENCHMARKS + [r["ticker"] for r in csv.DictReader(f)]
    report = {"ran_at": common.COLLECTED_AT, "tickers": {}}
    preferred = None
    for t in tickers:
        old = load(t)
        result = None
        errors = []
        order = SOURCES if preferred is None else sorted(SOURCES, key=lambda s: s[0] != preferred)
        for name, fetch in order:
            try:
                rows = fetch(t)
                rows = [(d, c) for d, c in rows if d >= START]
                result = (name, rows)
                preferred = name
                break
            except Exception as e:          # try the next source
                errors.append(f"{name}: {type(e).__name__}: {str(e)[:120]}")
            time.sleep(0.5)
        if result is None:
            report["tickers"][t] = "FAILED: " + " | ".join(errors)
            continue
        name, rows = result
        new = dict(old)
        new.update(dict(rows))
        save(t, new)
        report["tickers"][t] = f"{name}: {len(new)} days, latest {max(new) if new else '-'}, {len(new) - len(old)} new"
        time.sleep(0.3)
    failed = [t for t, v in report["tickers"].items() if v.startswith("FAILED")]
    report["ok"] = len(failed) < len(report["tickers"])
    report["failed"] = failed
    os.makedirs(os.path.dirname(STATUS), exist_ok=True)
    with open(STATUS, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps({k: v for k, v in report.items() if k != "tickers"}))
    print("\n".join(f"{t}: {v}" for t, v in list(report["tickers"].items())[:6]))
    return report


if __name__ == "__main__":
    run(sys.argv[1:] or None)
