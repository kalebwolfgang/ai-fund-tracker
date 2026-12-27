"""Shared tools used by every company reader.

No AI here: just downloading public files, reading them, and saving them in
the one standard format described in DATA_STANDARD.md.
"""

import csv
import datetime as dt
import os
import re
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

# ---------------------------------------------------------------------------
# Standard columns (see DATA_STANDARD.md)
# ---------------------------------------------------------------------------

HOLDING_COLUMNS = [
    "fund", "as_of", "as_of_label", "collected_at", "line_type",
    "security_id", "ticker", "name", "cusip", "isin", "sedol", "figi", "other_id",
    "shares", "market_value_usd", "weight_pct", "price_usd", "currency", "restricted",
]

STATS_COLUMNS = [
    "fund", "as_of", "as_of_label", "collected_at",
    "shares_outstanding", "net_assets_usd", "nav",
    "shares_method", "shares_margin", "source",
]

LINE_TYPES = {"stock", "fund", "cash", "money_market", "swap", "future", "option", "bond", "other"}

COLLECTED_AT = dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Downloading
# ---------------------------------------------------------------------------

RESPONSE_COLUMNS = ["first_seen", "url", "http_status", "bytes", "posted_at", "etag", "sha256"]
_SEEN = None


def note_response(url, r):
    """data/raw/responses.csv: one row each time a page or file changes, with the
    time the company's own server says it was posted (its Last-Modified header).
    That time can't be found out later. Never stops a download if it fails."""
    global _SEEN
    try:
        import hashlib
        path = os.path.join(DATA, "raw", "responses.csv")
        if _SEEN is None:
            _SEEN = {}
            if os.path.exists(path):
                with open(path, newline="", encoding="utf-8") as f:
                    for x in csv.DictReader(f):
                        _SEEN[x["url"]] = (x["http_status"], x["sha256"])
        digest = hashlib.sha256(r.content).hexdigest()
        if _SEEN.get(url) == (str(r.status_code), digest):
            return
        new = not os.path.exists(path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=RESPONSE_COLUMNS)
            if new:
                w.writeheader()
            w.writerow({"first_seen": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), "url": url,
                        "http_status": r.status_code, "bytes": len(r.content),
                        "posted_at": r.headers.get("Last-Modified", ""), "etag": r.headers.get("ETag", ""), "sha256": digest})
        _SEEN[url] = (str(r.status_code), digest)
    except Exception as e:
        print("response note skipped:", e)


def page_text(raw):
    """What a page says: the words and numbers a person sees, one per line, then any data the
    page carries inside its code (several companies put their numbers only there)."""
    import html as h
    data = re.findall(r'(?is)<script[^>]*(?:application/json|__NEXT_DATA__)[^>]*>(.*?)</script>', raw)
    data += re.findall(r"self\.__next_f\.push\((.*?)\)</script>", raw, re.S)
    data += [h.unescape(x) for x in re.findall(r'="([\[{]&quot;[^"]{200,}|[\[{]&#34;[^"]{200,})"', raw)]
    t = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>|<!--.*?-->", " ", raw)
    t = re.sub(r"(?i)<(br|/p|/div|/tr|/li|/h\d|/td|/th|/dd|/dt|/option)\b[^>]*>", "\n", t)
    t = h.unescape(re.sub(r"<[^>]+>", " ", t))
    lines = [x for x in (re.sub(r"\s+", " ", line).strip() for line in t.split("\n")) if x]
    return "\n".join(lines + ["[data inside the page]"] * bool(data) + data)


PAGE_COPIES = 2           # at most this many copies of one page a day (morning and evening)
_PAGES = None
_NEW_PAGES = []


def keep_page(url, r):
    """data/pages/{day}_{time}.jsonl.xz, one file per run: the full text of every fund page or data answer, when it changes.
    The readers only take the numbers used today. Everything else a page shows (price, premium,
    spread, fee, sector split, notices ...) is overwritten by the company the next day, so the
    whole text is kept for ideas nobody has had yet. Never stops a download if it fails."""
    global _PAGES
    try:
        import atexit
        import hashlib
        kind = r.headers.get("Content-Type", "").lower()
        if r.status_code != 200 or not ("html" in kind or "json" in kind):
            return
        text = page_text(r.text) if "html" in kind else r.text
        if len(text) < 200:
            return
        path = os.path.join(DATA, "pages", "seen.csv")
        if _PAGES is None:
            _PAGES = {}
            if os.path.exists(path):
                with open(path, newline="", encoding="utf-8") as f:
                    _PAGES = {x["url"]: (x["sha256"], x["day"], int(x["copies"])) for x in csv.DictReader(f)}
        digest, day = hashlib.sha256(text.encode("utf-8")).hexdigest(), COLLECTED_AT[:10]
        was = _PAGES.get(url, ("", "", 0))
        copies = was[2] if was[1] == day else 0
        if was[0] == digest or copies >= PAGE_COPIES:
            return
        if not _NEW_PAGES:
            atexit.register(save_pages)      # also saved if the run stops early
        _NEW_PAGES.append({"at": COLLECTED_AT, "url": url, "text": text})
        _PAGES[url] = (digest, day, copies + 1)
    except Exception as e:
        print("page text skipped:", e)


