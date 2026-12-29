"""Federal contracts since 2008, by company name and month, for every company of the 17-year set, living or gone (Dec 28, 2026).      python research/gather/contracts_long.py 2009 2010 ...      (fiscal years; one file each)
From the US Treasury's award archive (usaspending.gov, public and free). SAVES data/long/contracts_FY.csv.xz: who (parent company if given), month signed, dod (Defense: published 90 days late), usd, actions, new = the full worth of awards that began that month (a single one counts at most $20 billion:
shared contracts carry placeholder sizes). data/outside/gov_* only has companies on our lists since 2018; this one starts from the names in data/long/companies.csv."""
import csv
import lzma
import os
import sys
import time
import zipfile

import pandas as pd
import requests

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); sys.path.insert(0, ROOT)
from collector import outside_data as O
from collector.headlines import core_name

OUT = os.path.join(ROOT, "data", "long", ""); MAIN = ["federal_action_obligation", "potential_total_value_of_award", "action_date", "modification_number", "awarding_agency_name", "recipient_name", "recipient_parent_name"]
names = pd.read_csv(OUT + "companies.csv", dtype=str).company.fillna(""); common = set("american united national general first global international advanced us the new north south western eastern pacific central federal applied universal standard premier".split())
words = {core_name(n.replace("&", " ")).split(" ")[0] for n in names}; mine = O.SUBSIDIARIES | {w for w in words if len(w) > 2 and w not in common} | {"general", "united", "applied", "advanced", "american", "national"}



def fetch(url):
    """A big file that often breaks off: goes on where it stopped. When the site sends something else (too busy), it waits. Some files can't be asked for in pieces (answer 416): those are asked for whole."""
    open("a.zip", "wb").close(); size, whole, t = None, False, time.time()
    for n in range(60):
        have = os.path.getsize("a.zip")
        if size and have >= size:
            return print("  got", have, "bytes in", round(time.time() - t), "seconds", flush=True)
        if whole:
            open("a.zip", "wb").close(); have = 0
        try:
            with requests.get(url, headers={**O.UA, "Accept-Encoding": "identity", **({} if whole else {"Range": f"bytes={have}-"})}, stream=True, timeout=120) as r:
                if r.status_code == 416:
                    print("  answer 416 at", have, "of", size, r.headers.get("Content-Range"), "-> whole", flush=True); whole = True; time.sleep(5); continue
                if r.status_code not in (200, 206):
                    print("  answer", r.status_code, r.headers.get("Content-Type"), flush=True); time.sleep(60); continue
                size = int(r.headers["Content-Range"].split("/")[-1]) if r.status_code == 206 else int(r.headers.get("Content-Length", 0)) or None
                with open("a.zip", "ab" if r.status_code == 206 else "wb") as f:
                    for b in r.iter_content(1 << 22):
                        f.write(b)
                if size is None and zipfile.is_zipfile("a.zip"):
                    return
        except (requests.RequestException, OSError) as e:
            print("  broke off at", os.path.getsize("a.zip"), "of", size, type(e).__name__, flush=True); time.sleep(20)
    raise RuntimeError("never complete")


def one(year):
    import duckdb
    if True:
        db = duckdb.connect(); db.execute("create table t (usd double, ceiling double, day varchar, mod varchar, agency varchar, name varchar, parent varchar)")
        for x in O.archive(int(year), "contracts"):
            print(x["file_name"], flush=True)
            fetch(x["url"])
            z = zipfile.ZipFile("a.zip")
            for n in z.namelist():
                z.extract(n)
                with open(n, encoding="utf-8", errors="replace") as f:
                    head = next(csv.reader(f))
                a = [f'"{c}"' if c in head else "null" for c in MAIN]; a[0], a[1] = f"try_cast({a[0]} as double)", f"try_cast({a[1]} as double)"
                db.execute(f"insert into t select {', '.join(a)} from read_csv('{n}', all_varchar=true, header=true, quote='\"', escape='\"', ignore_errors=true, parallel=false)"); os.remove(n)
            os.remove("a.zip")
        d = db.execute("""select coalesce(nullif(trim(parent), ''), trim(name)) who, substr(day, 1, 7) as month, (agency ilike '%defense%' or agency ilike '%war%') as dod, round(sum(usd)) usd, count(*) actions,
            round(sum(case when (mod in ('0', '', 'P00000') or mod is null) then least(ceiling, 2e10) else 0 end)) new from t group by 1, 2, 3""").df()
        w = {n: core_name(str(n)).split(" ")[0] for n in d.who.dropna().unique()}; d = d[d.who.map(w).isin(mine)]
        big = d.groupby("who").usd.apply(lambda s: s.abs().sum()); d = d[d.who.isin(big[big >= 1e6].index)].sort_values(["who", "month"])
        d.to_csv(OUT + f"contracts_{year}.csv.xz", index=False); print(year, d.shape, d.who.nunique(), d.usd.sum() / 1e9, os.path.getsize(OUT + f"contracts_{year}.csv.xz") / 1e6, "MB", flush=True); db.close()


if __name__ == "__main__":
    for y in sys.argv[1:]:                           # one bad year must not cost the others
        try:
            one(y)
        except Exception as e:
            print("FAILED", y, repr(e), flush=True)
