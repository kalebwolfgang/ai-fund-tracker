"""Give every holdings line one master stock ID (security_id).

Uses the free OpenFIGI lookup (https://www.openfigi.com/api), run by Bloomberg.
It is a plain database lookup, no AI. Every answer is saved in
data/securities.csv so each ID is only ever looked up once.

The master ID is the "share class FIGI": the same for a stock no matter which
fund or company lists it. Lines that cannot be matched (cash, swaps, private
companies) get a clear made-up ID so they can still be tracked over time.

Optional: set an OPENFIGI_API_KEY secret in GitHub for faster lookups.
"""

import csv
import datetime as dt
import glob
import os
import re
import time

import requests

from collector import common

CACHE = os.path.join(common.DATA, "securities.csv")
CACHE_COLUMNS = ["lookup", "security_id", "name", "ticker", "exch_code", "security_type", "looked_up"]
URL = "https://api.openfigi.com/v3/mapping"

API_KEY = os.environ.get("OPENFIGI_API_KEY", "").strip()
JOBS_PER_REQUEST = 100 if API_KEY else 10
PAUSE = 0.3 if API_KEY else 2.6          # stay under the free rate limit
ASK_AGAIN = 14                           # days
MAX_LOOKUPS_PER_RUN = 20000 if API_KEY else 3000  # the rest finish on the next run


