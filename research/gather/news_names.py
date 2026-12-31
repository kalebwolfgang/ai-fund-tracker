"""How often 27 big outlets' stories name EVERY company of data/long/names.csv, also those that are gone (Dec 28, 2026).      python research/gather/news_names.py FOLDER      SAVES data/long/news_named.csv.xz
The news counts used so far (kit.py) only cover companies that still exist, which can flatter anything that likes much-named stocks. FOLDER holds the story lists of the News history job (GDELT, gdeltproject.org: free to use with a mention).
One rule for everyone, living or gone: the names in the SEC's own files (long form of its shortenings too), only those that pass good_names() in talk.py; no hand-made nicknames. A story counts once for a company. Columns: day, cik, stories.
Since Dec 30, 2026 a story also counts for a company named in its HEADLINE (the words of its link). GDELT hardly ever sees that Amazon, Home Depot, Palantir or Bank of America is a company, so those had nearly no stories. The rule is the daily
tracker's own (company_names.csv, in_headline: some names count alone, everyday words such as apple only next to a money word), for living and gone companies alike. All years must be counted the same way: after a change here, count every day again."""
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


PLAIN = {"target", "block", "snap"}                         # everyday verbs and nouns ("price target", "sue to block a deal"): only right before a stock word. "S P" alone is the index, not S&P Global


# Names that mean something else in most headlines: places, people, days, indexes, everyday phrases. Chosen on Dec 30, 2026 from the list of the 1,500 names with the most headline-only stories, by the words alone, before any result was looked at. GDELT's own finds still count for them.
NOT_IN_HEADLINES = set("""new york|dow|now|age|artificial intelligence|strategy|monday|renewable energy|national security|cpi|msci|nasdaq|solar power|johnson|view|advisory board|northern|21st century|22nd century|ireland|cathay|reinsurance|ouster|el paso|us energy|u s energy|global energy|us nuclear
new home|southern|spar|savers|black box|banco|williams|copa|us bank|harris|galapagos|washington post|top financial|market leader|match|charles|at home|game plan|finish line|frontier|meet|pacs|bogota|paragon|robbins|melrose|barry|kelly|china security|community bancorp|m d|in media|christopher|china media|shaw|st jude
popular|fang|quantum computing|regis|innovate|discover|magna|reliance|oppenheimer|silver spring|hancock|national bank|dave|wise|sociedad|commercial vehicle|crane|volta|alamo|andersen|american energy|us gold|alexander|park city|latham|la quinta|henderson|la jolla|st joseph|magellan|jacobs|marshall|hot topic|independent bank
universal|studio city|lake shore|whitney|capital bank|southern states|marten|willis|cohen|huntington|patterson|crown|global gold|critical metals|data storage|rogers|bakken|penske|presidio|orion|antares|us fuel|alight|knowles|ferguson|donaldson|cole|joann|tompkins|sycamore|life time|express|chinook|steris
argo|gaia|pico|hippo|aspen|denali|atlas|summit|liberty|pioneer|independence|heritage|horizon|eagle|triumph|nat|tim|ace|agora|express scripts care""".replace("\n", "|").split("|"))


def numbers():
    """{ticker: the company's number at the SEC} of the stocks we rank today."""
    z = pd.read_csv(os.path.join(LONGD, "..", "labels", "company_size.csv"), dtype=str)
    n = dict(zip(z.ticker, z.cik.str.zfill(10)))
    return {**{t.replace("-", "/"): k for t, k in n.items()}, **n}          # the tracker's list writes BRK/B


