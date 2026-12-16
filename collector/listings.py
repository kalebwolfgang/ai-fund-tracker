"""Keeps listing_links.csv up to date: different listings of one company.

Run on its own with:  python -m collector.listings
(it also runs at the start of every website build, collector/site_data.py)

Plain name matching, no AI. For every stock held today it compares names
between listings in different countries (an ADR in New York and the home
market share, Hong Kong H shares and mainland A shares, ...):

  - Clear matches are added to listing_links.csv by themselves, with a note
    saying so. Clear means: the names are the same once words like "Inc",
    "ADR", "Class A" are taken out; or one side is a depositary receipt (ADR,
    GDR, New York shares) and the other's name starts with the same two or
    more words.
  - Looser matches (only the first word or two agree) are not linked. They go
    to data/status/listing_suggestions.csv to be checked by hand.
  - Pairs that look alike but are different companies (Oracle and Oracle
    Japan, Tencent and Tencent Music) are listed in listing_not_same.csv and
    never linked or suggested again.
"""

import csv
import glob
import os
import re
from collections import Counter, defaultdict

from collector import common

LINKS = os.path.join(common.ROOT, "listing_links.csv")
NOT_SAME = os.path.join(common.ROOT, "listing_not_same.csv")
SUGGEST = os.path.join(common.DATA, "status", "listing_suggestions.csv")
LINK_COLS = ["security_id", "same_company_as", "ticker", "name"]
HEADER = ("# Different listings of the same company (ADRs, Hong Kong and mainland China shares, other exchanges).\n"
          "# The website counts them as one company for overlap alerts and stock pages. Rows were checked by hand\n"
          "# on Dec 16, 2026; rows added later by collector/listings.py say so in the name column (\"auto\").\n")
US = {"US", "UN", "UW", "UQ", "UA", "UR", "UP", "UF", "UV", "UD", "UX"}
DR_TYPES = {"ADR", "GDR", "NY Reg Shrs", "Depositary Receipt"}
# Words that don't tell companies apart. "GROUP" stays: SoftBank Group and SoftBank Corp are different companies.
STOP = set("ADR ADRS GDR SP SPON SPONS SPONSORED UNSPON UNSPONSORED REPSTG REPRESENTING NY REG SHS SHRS SH SHARE SHARES "
           "INC CORP CO LTD PLC SA SE AG NV AB ASA OYJ AS A S B H CL CLASS LIMITED THE COMPANY CORPORATION "
           "NPV ORD ORDINARY REGISTERED COMMON STOCK PJSC PCL SPA TBK BHD KK KGAA N V REGS PREF PFD PREFERRED".split())


def words(name):
    n = re.sub(r"[^A-Z0-9 ]", " ", (name or "").upper().replace("&", " AND ").replace(".", ""))
    return [w for w in n.split() if w not in STOP]


