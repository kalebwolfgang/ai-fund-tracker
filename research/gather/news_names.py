"""How often 27 big outlets' stories name EVERY company of data/long/names.csv, also those that are gone (Dec 28, 2026).      python research/gather/news_names.py FOLDER      SAVES data/long/news_named.csv.xz
The news counts used so far (kit.py) only cover companies that still exist, which can flatter anything that likes much-named stocks. FOLDER holds the story lists of the News history job (GDELT, gdeltproject.org: free to use with a mention).
One rule for everyone, living or gone: the names in the SEC's own files (long form of its shortenings too), only those that pass good_names() in talk.py; no hand-made nicknames. A story counts once for a company. Columns: day, cik, stories."""
import glob
import lzma
import os
import re
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); LONGD = os.path.join(HERE, "..", "..", "data", "long", "")
END_ = re.compile(r" (?:inc|corp|corporation|ltd|limited|plc|llc|co|company|companies|holdings|holding|group|incorporated|the|nv|sa|ag|trust|de|lp)$")
LONGER = {"labs": "laboratories", "finl": "financial", "intl": "international", "tech": "technology", "technologies": "technologies", "pharms": "pharmaceuticals", "pharma": "pharmaceuticals", "mfg": "manufacturing", "svcs": "services", "sys": "systems", "comm": "communications", "communs": "communications", "amer": "america", "natl": "national", "bancorp": "bancorp", "inds": "industries", "ins": "insurance", "ent": "entertainment", "entmt": "entertainment", "hldgs": "holdings", "grp": "group", "assoc": "associates", "elec": "electric", "pete": "petroleum", "res": "resources", "ptnrs": "partners", "mach": "machines", "bus": "business", "chem": "chemical", "chems": "chemicals", "prods": "products", "sts": "states", "un": "union", "rlty": "realty", "pwr": "power"}


def short(q):
    while END_.search(q):
        q = END_.sub("", q)
    return q


def table():
    s = open(os.path.join(HERE, "..", "talk.py")).read(); box = dict(pd=pd, np=np, LONGD=LONGD); exec(s[s.index("NAMES = pd.read_csv"):s.index("def wide(c, name")], box)
    n = box["good_names"](); t = defaultdict(set)
    for r in n[n.ok].itertuples():
        t[short(r.name)].add(r.cik); t[short(" ".join(LONGER.get(w, w) for w in r.name.split()))].add(r.cik)
    return {k: tuple(v) for k, v in t.items() if len(k) > 1 and len(v) <= 6}


def one(f):
    t, c, tot = table(), Counter(), Counter()
    with lzma.open(f, "rt", encoding="utf-8") as g:
        for line in g:
            x = line.rstrip("\n").split("\t")
            if len(x) < 4:
                continue
            tot[x[0]] += 1; seen = set()
            for q in x[3].split(";"):
                if q:
                    seen.update(t.get(short(q), ()))
            for k in seen:
                c[x[0], k] += 1
    return c, tot


if __name__ == "__main__":
    c, tot = Counter(), Counter()
    with Pool(2) as p:
        for a, b in p.imap_unordered(one, sorted(glob.glob(os.path.join(sys.argv[1], "20??-??-??.tsv.xz")))):
            c += a; tot += b
    d = pd.DataFrame([(d, k, v) for (d, k), v in c.items()] + [(d, "all", v) for d, v in tot.items()], columns=["day", "cik", "stories"]).sort_values(["day", "cik"])
    d.to_csv(LONGD + "news_named.csv.xz", index=False); print(len(d), d.day.min(), d.day.max(), d.cik.nunique())