def save_pages():
    """Writes the pages this run kept, packed together: 2 to 3 times smaller than one at a time.
    Read them back with collector/archive.py."""
    if not _NEW_PAGES:
        return
    import json
    import lzma
    folder = os.path.join(DATA, "pages")
    os.makedirs(folder, exist_ok=True)
    name = f"{COLLECTED_AT[:10]}_{COLLECTED_AT[11:19].replace(':', '')}.jsonl.xz"
    with lzma.open(os.path.join(folder, name), "at", encoding="utf-8", newline="\n", preset=6 | lzma.PRESET_EXTREME) as f:
        for p in _NEW_PAGES:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    _NEW_PAGES.clear()
    with open(os.path.join(folder, "seen.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["url", "sha256", "day", "copies"])
        w.writerows([u, *v] for u, v in sorted(_PAGES.items()))


_PATIENCE = 240           # seconds one run may spend waiting for sites that ask us to slow down


def get(url, tries=3, **kwargs):
    """Download a page or file, retrying a couple of times if it fails."""
    global _PATIENCE
    last = None
    for attempt in range(tries):
        try:
            r = requests.get(url, headers=HEADERS, timeout=60, **kwargs)
            note_response(url, r)
            keep_page(url, r)
            if r.status_code in (429, 503) and attempt < tries - 1 and _PATIENCE > 0:
                # The site asked us to slow down: wait as long as it says (a minute at most), then try again.
                wait = to_number(r.headers.get("Retry-After")) or 20 * (attempt + 1)
                wait = min(max(wait, 5), 60)
                _PATIENCE -= wait
                time.sleep(wait)
                continue
            return r
        except requests.RequestException as e:
            last = e
            time.sleep(3 * (attempt + 1))
    raise last


# ---------------------------------------------------------------------------
# Numbers
# ---------------------------------------------------------------------------

def to_number(text):
    """Turn text like '1,234.50', '$5.2', '12.3%', '(4.1)' or '-' into a number (or None)."""
    if text is None or text == "":
        return None
    if isinstance(text, (int, float)):
        return float(text)
    s = str(text).strip().replace(",", "").replace("$", "").replace("%", "").strip()
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    if s in ("", "-", "--", "N/A", "n/a", "NA"):
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return -v if neg else v


def weight_to_pct(value, is_fraction):
    """Always store weights as percent: 5.25 means 5.25%."""
    v = to_number(value)
    if v is None:
        return None
    return round(v * 100, 6) if is_fraction else v


def price(market_value, shares):
    """Price is always calculated the same way: value / shares."""
    if market_value is None or not shares:
        return None
    return round(market_value / shares, 6)


# ---------------------------------------------------------------------------
# Trading days (weekends and NYSE holidays skipped)
# ---------------------------------------------------------------------------

def _easter(year):
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(year, month, day)


def _nth_weekday(year, month, weekday, n):
    d = dt.date(year, month, 1)
    d += dt.timedelta(days=(weekday - d.weekday()) % 7)
    return d + dt.timedelta(weeks=n - 1)


def _last_weekday(year, month, weekday):
    d = dt.date(year, month + 1, 1) - dt.timedelta(days=1) if month < 12 else dt.date(year, 12, 31)
    return d - dt.timedelta(days=(d.weekday() - weekday) % 7)


def _observed(d):
    if d.weekday() == 5:
        return d - dt.timedelta(days=1)
    if d.weekday() == 6:
        return d + dt.timedelta(days=1)
    return d


def nyse_holidays(year):
    days = {
        _observed(dt.date(year, 1, 1)),
        _nth_weekday(year, 1, 0, 3),     # Martin Luther King Jr. Day
        _nth_weekday(year, 2, 0, 3),     # Presidents Day
        _easter(year) - dt.timedelta(days=2),  # Good Friday
        _last_weekday(year, 5, 0),       # Memorial Day
        _observed(dt.date(year, 7, 4)),
        _nth_weekday(year, 9, 0, 1),     # Labor Day
        _nth_weekday(year, 11, 3, 4),    # Thanksgiving
        _observed(dt.date(year, 12, 25)),
    }
    if year >= 2022:
        days.add(_observed(dt.date(year, 6, 19)))    # Juneteenth, a market holiday since 2022
    # New Year's Day falling on a Saturday is not observed on the Friday before.
    days.discard(dt.date(year - 1, 12, 31))
    return days


def is_trading_day(d):
    return d.weekday() < 5 and d not in nyse_holidays(d.year)


def previous_trading_day(d):
    d -= dt.timedelta(days=1)
    while not is_trading_day(d):
        d -= dt.timedelta(days=1)
    return d


def market_day(d):
    """The trading day a holdings date stands for. A weekend or NYSE holiday
    label (Invesco dated Friday's holdings "Sunday, Dec 20") means the last
    trading day before it, since no trading happened in between."""
    return d if is_trading_day(d) else previous_trading_day(d)


def closes_at(d):
    """When New York trading ends that day: 4pm Eastern, or 1pm on the usual half days."""
    from zoneinfo import ZoneInfo
    half = (d.month, d.day) in ((12, 24), (7, 3)) or d == _nth_weekday(d.year, 11, 3, 4) + dt.timedelta(days=1)
    return dt.datetime.combine(d, dt.time(13 if half else 16), ZoneInfo("America/New_York"))


def settled_day(d, at=None):
    """The trading day a company's date can really stand for. A fund's end-of-day holdings
    can't exist before that day's trading is over, so a date whose close is still to come
    means the last finished trading day. (Invesco dated its Dec 23, 2026 holdings Dec 24 at
    8am on Dec 24.) Weekends and holidays go back to the trading day before, as in market_day."""
    at = at or dt.datetime.fromisoformat(COLLECTED_AT.replace("Z", "+00:00"))
    d = market_day(d)
    while at < closes_at(d):
        d = previous_trading_day(d)
    return d


def parse_date(text, formats):
    """Try several date formats and return a date."""
    s = str(text).strip()
    for f in formats:
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    raise ValueError(f"Unrecognized date: {text!r}")


def today_eastern():
    """Today's date in New York (winter and summer time)."""
    from zoneinfo import ZoneInfo
    return dt.datetime.now(ZoneInfo("America/New_York")).date()


# ---------------------------------------------------------------------------
# Stock IDs: sort whatever the company gives into the right column
# ---------------------------------------------------------------------------

def _cusip_ok(s):
    if not re.fullmatch(r"[0-9A-Z*@#]{8}[0-9]", s):
        return False
    total = 0
    for i, ch in enumerate(s[:8]):
        if ch.isdigit():
            v = int(ch)
        elif ch.isalpha():
            v = ord(ch) - 55
        else:
            v = {"*": 36, "@": 37, "#": 38}[ch]
        if i % 2:
            v *= 2
        total += v // 10 + v % 10
    return (10 - total % 10) % 10 == int(s[8])


def _sedol_ok(s):
    if not re.fullmatch(r"[0-9B-DF-HJ-NP-TV-Z]{6}[0-9]", s):
        return False
    weights = [1, 3, 1, 7, 3, 9]
    total = sum((int(c) if c.isdigit() else ord(c) - 55) * w for c, w in zip(s[:6], weights))
    return (10 - total % 10) % 10 == int(s[6])


def _isin_ok(s):
    if not re.fullmatch(r"[A-Z]{2}[0-9A-Z]{9}[0-9]", s):
        return False
    digits = "".join(str(int(c, 36)) for c in s[:11])
    total = 0
    for i, ch in enumerate(reversed(digits)):
        v = int(ch)
        if i % 2 == 0:
            v *= 2
        total += v // 10 + v % 10
    return (10 - total % 10) % 10 == int(s[11])


def sort_identifier(value):
    """Work out which kind of ID a value is, by its shape and check digit.

    Returns a dict like {"cusip": "..."} or {"other_id": "..."}.
    """
    s = (value or "").strip().upper()
    if not s or s in ("-", "--", "N/A"):
        return {}
    if re.fullmatch(r"BBG[0-9A-Z]{9}", s):
        return {"figi": s}
    if _isin_ok(s):
        return {"isin": s}
    if _cusip_ok(s):
        return {"cusip": s}
    if _sedol_ok(s):
        return {"sedol": s}
    return {"other_id": s}


# ---------------------------------------------------------------------------
# Line types
# ---------------------------------------------------------------------------

CURRENCY_NAMES = {
    "US DOLLAR": "USD", "U.S. DOLLAR": "USD", "EURO": "EUR", "CHINESE YUAN": "CNY",
    "CHINESE RENMINBI": "CNY", "YUAN RENMINBI": "CNY", "OFFSHORE CHINESE YUAN": "CNH",
    "SOUTH KOREA WON": "KRW", "SOUTH KOREAN WON": "KRW", "KOREAN WON": "KRW",
    "NEW TAIWAN DOLLAR": "TWD", "JAPANESE YEN": "JPY", "BRITISH POUND": "GBP",
    "POUND STERLING": "GBP", "GREAT BRITISH POUND": "GBP", "TAIWAN DOLLAR": "TWD", "HONG KONG DOLLAR": "HKD", "CANADIAN DOLLAR": "CAD",
    "AUSTRALIAN DOLLAR": "AUD", "SWISS FRANC": "CHF", "INDIAN RUPEE": "INR",
    "SWEDISH KRONA": "SEK", "DANISH KRONE": "DKK", "NORWEGIAN KRONE": "NOK",
    "SINGAPORE DOLLAR": "SGD", "ISRAELI SHEKEL": "ILS", "NEW ISRAELI SHEQEL": "ILS",
    "BRAZILIAN REAL": "BRL", "MEXICAN PESO": "MXN", "SOUTH AFRICAN RAND": "ZAR",
    "INDONESIAN RUPIAH": "IDR", "MALAYSIAN RINGGIT": "MYR", "THAI BAHT": "THB",
    "PHILIPPINE PESO": "PHP", "POLISH ZLOTY": "PLN", "NEW ZEALAND DOLLAR": "NZD",
    "CHINESE YUAN RENMINBI": "CNY", "RENMINBI": "CNY", "SWEDISH KRONE": "SEK", "SWEDISH KRONOR": "SEK",
    "UAE DIRHAM": "AED", "UNITED ARAB EMIRATES DIRHAM": "AED", "EGYPTIAN POUND": "EGP",
    "SAUDI RIYAL": "SAR", "QATARI RIYAL": "QAR", "KUWAITI DINAR": "KWD", "TURKISH LIRA": "TRY",
    "HUNGARIAN FORINT": "HUF", "CZECH KORUNA": "CZK", "CHILEAN PESO": "CLP", "COLOMBIAN PESO": "COP",
    "PERUVIAN SOL": "PEN", "VIETNAMESE DONG": "VND", "PAKISTAN RUPEE": "PKR", "NIGERIAN NAIRA": "NGN",
    "KENYAN SHILLING": "KES", "MOROCCAN DIRHAM": "MAD", "ROMANIAN LEU": "RON", "ICELANDIC KRONA": "ISK",
    "ARGENTINE PESO": "ARS", "BAHRAINI DINAR": "BHD", "OMANI RIAL": "OMR", "SOUTH AFRICA RAND": "ZAR",
    "NEW TAIWAN DOLLARS": "TWD", "KOREAN WON (SOUTH)": "KRW", "UNITED STATES DOLLAR": "USD", "US DOLLARS": "USD", "U.S. DOLLARS": "USD",
}


def currency_from_name(name):
    """If a line is just a currency balance (e.g. 'EURO'), return its code."""
    n = re.sub(r"\s+", " ", (name or "").upper()).strip()
    n = re.sub(r"^(CASH|CURRENCY)[: -]+", "", n)
    return CURRENCY_NAMES.get(n, "")


def guess_line_type(name="", security_type="", ticker="", money_market_flag=""):
    """Decide the line type from the words the company uses."""
    text = f"{name} {security_type} {ticker}".upper()
    if currency_from_name(name) or re.fullmatch(r"\s*CASH( & OTHER| AND OTHER)?\s*", (name or "").upper()):
        return "cash"
    if str(money_market_flag).strip().upper() in ("Y", "YES", "TRUE", "1"):
        return "money_market"
    if re.search(r"\bSWAP\b|\bTRS\b|\bSWP\b", text):     # SWP: Roundhill's short form (DRAM, Dec 18, 2026)
        return "swap"
    MONTH_YEAR = r"(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\s?\d{2}\b"
    if "FUTURE" in str(security_type).upper() or re.search(r"E-MINI|\bFUT\b|\bFUTURES?\b.*" + MONTH_YEAR, text):
        return "future"
    if ("OPTION" in str(security_type).upper() or re.search(r"\b(CALL|PUT)\b.*\d", text)
            or re.fullmatch(r"[A-Z./]{1,6}\s*\d{6}[CP]\d{8}", str(ticker or "").strip().upper())):     # "AAPL  270115C00350000"
        return "option"
    if re.search(r"MONEY MARKET|GOVT MM|GOVERNMENT MM|TREASURY OBLIG|GOVT OBLIG|GOVERNMENT OBLIG|OBLIGATIONS FUND|TREASURY PORTFOLIO|SECURITIES LENDING CASH|CASH CENTRAL FUND|CASH MANAGEMENT|LIQUIDITY FUND|\bMMF\b|INSTITUTIONAL CLASS", text):
        return "money_market"
    if re.search(r"\bCASH\b|CURRENCY|\bUS DOLLAR\b|\bUSD\b$|NET OTHER ASSETS|RECEIVABLE|PAYABLE", text):
        return "cash"
    if re.search(r"TREASURY BILL|T-BILL|TREASURY NOTE|TREASURY BOND|\bB \d\d/\d\d/\d\d|\bT \d", text):
        return "bond"
    if re.search(r"\bETF\b|EXCHANGE TRADED FUND", text):
        return "fund"
    return "stock"


# ---------------------------------------------------------------------------
# Building and saving standard rows
# ---------------------------------------------------------------------------

RESTRICTED_WORDS = re.compile(r"RESTRICTED|PRE-IPO|PRE IPO|RULE 144|LOCK-?UP|\bSPV\b|\bPP\b|PRIVATE PLACEMENT", re.I)


def is_restricted(name):
    """Shares the fund can't sell yet (pre-IPO, lockup, Rule 144) or holds
    through a special purpose vehicle. Marked so a lockup ending doesn't look
    like a sale and a purchase."""
    return bool(RESTRICTED_WORDS.search(name or ""))


def holding_row(fund, as_of, as_of_label, *, name, ticker="", ids=(), shares=None,
                market_value_usd=None, weight_pct=None, currency="", line_type=None,
                security_type="", money_market_flag=""):
    """Build one standard holdings line. `ids` is any list of raw ID values."""
    ticker = (ticker or "").strip()
    if re.fullmatch(r"\d{5,}D", ticker):
        # Bloomberg-style internal code (e.g. 1892140D), usually a private or
        # restricted holding: keep it as other_id, not as a ticker.
        ids = list(ids) + [ticker]
        ticker = ""
    row = {
        "fund": fund,
        "as_of": as_of.isoformat(),
        "as_of_label": str(as_of_label),
        "collected_at": COLLECTED_AT,
        "ticker": ticker,
        "name": (name or "").strip(),
        "shares": shares,
        "market_value_usd": market_value_usd,
        "weight_pct": weight_pct,
        "price_usd": price(market_value_usd, shares),
        "currency": (currency or "").strip() or currency_from_name(name),
        "restricted": "yes" if is_restricted(name) else "no",
    }
    for raw in ids:
        for k, v in sort_identifier(raw).items():
            row.setdefault(k, v)
    row["line_type"] = line_type or guess_line_type(name, security_type, ticker, money_market_flag)
    assert row["line_type"] in LINE_TYPES, row["line_type"]
    if row["line_type"] == "cash":
        # A currency balance's "shares" are units of that currency, so value / shares
        # would be an exchange rate, not a price.
        row["price_usd"] = None
    return row


MANIFEST_COLUMNS = ["collected_at", "company", "as_of", "file", "bytes", "sha256", "repeat_of"]


def _free_name(path):
    """X.csv -> X__v2.csv, X__v3.csv ... the first name not taken."""
    stem, ext = os.path.splitext(path)
    n = 2
    while os.path.exists(f"{stem}__v{n}{ext}"):
        n += 1
    return f"{stem}__v{n}{ext}"


def _saved_versions(path):
    stem, ext = os.path.splitext(path)
    n = 2
    while os.path.exists(path):
        yield path
        path, n = f"{stem}__v{n}{ext}", n + 1


def _last_hashes():
    """{(company, file): (as_of, sha256)} for the newest saved copy of each file."""
    path = os.path.join(DATA, "raw", "manifest.csv")
    out = {}
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                key = (r["company"], re.sub(r"\d", "", re.sub(r"__v\d+", "", r["file"])))
                if key not in out or r["as_of"] >= out[key][0]:
                    out[key] = (r["as_of"], r["sha256"])
    return out


_HASHES = None


def save_raw(company, as_of, filename, content):
    """Keep an exact copy of the downloaded file, so nothing is ever lost, and
    note it in data/raw/manifest.csv: when it was fetched, its size and its
    SHA-256 fingerprint. If the company posts a different file for a date already
    saved, the first copy stays and the new one is kept next to it (__v2, __v3 ...).
    A file identical to the last saved copy under a newer
    date is marked as a repeat (the company re-posted an old file)."""
    global _HASHES
    import hashlib
    as_of = market_day(as_of)          # filed like the holdings (see save_holdings)
    folder = os.path.join(DATA, "raw", company, as_of.isoformat())
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    data = content if isinstance(content, (bytes, bytearray)) else content.encode("utf-8")
    digest = hashlib.sha256(data).hexdigest()
    for old in _saved_versions(path):
        with open(old, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() == digest:
                return old                       # this exact version is already kept
    if os.path.exists(path):
        path = _free_name(path)
    with open(path, "wb") as f:
        f.write(data)
    if _HASHES is None:
        _HASHES = _last_hashes()
    key = (company, re.sub(r"\d", "", filename))     # dates in file names don't count
    prev = _HASHES.get(key)
    repeat = prev[0] if prev and prev[1] == digest and prev[0] != as_of.isoformat() else ""
    if prev and prev[0] == as_of.isoformat() and prev[1] == digest:
        return path                              # same file, same day: already noted
    mpath = os.path.join(DATA, "raw", "manifest.csv")
    new = not os.path.exists(mpath)
    with open(mpath, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MANIFEST_COLUMNS)
        if new:
            w.writeheader()
        w.writerow({"collected_at": COLLECTED_AT, "company": company, "as_of": as_of.isoformat(), "file": os.path.basename(path),
                    "bytes": len(data), "sha256": digest, "repeat_of": repeat})
    _HASHES[key] = (as_of.isoformat(), digest)
    return path


def holdings_path(fund, as_of):
    return os.path.join(DATA, "holdings", fund, f"{as_of.isoformat()}.csv")


class IncompleteFile(RuntimeError):
    """The company posted only a part of its list (or the same list twice)."""


def incomplete(fund, as_of, rows):
    """Why these lines can't be the fund's whole list, or "". A part of a list looks like dozens of sales,
    and the first copy of a day is kept for good, so it has to be refused before it is saved.
      - the percents have to add up to about 100 (97.6 to 104.2 in every file saved up to Dec 26, 2026),
      - lists start with the biggest stocks, so a missing end can weigh little: stocks gone, with the
        percents down by a point since the last file, means they weren't sold (the money would show elsewhere),
      - a fifth of the stocks can't leave in one day with next to nothing coming in."""
    given = [w for w in (to_number(r.get("weight_pct")) for r in rows) if w is not None]
    if not rows:
        return "no lines"
    whole = len(given) > len(rows) / 2
    if whole and not 90 <= sum(given) <= 115:
        return f"its percents add up to {sum(given):.1f}"
    folder = os.path.join(DATA, "holdings", fund)
    before = sorted(n for n in (os.listdir(folder) if os.path.isdir(folder) else []) if n[:10] < as_of.isoformat())
    if not before:
        return ""
    with open(os.path.join(folder, before[-1]), newline="", encoding="utf-8") as f:
        old = list(csv.DictReader(f))
    was, now = ({str(r.get("name") or "").strip().upper() for r in x if r.get("line_type") == "stock"} for x in (old, rows))
    gone, came = len(was - now), len(now - was)
    fewer = gone - came
    if whole and fewer > 0:
        fell = sum(to_number(r.get("weight_pct")) or 0 for r in old) - sum(given)
        if fell > (1 if fewer >= max(3, 0.05 * len(was)) else 2.5):
            return f"{fewer} fewer stocks than {before[-1][:10]}, and the percents fell by {fell:.1f}"
    if len(was) >= 10 and fewer > 0.2 * len(was) and came < 0.1 * gone:
        return f"{gone} of {len(was)} stocks gone since {before[-1][:10]}, {came} new"
    return ""


def save_holdings(fund, as_of, rows):
    """Save one fund's holdings for one date. Saves nothing if that date already exists.
    A weekend or holiday date, or a day whose trading isn't over yet, is filed under the
    last finished trading day (see settled_day); the company's own label stays in as_of_label.
    A list that is clearly incomplete is refused (the next run tries again; see collector/alarm.py)."""
    day = settled_day(as_of)
    why = incomplete(fund, day, rows)
    if why:
        raise IncompleteFile(f"incomplete file for {day}, not saved: {why}")
    if day != as_of:
        as_of = day
        for r in rows:
            r["as_of"] = as_of.isoformat()
    path = holdings_path(fund, as_of)
    if os.path.exists(path):
        _save_revision(fund, as_of, path, rows)
        return False
    _write_holdings(path, rows)
    return True


def _write_holdings(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HOLDING_COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k, "")) for k in HOLDING_COLUMNS})