def _load_cache():
    cache = {}
    if os.path.exists(CACHE):
        with open(CACHE, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                cache[r["lookup"]] = r
    return cache


def _save_cache(cache):
    os.makedirs(common.DATA, exist_ok=True)
    with open(CACHE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CACHE_COLUMNS)
        w.writeheader()
        for k in sorted(cache):
            w.writerow({c: cache[k].get(c, "") for c in CACHE_COLUMNS})


def _clean(text):
    return re.sub(r"[^A-Z0-9]+", "_", (text or "").upper()).strip("_")[:60]


LOOKUP_TYPES = {"stock", "fund", "bond", "money_market", "other"}


def candidate_lookups(row):
    """The lookups to try for one line, best first. Swaps, futures, options
    and cash get no lookup: they are not listed securities."""
    out = []
    if row.get("line_type") not in LOOKUP_TYPES:
        return out
    if row.get("figi"):
        out.append(("ID_BB_GLOBAL", row["figi"], None))
    if row.get("isin"):
        out.append(("ID_ISIN", row["isin"], None))
    if row.get("cusip"):
        if row["cusip"][0].isalpha():
            # A CUSIP starting with a letter is a "CINS" number, used for
            # companies set up outside the US (G = Cayman/Bermuda, Y = Korea, ...).
            # OpenFIGI files these under their own ID type.
            out.append(("ID_CINS", row["cusip"], None))
        out.append(("ID_CUSIP", row["cusip"], None))
        sedol = sedol_from_pseudo_cusip(row["cusip"])
        if sedol and not row.get("sedol"):
            out.append(("ID_SEDOL", sedol, None))
    if row.get("sedol"):
        out.append(("ID_SEDOL", row["sedol"], None))
    t = (row.get("ticker") or "").strip().upper()
    if t and t not in ("-", "--", "CASH"):
        parts = t.split()
        if len(parts) == 2 and 1 <= len(parts[1]) <= 3:
            out.append(("TICKER", parts[0], parts[1]))   # e.g. "000660 KS"
        elif len(parts) == 1:
            out.append(("TICKER", parts[0], "US"))
    return out


def sedol_from_pseudo_cusip(cusip):
    """Some companies (T. Rowe Price) give foreign stocks a made-up 9-character
    code built from the stock's SEDOL: its first 6 characters, then "00" or
    "90", then a check digit (Thales: SEDOL 4162791 -> 416279008). Rebuild the
    SEDOL from that, as a last-resort lookup."""
    if not re.fullmatch(r"[0-9B-DF-HJ-NP-TV-Z]{6}(00|90)\d", cusip or ""):
        return None
    base = cusip[:6]
    weights = [1, 3, 1, 7, 3, 9]
    total = sum((int(c) if c.isdigit() else ord(c) - 55) * w for c, w in zip(base, weights))
    return base + str((10 - total % 10) % 10)


def another_company(row, hit):
    """T. Rowe Price gives shares bought on foreign exchanges a code of its own (issue number 90 to 99,
    or "ACI...") and a ticker without the exchange. That ticker can be another company's in the US: AAL is
    Anglo American in London and American Airlines here. So a US ticker match only counts for such a line
    when the names start the same way."""
    if not re.fullmatch(r"ACI.{6}|.{6}9..", row.get("cusip") or ""):
        return False
    plain = lambda s: re.sub(r"[^A-Z0-9]", "", (s or "").upper())[:5]
    return bool(hit.get("name")) and plain(hit["name"]) != plain(row.get("name"))


def mixed_up(row, cache):
    """A saved line that got its ID from such a mistaken ticker match (Dec 26, 2026: Siemens Energy was
    filed as Energizer, Oxford Nanopore as Onterris)."""
    jobs = candidate_lookups(row)
    if row.get("line_type") != "stock" or not jobs or jobs[-1][0] != "TICKER" or jobs[-1][2] != "US":
        return False
    hit = cache.get(lookup_key(*jobs[-1])) or {}
    if not hit.get("security_id") or row.get("security_id") != hit["security_id"] or not another_company(row, hit):
        return False
    return not any((cache.get(lookup_key(*j)) or {}).get("security_id") for j in jobs[:-1])


def lookup_key(id_type, value, exch):
    return f"{id_type}:{value}" + (f":{exch}" if exch else "")


def made_up_id(row):
    """A clear ID for lines OpenFIGI cannot match."""
    lt = row.get("line_type", "other")
    if lt == "cash":
        return f"CASH:{(row.get('currency') or 'USD').upper()}"
    best = row.get("cusip") or row.get("isin") or row.get("sedol") or row.get("other_id")
    label = _clean(row.get("name")) or _clean(best) or "UNKNOWN"
    prefix = {"stock": "UNMATCHED", "fund": "UNMATCHED"}.get(lt, lt.upper())
    if lt == "stock" and not (row.get("ticker") or row.get("cusip") or row.get("isin") or row.get("sedol")):
        prefix = "PRIVATE"   # no public ID at all: usually a pre-IPO or restricted holding
    return f"{prefix}:{label}"


def _ask_openfigi(jobs):
    headers = {"Content-Type": "application/json"}
    if API_KEY:
        headers["X-OPENFIGI-APIKEY"] = API_KEY
    body = []
    for id_type, value, exch in jobs:
        job = {"idType": id_type, "idValue": value}
        if exch:
            job["exchCode"] = exch
        body.append(job)
    for attempt in range(5):
        r = requests.post(URL, json=body, headers=headers, timeout=60)
        if r.status_code == 429:
            time.sleep(60)
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("OpenFIGI kept rate limiting")


LINKS_FILE = os.path.join(common.ROOT, "company_links.csv")
LINK_CACHE = {}   # set to the lookup cache while match_all runs


def load_links():
    """Hand-kept list linking unlisted lines (pre-IPO lots, SPVs) to the listed stock."""
    links = []
    if os.path.exists(LINKS_FILE):
        with open(LINKS_FILE, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                # A link gives either the security_id itself, or a lookup to run
                # (e.g. TICKER:BESI:NA = ticker BESI on exchange NA).
                lookup = None
                if r.get("lookup"):
                    parts = r["lookup"].split(":")
                    lookup = (parts[0], parts[1], parts[2] if len(parts) > 2 else None)
                links.append((re.compile(r["name_pattern"], re.I), r.get("security_id", ""),
                              r.get("restricted", ""), lookup))
    return links


def apply_link(row, links):
    """If a line has a made-up ID and its name matches a link, use the listed stock's ID."""
    # Only lines that already went through the normal lookup and got a made-up
    # ID; a brand-new line (blank ID) gets the normal lookup first.
    if not row.get("security_id", "").startswith(("PRIVATE:", "UNMATCHED:")):
        return False
    for pattern, target, restricted, lookup in links:
        if pattern.search(row.get("name", "")):
            if not target and lookup:
                target = (LINK_CACHE.get(lookup_key(*lookup)) or {}).get("security_id", "")
            if not target:
                return False
            row["security_id"] = target
            # A line that needed linking is not the regular listed share: it is a
            # pre-IPO, private placement or restricted lot.
            if restricted == "yes":
                row["restricted"] = "yes"
            return True
    return False


def _first_word(name):
    words = re.findall(r"[A-Z0-9]+", (name or "").upper())
    return words[0] if words else ""


def better_by_ticker(row, cache):
    """Some funds' own FIGI codes are wrong or out of date (seen in WisdomTree
    files, Dec 2026: TSMC's points to a mortgage bond, nCino's and Vylor's to
    old listings). If the line's ID came from its FIGI, but the FIGI answer's
    ticker is not the line's ticker, and a ticker lookup finds a security
    with the line's ticker and the same first word of the name, use that
    one instead. Cache only: no new lookups. Returns the better ID or ''."""
    if row.get("line_type") != "stock" or not row.get("figi") or not row.get("ticker"):
        return ""
    fig = cache.get(lookup_key("ID_BB_GLOBAL", row["figi"], None)) or {}
    if not fig.get("security_id") or row.get("security_id") != fig["security_id"]:
        return ""
    parts = row["ticker"].strip().upper().split()
    if not parts or (fig.get("ticker") or "").upper().split()[:1] == parts[:1]:
        return ""
    exch = parts[1] if len(parts) == 2 and 1 <= len(parts[1]) <= 3 else "US"
    tick = cache.get(lookup_key("TICKER", parts[0], exch)) or {}
    if (tick.get("security_id") and tick["security_id"] != fig["security_id"]
            and (tick.get("ticker") or "").upper().split()[:1] == parts[:1]
            and _first_word(tick.get("name")) == _first_word(row.get("name"))):
        return tick["security_id"]
    return ""


def retry(row):
    """Lines that got an UNMATCHED label are tried again whenever a new kind of
    lookup is added; their answers are cached, so this costs nothing after once."""
    return row.get("security_id", "").startswith("UNMATCHED:")


def match_all():
    """Fill in security_id on every saved holdings line that does not have one yet."""
    cache = _load_cache()
    links = load_links()
    LINK_CACHE.clear()
    LINK_CACHE.update(cache)
    files = sorted(glob.glob(os.path.join(common.DATA, "holdings", "*", "*.csv")))

    # 1. Gather lines still missing an ID, and the lookups they need.
    # "Not found" is asked again after two weeks: a newly listed stock can take a while to appear.
    old = (dt.datetime.utcnow() - dt.timedelta(days=ASK_AGAIN)).strftime("%Y-%m-%dT%H:%M:%SZ")
    pending = {}
    file_rows = {}
    linked_total = 0
    for path in files:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        linked = sum(apply_link(r, links) for r in rows)
        fixed = 0
        for r in rows:
            better = better_by_ticker(r, cache)
            if better:
                r["security_id"] = better
                fixed += 1
            elif mixed_up(r, cache):
                r["security_id"] = ""
                fixed += 1
        if linked or fixed:
            linked_total += linked
            _write(path, rows)
        if all(r.get("security_id") and not retry(r) for r in rows):
            continue
        file_rows[path] = rows
        for r in rows:
            if (r.get("security_id") and not retry(r)) or r.get("line_type") == "cash":
                continue
            for job in candidate_lookups(r):
                key = lookup_key(*job)
                if key not in cache or not cache[key].get("security_id") and cache[key].get("looked_up", "") < old:
                    pending[key] = job

    for _, target, _, lookup in links:
        if not target and lookup and lookup_key(*lookup) not in cache:
            pending[lookup_key(*lookup)] = lookup

    # 2. Ask OpenFIGI about anything new, in small batches.
    jobs = list(pending.values())[:MAX_LOOKUPS_PER_RUN]
    asked = 0
    for i in range(0, len(jobs), JOBS_PER_REQUEST):
        batch = jobs[i:i + JOBS_PER_REQUEST]
        try:
            answers = _ask_openfigi(batch)
        except (requests.RequestException, RuntimeError, ValueError) as e:
            print(f"stock IDs: lookups stopped ({type(e).__name__}); the rest are done on the next run")
            break                    # keep every answer so far
        for job, ans in zip(batch, answers):
            data = (ans or {}).get("data") or []
            hit = data[0] if data else {}
            cache[lookup_key(*job)] = {
                "lookup": lookup_key(*job),
                "security_id": hit.get("shareClassFIGI") or hit.get("compositeFIGI") or hit.get("figi") or "",
                "name": hit.get("name", ""),
                "ticker": hit.get("ticker", ""),
                "exch_code": hit.get("exchCode", ""),
                "security_type": hit.get("securityType", ""),
                "looked_up": common.COLLECTED_AT,
            }
        asked += len(batch)
        time.sleep(PAUSE)
    _save_cache(cache)
    LINK_CACHE.update(cache)

    # 3. Fill in IDs. A line keeps a blank ID only if a lookup it needs has not
    #    been asked yet (it will be finished on the next run).
    filled = unmatched = waiting = 0
    for path, rows in file_rows.items():
        changed = False
        for r in rows:
            if r.get("security_id") and not retry(r):
                continue
            was = r.get("security_id", "")
            found, still_waiting = "", False
            if r.get("line_type") != "cash":
                for job in candidate_lookups(r):
                    hit = cache.get(lookup_key(*job))
                    if hit is None:
                        still_waiting = True
                        break
                    if hit.get("security_id") and not (job[0] == "TICKER" and job[2] == "US" and another_company(r, hit)):
                        found = hit["security_id"]
                        break
            if found:
                r["security_id"] = found
                better = better_by_ticker(r, cache)
                if better:
                    r["security_id"] = better
                filled += 1
            elif still_waiting:
                waiting += 1
                continue
            else:
                r["security_id"] = made_up_id(r)
                if apply_link(r, links):
                    linked_total += 1
                elif r["security_id"] == was:
                    continue          # a retry that still found nothing: no change
                else:
                    unmatched += 1
            changed = True
        if changed:
            _write(path, rows)

    return {"looked_up": asked, "matched": filled, "made_up_ids": unmatched,
            "linked": linked_total, "still_waiting": waiting}


def _write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=common.HOLDING_COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in common.HOLDING_COLUMNS})