def read_rows(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def held_today():
    """security_id -> {names, tickers} from each fund's latest file (stock lines with a real ID)."""
    info = defaultdict(lambda: {"names": Counter(), "tickers": Counter()})
    for fund_dir in glob.glob(os.path.join(common.DATA, "holdings", "*")):
        files = sorted(glob.glob(os.path.join(fund_dir, "*.csv")))
        if not files:
            continue
        with open(files[-1], encoding="utf-8") as f:
            for r in csv.DictReader(f):
                sid = r["security_id"]
                if r["line_type"] == "stock" and sid.startswith("BBG"):
                    info[sid]["names"][r["name"]] += 1
                    if r["ticker"]:
                        info[sid]["tickers"][r["ticker"]] += 1
    return info


def figi_facts():
    """security_id -> (country, is depositary receipt, OpenFIGI name) from the lookup cache."""
    exch, types, names = defaultdict(Counter), defaultdict(set), {}
    path = os.path.join(common.DATA, "securities.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["security_id"]:
                    exch[r["security_id"]][r["exch_code"]] += 1
                    types[r["security_id"]].add(r["security_type"])
                    names.setdefault(r["security_id"], r["name"])
    return exch, types, names


def update():
    info = held_today()
    exch, types, fnames = figi_facts()
    links = read_rows(LINKS)
    group = {r["security_id"]: r["same_company_as"] for r in links}
    not_same = {frozenset((r["security_id_1"], r["security_id_2"])) for r in read_rows(NOT_SAME)}

    rows = []
    for sid, d in info.items():
        name = d["names"].most_common(1)[0][0]
        ticker = d["tickers"].most_common(1)[0][0] if d["tickers"] else ""
        e = exch[sid].most_common(1)[0][0] if exch[sid] else ""
        if not e:
            parts = ticker.split()
            e = parts[1] if len(parts) == 2 else "US"
        is_dr = bool(types[sid] & DR_TYPES) or bool(re.search(r"\b(ADR|GDR|SPON|SPONSORED|NY REG)\b", name.upper()))
        # The fund's name and OpenFIGI's name can differ; try both.
        names = {tuple(words(name)), tuple(words(fnames.get(sid, "")))} - {()}
        rows.append({"id": sid, "name": name, "ticker": ticker, "country": "US" if e in US else e,
                     "dr": is_dr, "words": names, "funds": sum(d["names"].values())})

    def strong(a, b):
        for wa in a["words"]:
            for wb in b["words"]:
                if wa == wb and len(" ".join(wa)) >= 4:
                    return True
                if a["dr"] != b["dr"]:
                    k = min(len(wa), len(wb))
                    if k >= 2 and wa[:k] == wb[:k]:
                        return True
        return False

    def loose(a, b):
        for wa in a["words"]:
            for wb in b["words"]:
                k = min(len(wa), len(wb), 3)
                if wa[:k] == wb[:k] and len(" ".join(wa[:k])) >= 5:
                    return True
        return False

    by_first = defaultdict(list)
    for r in rows:
        for w in r["words"]:
            by_first[w[0]].append(r)
    added, suggestions, checked = [], [], set()
    for bucket in by_first.values():
        for i, a in enumerate(bucket):
            for b in bucket[i + 1:]:
                pair = frozenset((a["id"], b["id"]))
                if a["id"] == b["id"] or pair in checked or a["country"] == b["country"] or pair in not_same:
                    continue
                checked.add(pair)
                ga, gb = group.get(a["id"]), group.get(b["id"])
                if ga and ga == gb:
                    continue
                if strong(a, b):
                    if ga and gb:            # both already in different groups: leave to a person
                        suggestions.append((a, b, "both already linked elsewhere"))
                        continue
                    canon = ga or gb or (a if a["funds"] >= b["funds"] else b)["id"]
                    for x in (a, b):
                        if x["id"] not in group:
                            group[x["id"]] = canon
                            added.append({"security_id": x["id"], "same_company_as": canon,
                                          "ticker": x["ticker"], "name": "auto: " + x["name"]})
                    if canon not in group:
                        group[canon] = canon
                elif loose(a, b):
                    suggestions.append((a, b, "names partly match"))

    if added:
        have = {r["security_id"] for r in links}
        links += [r for r in added if r["security_id"] not in have]
        with open(LINKS, "w", newline="", encoding="utf-8") as f:
            f.write(HEADER)
            w = csv.DictWriter(f, fieldnames=LINK_COLS)
            w.writeheader()
            w.writerows({k: r.get(k, "") for k in LINK_COLS} for r in links)

    os.makedirs(os.path.dirname(SUGGEST), exist_ok=True)
    with open(SUGGEST, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["security_id_1", "ticker_1", "name_1", "security_id_2", "ticker_2", "name_2", "why"])
        for a, b, why in sorted(suggestions, key=lambda s: s[0]["name"]):
            w.writerow([a["id"], a["ticker"], a["name"], b["id"], b["ticker"], b["name"], why])
    return {"linked_automatically": len(added), "suggestions": len(suggestions)}


if __name__ == "__main__":
    print(update())