def _shape(rows):
    """What matters in a holdings file: how many shares of what (or the value, where there are no
    shares). Numbers are read the same way from memory and from a saved file (0 and "0.0" match)."""
    return sorted((str(r.get("line_type") or ""), str(r.get("name") or "").strip(),
                   round(to_number(r.get("shares")) or to_number(r.get("market_value_usd")) or 0, 2)) for r in rows)


def _save_revision(fund, as_of, path, rows):
    """The company changed a day already saved. The first copy stays as it was (it is
    what could be known then); the changed one goes to data/holdings_revised/."""
    folder = os.path.join(DATA, "holdings_revised", fund)
    have = [path] + sorted(os.path.join(folder, n) for n in (os.listdir(folder) if os.path.isdir(folder) else [])
                           if n.startswith(as_of.isoformat()))
    now = _shape(rows)
    for p in have:
        with open(p, newline="", encoding="utf-8") as f:
            if _shape(csv.DictReader(f)) == now:
                return
    _write_holdings(os.path.join(folder, f"{as_of.isoformat()}__v{len(have) + 1}.csv"), rows)


def stats_row(fund, as_of, as_of_label, *, shares_outstanding=None, net_assets_usd=None,
              nav=None, shares_method, shares_margin, source):
    assert shares_method in ("reported", "derived", "estimated")
    return {
        "fund": fund,
        "as_of": as_of.isoformat(),
        "as_of_label": str(as_of_label),
        "collected_at": COLLECTED_AT,
        "shares_outstanding": shares_outstanding,
        "net_assets_usd": net_assets_usd,
        "nav": nav,
        "shares_method": shares_method,
        "shares_margin": shares_margin,
        "source": source,
    }