def table():
    """Name -> companies. From: the SEC's names, each company's name in the price files, the name list of the daily tracker (gone companies are in it too), and news_nicknames.csv: press names for the 400 biggest of any year that weren't found, living and gone alike, written down before any result was seen."""
    sys.path.insert(0, os.path.join(HERE, "..", ".."))
    from collector.headlines import core_name
    s = open(os.path.join(HERE, "..", "talk.py")).read(); box = dict(pd=pd, np=np, LONGD=LONGD); exec(s[s.index("NAMES = pd.read_csv"):s.index("def wide(c, name")], box)
    n = box["good_names"](); t = defaultdict(set); full = lambda x: short(" ".join(LONGER.get(w, w) for w in x.split()))
    for r in n[n.ok].itertuples():
        t[short(r.name)].add(r.cik); t[full(r.name)].add(r.cik)
    c = pd.read_csv(LONGD + "companies.csv", dtype=str); L = pd.read_csv(os.path.join(LONGD, "..", "labels", "company_names.csv"), dtype=str).fillna(""); L = L[L.inside == "yes"]
    now = c[c["last"] >= (pd.Timestamp.now() - pd.Timedelta(days=210)).strftime("%Y-%m-%d")].drop_duplicates("symbol").set_index("symbol").cik.to_dict()
    now = {**numbers(), **now}          # tickers the SEC's price files write another way (BRK/B) or don't have yet (COR, SKYD)
    free = set(L[L.tickers == ""].name)
    for r in L[L.tickers != ""].itertuples():
        for k in r.tickers.split():
            if k in now:
                t[short(r.name)].add(now[k])
    junk = {"com", "common", "cl", "class", "stk", "stock", "shs", "ord", "new", "a", "b", "sponsored", "adr", "de", "nv", "md", "usd", "sh", "ben", "int"}
    for r in c.itertuples():
        w = core_name(str(r.company).replace("&", " ").replace(";", " ")).split()
        while w and w[-1] in junk:
            w.pop()
        x = full(" ".join(w))
        if len(w) >= 2 and len(x.split()) >= 2:
            t[x].add(r.cik)
        for i in range(len(w), 0, -1):                       # the longest beginning of it that the tracker's list knows
            q = " ".join(w[:i])
            if q in free and (i >= 2 or i == len(w)):
                t[short(q)].add(r.cik); break
    for r in pd.read_csv(LONGD + "news_nicknames.csv", dtype=str).itertuples():
        t[short(r.name)].add(r.cik)
    return {k: tuple(sorted(v)) for k, v in t.items() if len(k) > 1 and len(v) <= 6}


def headlines(t):
    """The daily tracker's reader of headlines, but with the names of table t and nothing else, so that a company that is gone is read by the same rule as one that is still here (with the tracker's own list 71 of 100 living companies could be read and 21 of 100 gone ones: hindsight, found Dec 30, 2026, before any use).
    A name of several words counts alone, a single word as the tracker says for that word, and only next to a money word if the tracker doesn't know it."""
    from collector.company_news import NO_COUNT, Names
    n, now = Names(os.path.join(LONGD, "..", "labels")), numbers()
    known, head = {q: r for q, (r, _) in n.head.items()}, {}
    for q, who in t.items():
        if q == "s p" or q in NOT_IN_HEADLINES or len(q) < 3:
            continue
        head[q] = (2 if q in PLAIN else known.get(q, 0 if " " in q else 1), who)
    for q, (rule, who) in n.head.items():                      # "home depot inc" and the like: other ways to write a name that t has
        if q not in head and q != "s p" and not {q, short(q)} & NOT_IN_HEADLINES and short(q) in t:
            head[q] = (2 if q in PLAIN else rule, t[short(q)])
    for q, (rule, ks) in list(head.items()):                   # links leave out ' and &: "mcdonalds", "att", "sp global"
        if rule == 0 and len(z := re.sub(r" (?=[a-z]\b)", "", q)) > 2 and z not in NOT_IN_HEADLINES:
            head.setdefault(z, (0, ks))
    n.head = head
    return n, NO_COUNT


def one(f):
    t, c, tot = table(), Counter(), Counter(); heads, skip = headlines(t)
    with lzma.open(f, "rt", encoding="utf-8") as g:
        for line in g:
            x = line.rstrip("\n").split("\t")
            if len(x) < 4:
                continue
            tot[x[0]] += 1; seen = set()
            for q in x[3].split(";"):
                if q:
                    seen.update(t.get(short(q), ()))
            section, _, w = x[2].partition("|")
            if section not in skip:
                seen.update(*heads.headline(w.replace("price target", "price goal")))
            for k in seen:
                c[x[0], k] += 1
    return c, tot


if __name__ == "__main__":
    c, tot = Counter(), Counter()
    with Pool(2) as p:
        for a, b in p.imap_unordered(one, sorted(glob.glob(os.path.join(sys.argv[1], "20??-??-??.tsv.xz")))):
            c += a; tot += b
    d = pd.DataFrame([(d, k, v) for (d, k), v in c.items()] + [(d, "all", v) for d, v in tot.items()], columns=["day", "cik", "stories"]).sort_values(["day", "cik"])
    pd.DataFrame(sorted({(k, q) for q, v in table().items() for k in v}), columns=["cik", "name"]).to_csv(LONGD + "news_names.csv", index=False)
    d.to_csv(LONGD + "news_named.csv.xz", index=False); print(len(d), d.day.min(), d.day.max(), d.cik.nunique())
