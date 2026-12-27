"""Two years of daily prices for every US stock the funds hold, in one packed file, for testing ideas.

Run by hand only:  python -m collector.price_history     (GitHub: Actions > Price history > Run workflow)

  data/market/history/us_stocks_2y.csv.xz    date, symbol, open, high, low, close, volume, dividend

"python -m collector.price_history more" gets only the stocks that came later (466 on Dec 27, 2026, when banks,
stores, utilities and so on were added) into us_stocks_2y_more.csv.xz. The first file is never changed, because
the first pretend account's scores rest on it.

Prices are the source's own (Yahoo Finance), already adjusted for splits; dividends are separate. The
daily files in data/market/stocks/ go on as before: this only fills in the time before them.
WATCH OUT when testing: these are the stocks funds own NOW, so past winners are over-represented and
companies that failed or were bought are missing. Compare with the average of all these stocks, not
only with SPY. Plain Python, no AI.
"""
import csv
import lzma
import os
import sys
import time

from collector import market

OUT = os.path.join(market.ROOT, "history", "us_stocks_2y.csv.xz")
MORE = os.path.join(market.ROOT, "history", "us_stocks_2y_more.csv.xz")
COLUMNS = ["date", "symbol", "open", "high", "low", "close", "volume", "dividend"]
SECONDS = 50 * 60


def saved(path):
    """The symbols in one of the files."""
    if not os.path.exists(path):
        return set()
    with lzma.open(path, "rt", newline="", encoding="utf-8") as f:
        return {r["symbol"] for r in csv.DictReader(f)}


def main(out=OUT):
    state = {r["symbol"]: r["status"] for r in market._read(os.path.join(market.ROOT, "stocks_state.csv"))}
    ids = market.stock_list()
    want = sorted(s for s in ids if "." not in s and state.get(s) == "ok")
    if out == MORE:
        first = saved(OUT)
        want = [s for s in want if s not in first]
    print(f"price history: {len(want)} US stocks")
    start, rows, missed, waits = time.time(), [], [], 0
    for s in want:
        if time.time() - start > SECONDS:
            missed.append(s)
            continue
        for attempt in range(4):
            try:
                got, events, currency = market.fetch(s, "2y")
                if currency == "USD" and market.right_company(got, currency, ids[s][1]):
                    paid = {d: v for d, kind, v in events if kind == "dividend"}
                    rows += [dict(r, symbol=s, dividend=paid.get(r["date"], "")) for r in got]
                else:
                    missed.append(s)
                break
            except market.SlowDown:
                waits += 1
                time.sleep(60)
            except Exception as e:
                if attempt == 3:
                    missed.append(s)
                    print(s, type(e).__name__)
                time.sleep(2)
        else:
            missed.append(s)
        time.sleep(market.PAUSE)
    done = len({r["symbol"] for r in rows})
    if done < 0.8 * len(want):
        raise SystemExit(f"only {done} of {len(want)} stocks came back; nothing saved")
    rows.sort(key=lambda r: (r["symbol"], r["date"]))          # one stock after another packs smallest
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with lzma.open(out, "wt", newline="", encoding="utf-8", preset=9 | lzma.PRESET_EXTREME) as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: "" if r.get(k) is None else r.get(k) for k in COLUMNS})
    print(f"saved {done} stocks, {len(rows)} rows, {os.path.getsize(out) / 1e6:.1f} MB; waited {waits} times; missed {len(missed)}: {missed[:40]}")


if __name__ == "__main__":
    main(MORE if sys.argv[1:] == ["more"] else OUT)