def stats_current(fund, as_of):
    """Is a price or share count already saved for this day (or a newer one)? Then a company whose
    page is between two updates (the new price is up, the new holdings aren't) isn't a problem."""
    path = os.path.join(DATA, "fund_stats.csv")
    if not os.path.exists(path):
        return False
    with open(path, newline="", encoding="utf-8") as f:
        return any(r["fund"] == fund and r["as_of"] >= as_of.isoformat() and to_number(r["shares_outstanding"]) for r in csv.DictReader(f))


def last_nav(fund):
    """(date, nav) of the fund's newest saved price in data/fund_stats.csv, or None."""
    path = os.path.join(DATA, "fund_stats.csv")
    best = None
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["fund"] == fund and to_number(r["nav"]) and (best is None or r["as_of"] > best[0]):
                    best = (r["as_of"], to_number(r["nav"]))
    return best


BENCHMARKS = ["SPY", "QQQ"]   # compared against on the website; prices only, not holdings


def last_benchmark(ticker):
    """(date, nav) of the newest saved benchmark price, or None."""
    path = os.path.join(DATA, "benchmarks", ticker + ".csv")
    if not os.path.exists(path):
        return None
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return (rows[-1]["date"], float(rows[-1]["nav"])) if rows else None


def save_benchmark(ticker, prices):
    """Add daily prices (NAV) of a benchmark fund to data/benchmarks/{ticker}.csv.
    `prices` is {date: nav}; dates may be date objects or YYYY-MM-DD text.
    Returns how many new days were added."""
    path = os.path.join(DATA, "benchmarks", ticker + ".csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    have = {}
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            have = {r["date"]: r["nav"] for r in csv.DictReader(f)}
    before = len(have)
    for d, nav in prices.items():
        if nav is None:
            continue
        key = d.isoformat() if hasattr(d, "isoformat") else str(d)[:10]
        if key not in have and not is_trading_day(dt.date.fromisoformat(key)):
            continue          # no trading that day: a weekend or holiday price is Friday's again
        have[key] = f"{float(nav):.4f}"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "nav"])
        for d in sorted(have):
            w.writerow([d, have[d]])
    return len(have) - before


