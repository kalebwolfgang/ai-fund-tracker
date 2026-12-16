"""Shared tools used by every company reader.

No AI here: just downloading public files, reading them, and saving them.
"""

import csv
import datetime as dt
import os
import time

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    ),
    "Accept": "*/*",
}

# The standard columns every reader turns its company's data into.
HOLDING_COLUMNS = [
    "fund",          # the ETF ticker, e.g. CHAT
    "as_of",         # holdings date, YYYY-MM-DD
    "ticker",        # the stock's ticker (may be blank for cash or private shares)
    "name",          # the stock's name
    "identifier",    # CUSIP, ISIN, FIGI or similar, whatever the company gives
    "shares",        # number of shares held
    "market_value",  # dollar value held
    "weight",        # percent of the fund, e.g. 5.25 means 5.25%
]

STATS_COLUMNS = [
    "fund",
    "as_of",
    "shares_outstanding",
    "net_assets",
    "nav",
    "shares_method",  # "reported" or how it was estimated
    "source",
]


def get(url, tries=3, **kwargs):
    """Download a page or file, retrying a couple of times if it fails."""
    last = None
    for attempt in range(tries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=60, **kwargs)
            return r
        except requests.RequestException as e:
            last = e
            time.sleep(3 * (attempt + 1))
    raise last


def to_number(text):
    """Turn text like '1,234.50', '$5.2', '12.3%' or '-' into a number (or None)."""
    if text is None:
        return None
    s = str(text).strip().replace(",", "").replace("$", "").replace("%", "")
    if s in ("", "-", "--", "N/A", "n/a"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def parse_date(text, formats):
    """Try several date formats and return YYYY-MM-DD."""
    s = str(text).strip()
    for f in formats:
        try:
            return dt.datetime.strptime(s, f).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"Unrecognized date: {text!r}")


def today_eastern():
    """Today's date in New York time (close enough without a timezone library)."""
    utc_now = dt.datetime.utcnow()
    # Eastern is UTC-5 in winter, UTC-4 in summer. Using -5 is safe for picking
    # "today": at worst it is an hour early, never a day off at our run times.
    return (utc_now - dt.timedelta(hours=5)).date()


def save_raw(company, as_of, filename, content):
    """Keep an exact copy of the downloaded file, so nothing is ever lost."""
    folder = os.path.join(DATA, "raw", company, as_of)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    mode = "wb" if isinstance(content, (bytes, bytearray)) else "w"
    with open(path, mode, **({} if mode == "wb" else {"encoding": "utf-8"})) as f:
        f.write(content)
    return path


def holdings_path(fund, as_of):
    return os.path.join(DATA, "holdings", fund, f"{as_of}.csv")


def already_saved(fund, as_of):
    return os.path.exists(holdings_path(fund, as_of))


def save_holdings(fund, as_of, rows):
    """Save one fund's holdings for one date in the standard format.

    Returns False (and saves nothing) if that date is already saved.
    """
    path = holdings_path(fund, as_of)
    if os.path.exists(path):
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HOLDING_COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in HOLDING_COLUMNS})
    return True


def save_stats(stats):
    """Add one row per fund per date to data/fund_stats.csv (no duplicates)."""
    path = os.path.join(DATA, "fund_stats.csv")
    existing = set()
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                existing.add((r["fund"], r["as_of"]))
    new_rows = [s for s in stats if (s["fund"], s["as_of"]) not in existing]
    if not new_rows:
        return 0
    write_header = not os.path.exists(path)
    os.makedirs(DATA, exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=STATS_COLUMNS)
        if write_header:
            w.writeheader()
        for s in new_rows:
            w.writerow({k: s.get(k, "") for k in STATS_COLUMNS})
    return len(new_rows)


def funds_for(company):
    """The approved tickers for one company, from funds.csv."""
    with open(os.path.join(ROOT, "funds.csv"), newline="", encoding="utf-8") as f:
        return [r["ticker"] for r in csv.DictReader(f) if r["company"] == company]
