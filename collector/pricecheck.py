"""Two sources for every price (Kaleb, Dec 30, 2026). Plain Python, no AI.

Yahoo is our price source. The fund companies' own files give a price too (what a holding is worth / shares), from many companies that don't know of each other. Every day the two are compared for every US stock that at least two fund companies own.

  data/status/price_differences.csv   date, ticker, the price from Yahoo, the middle price in the fund files, how many fund companies, how far apart, and what it means:
      wrong day     Yahoo's price is the one of the day before or after
      split         apart by a split (2, 3, 10 times ...): one of the two is a day late with it
      different     none of those
  data/status/price_check.json        the newest day, how many stocks were compared, how many fit
A stock in the list of the last 5 trading days isn't bought until the two agree again (collector/pickcheck.py). More than 1 in 50 apart = the run turns red.
"""
import csv
import datetime as dt
import json
import os
import statistics
from collections import defaultdict

from collector import common, daycheck, market

OUT = os.path.join(common.DATA, "status", "price_differences.csv")
STATE = os.path.join(common.DATA, "status", "price_check.json")
COLUMNS = ["date", "ticker", "yahoo", "funds", "companies", "apart_pct", "what"]
APART = .005                                    # half a percent: funds round, and some take the price of a minute later
AGREE = .001                                    # the fund companies have to agree with each other first
SPLITS = [2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 40, 50, 1.5, 1.25, 4 / 3]
DAYS = 5


def yahoo(since):
    import glob
    out = defaultdict(dict)
    for p in sorted(glob.glob(os.path.join(market.ROOT, "stocks", "*.csv"))):
        if os.path.basename(p)[:7] >= since[:7]:
            for r in market._read(p):
                if r["currency"] == "USD" and "." not in r["symbol"] and r["close"]:
                    out[r["symbol"].replace("-", "").replace("/", "")][r["date"]] = float(r["close"])
    return out


def funds(day):
    """{ticker: [price of each fund company]}. A company whose file is of another day is left out."""
    out = defaultdict(list)
    for company, prices in daycheck._saved(day).items():
        same, n = daycheck.fit(company, prices, day)
        if n < daycheck.ENOUGH or same >= daycheck.FITS:
            for t, p in prices.items():
                out[t.replace(".", "").replace("-", "").replace("/", "")].append(p)
    return out


def look(day, y):
    """(rows that are apart, how many were compared)"""
    rows, n = [], 0
    for t, ps in funds(day).items():
        mine = y.get(t, {})
        if len(ps) < 2 or day not in mine:
            continue
        mid = statistics.median(ps)
        if sum(abs(p / mid - 1) < AGREE for p in ps) < max(2, .6 * len(ps)):
            continue                             # the funds don't agree among themselves
        n += 1
        a = mine[day]
        gap = a / mid - 1
        if abs(gap) <= APART:
            continue
        near = [d for d in sorted(mine) if d != day and abs((dt.date.fromisoformat(d) - dt.date.fromisoformat(day)).days) <= 5 and abs(mine[d] / mid - 1) < AGREE]
        k = max(a / mid, mid / a)
        rows.append({"date": day, "ticker": t, "yahoo": round(a, 4), "funds": round(mid, 4), "companies": len(ps), "apart_pct": round(gap * 100, 2),
                     "what": "split" if any(abs(k / z - 1) < .02 for z in SPLITS) else "wrong day" if near else "different"})
    return rows, n


def main(days=DAYS):
    y = yahoo((dt.date.today() - dt.timedelta(40)).isoformat())
    all_ = sorted({d for v in y.values() for d in v})[-days:]
    old, new, said = [r for r in market._read(OUT) if r["date"] not in all_], [], {}
    for d in all_:
        rows, n = look(d, y)
        new += rows
        said[d] = {"compared": n, "apart": len(rows)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLUMNS)
        w.writeheader()
        w.writerows(old + sorted(new, key=lambda r: (r["date"], r["ticker"])))
    with open(STATE, "w") as f:
        json.dump({"ran": common.COLLECTED_AT, "days": said}, f, indent=1)
    print("prices against the fund files:", said)


def trouble():
    """For the alarm: too many prices apart on the newest day that was compared."""
    try:
        with open(STATE) as f:
            days = json.load(f)["days"]
    except (OSError, ValueError, KeyError):
        return []
    return [f"{v['apart']} of {v['compared']} prices of {d} are not the ones in the fund files (data/status/price_differences.csv)" for d, v in days.items() if v["compared"] >= 300 and v["apart"] > .02 * v["compared"]]


if __name__ == "__main__":
    main()