def save_stats(stats):
    """Add one row per fund per as_of date to data/fund_stats.csv (no duplicates).
    Dates follow the same rule as holdings (see settled_day)."""
    for s in stats:
        s["as_of"] = settled_day(dt.date.fromisoformat(s["as_of"])).isoformat()
    path = os.path.join(DATA, "fund_stats.csv")
    existing = {}
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                existing[(r["fund"], r["as_of"])] = r
    _save_stat_changes(stats, existing)
    new_rows, taken = [], set(existing)
    for s in stats:                   # a weekend row filed under Friday can come right after Friday's own
        if (s["fund"], s["as_of"]) not in taken:
            taken.add((s["fund"], s["as_of"]))
            new_rows.append(s)
    if not new_rows:
        return 0
    write_header = not os.path.exists(path)
    os.makedirs(DATA, exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=STATS_COLUMNS)
        if write_header:
            w.writeheader()
        for s in new_rows:
            w.writerow({k: ("" if s.get(k) is None else s.get(k, "")) for k in STATS_COLUMNS})
    return len(new_rows)


CHANGE_COLUMNS = ["noticed", "fund", "as_of", "field", "first", "later", "source"]


def _save_stat_changes(stats, existing):
    """data/fund_stats_changes.csv: a number first missing or later corrected for a day
    already saved (fund price, fund size, shares out). The first number stays in
    fund_stats.csv, so both what was known then and what is right are kept."""
    path = os.path.join(DATA, "fund_stats_changes.csv")
    last = {}
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last[(r["fund"], r["as_of"], r["field"])] = r["later"]
    out = []
    for s in stats:
        old = existing.get((s["fund"], s["as_of"]))
        for k in ("nav", "net_assets_usd", "shares_outstanding"):
            new = to_number(s.get(k))
            if old is None or not new:
                continue
            was = to_number(last.get((s["fund"], s["as_of"], k)) or old.get(k))
            if was and abs(new / was - 1) <= 0.00001:
                continue
            out.append({"noticed": COLLECTED_AT, "fund": s["fund"], "as_of": s["as_of"], "field": k,
                        "first": old.get(k) or "", "later": new, "source": s.get("source") or ""})
    if out:
        first = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CHANGE_COLUMNS)
            if first:
                w.writeheader()
            w.writerows(out)


def save_stats_history(fund, history, source, method="reported", margin="exact"):
    """Fill in fund_stats.csv from a company's full NAV history file
    ({date: (nav, shares_outstanding, net_assets)}), so money in and out can be
    measured back to the fund's start. Days already saved are kept as they are,
    but if the company has since changed (restated) a number by more than 0.1%,
    the old and new values go to data/status/restatements.csv."""
    path = os.path.join(DATA, "fund_stats.csv")
    have = {}
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["fund"] == fund:
                    have[r["as_of"]] = r
    rows, restated = [], []
    for d, (nav, so, tna) in sorted(history.items()):
        key = d.isoformat()
        if key in have:
            old = have[key]
            for col, new in (("nav", nav), ("shares_outstanding", so), ("net_assets_usd", tna)):
                o = to_number(old.get(col))
                if o and new and abs(new / o - 1) > 0.001:
                    restated.append({"noticed": COLLECTED_AT, "fund": fund, "as_of": key, "field": col, "old": o, "new": new})
            continue
        if not (so or tna):
            continue
        rows.append(stats_row(fund, d, key, shares_outstanding=so, net_assets_usd=tna, nav=nav,
                              shares_method=method, shares_margin=margin, source=source))
    added = save_stats(rows)
    if restated:
        rp = os.path.join(DATA, "status", "restatements.csv")
        new_file = not os.path.exists(rp)
        os.makedirs(os.path.dirname(rp), exist_ok=True)
        with open(rp, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["noticed", "fund", "as_of", "field", "old", "new"])
            if new_file:
                w.writeheader()
            w.writerows(restated)
    return added, len(restated)


TRADING_COLUMNS = ["fund", "as_of", "collected_at", "nav", "market_price", "premium_discount_pct",
                   "median_spread_pct", "source"]


def save_trading(rows):
    """Add rows to data/fund_trading.csv: each fund's closing market price,
    premium or discount to NAV, and 30-day median bid-ask spread. ETF websites
    must post these daily (SEC Rule 6c-11) but overwrite them, so they are kept here."""
    path = os.path.join(DATA, "fund_trading.csv")
    have = set()
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            have = {(r["fund"], r["as_of"]) for r in csv.DictReader(f)}
    new = [r for r in rows if (r["fund"], r["as_of"]) not in have]
    if not new:
        return 0
    first = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=TRADING_COLUMNS)
        if first:
            w.writeheader()
        for r in new:
            w.writerow({k: ("" if r.get(k) is None else r.get(k, "")) for k in TRADING_COLUMNS})
    return len(new)


def funds_for(company):
    """The approved tickers for one company, from funds.csv."""
    with open(os.path.join(ROOT, "funds.csv"), newline="", encoding="utf-8") as f:
        return [r["ticker"] for r in csv.DictReader(f) if r["company"] == company]
