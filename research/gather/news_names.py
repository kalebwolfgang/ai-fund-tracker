"""How often 27 big outlets' stories name EVERY company of data/long/names.csv, also those that are gone (Dec 28, 2026).      python research/gather/news_names.py FOLDER      SAVES data/long/news_named.csv.xz
The news counts used so far (kit.py) only cover companies that still exist, which can flatter anything that likes much-named stocks. FOLDER holds the story lists of the News history job (GDELT, gdeltproject.org: free to use with a mention).
One rule for everyone, living or gone: the names in the SEC's own files (long form of its shortenings too), only those that pass good_names() in talk.py; no hand-made nicknames. A story counts once for a company. Columns: day, cik, stories.
Since Dec 30, 2026 a story also counts for a company named in its HEADLINE (the words of its link). GDELT hardly ever sees that Amazon, Home Depot, Palantir or Bank of America is a company, so those had nearly no stories. The rule is the daily
tracker's own (company_names.csv, in_headline: some names count alone, everyday words such as apple only next to a money word), for living and gone companies alike. All years must be counted the same way: after a change here, count every day again.
The same evening, 10pm: ALL COMPANIES (Kaleb). 1. One-word names count too, also of gone companies (Airgas, Microsemi); how, says news_rules.csv (news_rules.py). 2. The short forms in the price files are written out (ppty = property). 3. A company with a new number at the SEC after a merger (Marvell, Cigna, Alcoa) keeps its stories. 4. "viking vik stock": the first word of a name with its own ticker close behind counts for every company, however common the word. 5. press_names.csv: how papers write names that no rule finds (AT&T, H&R Block), living and gone alike."""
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
LONGER = {"labs": "laboratories", "finl": "financial", "intl": "international", "tech": "technology", "technologies": "technologies", "pharms": "pharmaceuticals", "pharma": "pharmaceuticals", "mfg": "manufacturing", "svcs": "services", "sys": "systems", "comm": "communications", "communs": "communications", "amer": "america", "natl": "national", "bancorp": "bancorp", "inds": "industries", "ins": "insurance", "ent": "entertainment", "entmt": "entertainment", "hldgs": "holdings", "grp": "group", "assoc": "associates", "elec": "electric", "pete": "petroleum", "res": "resources", "ptnrs": "partners", "mach": "machines", "bus": "business", "chem": "chemical", "chems": "chemicals", "prods": "products", "sts": "states", "un": "union", "rlty": "realty", "pwr": "power",
          "ppty": "property", "pptys": "properties", "tr": "trust", "cap": "capital", "invt": "investment", "invts": "investments", "invst": "investment", "med": "medical", "matls": "materials", "mtg": "mortgage", "indl": "industrial", "engr": "engineering", "transn": "transportation", "airls": "airlines", "hbrs": "harbors", "whsl": "wholesale", "wtr": "water", "svc": "service", "hlg": "holding", "hldg": "holding", "mng": "mining", "secd": "secured", "ctrs": "centers", "disp": "disposal", "mgmt": "management", "ed": "education", "sol": "solutions", "expl": "exploration", "prodtn": "production", "st": "state", "pt": "point", "enterpries": "enterprises"}
SECURITY = {"common", "stock", "sponsored", "spon", "adr", "ads", "ord", "shs", "sh", "class", "cl", "com", "ser", "usd", "eur", "nv", "plc", "inc", "incorporated", "corp", "corporation", "ltd", "llc", "lp", "co", "dep", "pfd", "uit", "ut", "jr", "sr"}          # what comes after these is about the paper, not the company

SMALL = {"of", "and", "the", "in", "for", "at", "on", "to", "a", "new", "first", "north", "south", "great", "united", "american", "national", "general"}


def short(q):
    while END_.search(q):
        q = END_.sub("", q)
    return q


# Dec 31, 2026, after the 86 newsrooms came in and phone reviews counted for a radio maker: names that belong to somebody else by now, or to nobody. They never count, also not when GDELT found them; the longer name does (motorola solutions). By the words alone, living and gone alike:
# phones (Lenovo), nuclear plants, a Russian search engine that was sold, India's competition office, Dolby Atmos, cars, half of our own outlets' small print, and phrases that are no company
NOT_THEIRS = {"motorola", "westinghouse", "yandex", "cci", "atmos", "bentley", "ziff davis", "national bank", "national security", "renewable energy", "information services", "energy partners", "u s energy", "us energy"}
PLAIN = {"target", "block", "snap", "rtx", "ncr", "eqt", "itc", "mara", "costar", "inr"}          # the last seven: graphics cards, Delhi, a Swedish fund, cigarettes in India, actresses, co-stars, rupees                         # everyday verbs and nouns ("price target", "sue to block a deal"): only right before a stock word. "S P" alone is the index, not S&P Global


# (The last three lines: Dec 30, 10pm, for the one-word names that came in then, again by the words alone.)
# Names that mean something else in most headlines: places, people, days, indexes, everyday phrases. Chosen on Dec 30, 2026 from the list of the 1,500 names with the most headline-only stories, by the words alone, before any result was looked at. GDELT's own finds still count for them.
NOT_IN_HEADLINES = set("""new york|dow|now|age|artificial intelligence|strategy|monday|renewable energy|national security|cpi|msci|nasdaq|solar power|johnson|view|advisory board|northern|21st century|22nd century|ireland|cathay|reinsurance|ouster|el paso|us energy|u s energy|global energy|us nuclear
new home|southern|spar|savers|black box|banco|williams|copa|us bank|harris|galapagos|washington post|top financial|market leader|match|charles|at home|game plan|finish line|frontier|meet|pacs|bogota|paragon|robbins|melrose|barry|kelly|china security|community bancorp|m d|in media|christopher|china media|shaw|st jude
popular|fang|quantum computing|regis|innovate|discover|magna|reliance|oppenheimer|silver spring|hancock|national bank|dave|wise|sociedad|commercial vehicle|crane|volta|alamo|andersen|american energy|us gold|alexander|park city|latham|la quinta|henderson|la jolla|st joseph|magellan|jacobs|marshall|hot topic|independent bank
universal|studio city|lake shore|whitney|capital bank|southern states|marten|willis|cohen|huntington|patterson|crown|global gold|critical metals|data storage|rogers|bakken|penske|presidio|orion|antares|us fuel|alight|knowles|ferguson|donaldson|cole|joann|tompkins|sycamore|life time|express|chinook|steris
argo|gaia|pico|hippo|aspen|denali|atlas|summit|liberty|pioneer|independence|heritage|horizon|eagle|triumph|nat|tim|ace|agora|express scripts care
howard|hawaiian|trans|outlook|research|cannabis|players|solid|competitive|driven|packaging|regions|nov|sep|journal|material|consolidation|liquid|imperial|definitive|mainland|pattern|frequency|interface|functional|recon|radiant|regal|acreage|oriental
omega|vector|provident|linear|vapor|powell|edison|ses|dal|mic|gel|marin|tre|ats|graphene|spectra|myers|parsley|momenta|terraform|owens|rockwell|navigator|ensign|hanover|pearson|cowen|morningstar|natural|friedman|vince|hansen|terra|buckle|agm|api|mercantile
primo|compania|stevia|ambient|sequential|hyperion|hos|sic|nao|differential|integer|derma|amalgamated|marti|kelso|valence|protea|interline|inventiv|cyclo|qes|figs|micros|proto|elastic|perimeter|cypress|acacia|greenlight|sonoma|kirby|sinclair|meredith|humana press|cabot|capri""".replace("\n", "|").split("|"))


def numbers():
    """{ticker: the company's number at the SEC} of the stocks we rank today."""
    z = pd.read_csv(os.path.join(LONGD, "..", "labels", "company_size.csv"), dtype=str)
    n = dict(zip(z.ticker, z.cik.str.zfill(10)))
    return {**{t.replace("-", "/"): k for t, k in n.items()}, **n}          # the tracker's list writes BRK/B


def merged():
    """{a company's old number at the SEC: the new one after a merger}: new_numbers.csv (kept), and the ones of companies.csv, where the test's file says it in "later" and the weekly job's in "was"."""
    ten = lambda x: x.split(".")[0].zfill(10)
    o, c = {}, pd.read_csv(LONGD + "companies.csv", dtype=str)
    if os.path.exists(LONGD + "new_numbers.csv"):
        o = {ten(r.old): ten(r.new) for r in pd.read_csv(LONGD + "new_numbers.csv", dtype=str).itertuples()}
    for old, new in (("cik", "later"), ("was", "cik")):
        if old in c and new in c:
            o.update({ten(a): ten(b) for a, b in zip(c[old], c[new]) if isinstance(a, str) and isinstance(b, str)})
    return {a: b for a, b in o.items() if a != b}


def tickers():
    """{company: every ticker it had}"""
    o = defaultdict(set)
    for r in pd.read_csv(LONGD + "companies.csv", dtype=str).dropna(subset=["cik"]).itertuples():
        o[r.cik.split(".")[0].zfill(10)] |= {x.replace("ZZZZ", "").lower() for x in str(r.symbols).split() if x != "nan"}
    for a, k in numbers().items():
        o[k].add(a.lower())
    for a, b in merged().items():
        o[a] |= o[b]; o[b] |= o[a]
    return {k: {x for x in v if x.isalpha()} for k, v in o.items()}


EXTRA = defaultdict(set)          # names that are everyday words (market, energy, core): too common to count ("energy company", "energy stocks"), only good together with the ticker


def table(everyone=False):
    """Name -> companies. From: the SEC's names, each company's name in the price files, the name list of the daily tracker (gone companies are in it too), and news_nicknames.csv: press names for the 400 biggest of any year that weren't found, living and gone alike, written down before any result was seen."""
    sys.path.insert(0, os.path.join(HERE, "..", ".."))
    from collector.headlines import core_name
    s = open(os.path.join(HERE, "..", "talk.py")).read(); box = dict(pd=pd, np=np, LONGD=LONGD); exec(s[s.index("NAMES = pd.read_csv"):s.index("def wide(c, name")], box)
    n = box["good_names"](); t = defaultdict(set); full = lambda x: short(" ".join(LONGER.get(w, w) for w in x.split()))
    for r in n[n.ok].itertuples():
        t[short(r.name)].add(r.cik); t[full(r.name)].add(r.cik)
    f = LONGD + "news_rules.csv"; z = pd.read_csv(f, keep_default_na=False, dtype={"name": str}) if os.path.exists(f) and not everyone else None; plain = set(z.name[z.everyday == 1]) if z is not None else set()
    q = pd.read_csv(os.path.join(LONGD, "..", "labels", "company_names.csv"), dtype=str).fillna(""); listed = set(q.name[q.in_headline != ""]); EXTRA.clear()
    for r in n[~n.ok & (n.words == 1) & (n.how == "whole")].itertuples():             # one word the first rule left out: how it counts is in news_rules.csv
        if len(r.name) > 2:
            (t if r.name not in plain or r.name in listed else EXTRA)[r.name].add(r.cik)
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
        x = full(" ".join(w)); cut = next((i for i, a in enumerate(w) if i and a in SECURITY), len(w)); y = full(" ".join(w[:cut]))
        if isinstance(r.cik, str) and len(y) > 2 and y != x and not SMALL & {y.split()[0], y.split()[-1]} and ".COM" not in str(r.company).upper() and (" " in y or y.isalpha() and len([a for a in w[:cut] if not END_.search(" " + a)]) == 1):          # "ferrari nv common stock eur": ferrari
            (t if " " in y or y not in plain or y in listed else EXTRA)[y].add(r.cik)
        if len(w) >= 2 and len(x.split()) >= 2:
            t[x].add(r.cik)
        for i in range(len(w), 0, -1):                       # the longest beginning of it that the tracker's list knows
            q = " ".join(w[:i])
            if q in free and (i >= 2 or i == len(w)):
                t[short(q)].add(r.cik); break
    for r in pd.read_csv(LONGD + "news_nicknames.csv", dtype=str).itertuples():
        t[short(r.name)].add(r.cik)
    for r in pd.read_csv(LONGD + "press_names.csv", dtype=str).itertuples():
        t[r.name].add(r.cik.zfill(10))
    old = merged()
    for v in t.values():
        v |= {old[k] for k in list(v) if k in old}
    for q in NOT_THEIRS:
        EXTRA.pop(q, None)
    return {k: tuple(sorted(v)) for k, v in t.items() if len(k) > 1 and len(v) <= 6 and k not in NOT_THEIRS}


def headlines(t):
    """The daily tracker's reader of headlines, but with the names of table t and nothing else, so that a company that is gone is read by the same rule as one that is still here (with the tracker's own list 71 of 100 living companies could be read and 21 of 100 gone ones: hindsight, found Dec 30, 2026, before any use).
    A name of several words counts alone, a single word as the tracker says for that word, and only next to a money word if the tracker doesn't know it."""
    from collector.company_news import NO_COUNT, Names
    n, now = Names(os.path.join(LONGD, "..", "labels")), numbers()
    known, head = {q: r for q, (r, _) in n.head.items()}, {}
    z = pd.read_csv(LONGD + "news_rules.csv", dtype={"name": str}, keep_default_na=False); rules, everyday = dict(zip(z.name, z.rule)), set(z.name[z.everyday == 1])
    for q, who in t.items():
        if q == "s p" or q in NOT_IN_HEADLINES or len(q) < 3:
            continue
        head[q] = (2 if q in PLAIN else 0 if " " in q and q not in known else min(known.get(q, 2), rules.get(q, 1) if " " not in q else 2), who)
    for q, (rule, who) in n.head.items():                      # "home depot inc" and the like: other ways to write a name that t has
        if q not in head and q != "s p" and not {q, short(q)} & NOT_IN_HEADLINES and short(q) in t:
            head[q] = (2 if q in PLAIN else rule, t[short(q)])
    for q, (rule, ks) in list(head.items()):                   # links leave out ' and &: "mcdonalds", "att", "sp global"
        if rule == 0 and len(z := re.sub(r" (?=[a-z]\b)", "", q)) > 2 and z not in NOT_IN_HEADLINES:
            head.setdefault(z, (0, ks))
    n.head = head
    pairs, whole, sym = defaultdict(set), defaultdict(set), tickers()          # its first word and its ticker: "carters cri q1"
    for q, who in list(t.items()) + list(EXTRA.items()):
        w = q.split()
        for k in who:
            for x in sym.get(k, ()):
                if len(x) > 1 and x not in everyday and x not in COMMON and (len(w[0]) > 2 or len(w) == 1):
                    pairs[w[0], x].add(k)
                elif q != x:
                    whole[" ".join(w), x].add(k)          # a ticker that is a word or one letter (COST, NOW, T): only right after the whole name
    n.pairs = {q: tuple(v) for q, v in pairs.items() if len(v) <= 3}; n.whole = {q: tuple(v) for q, v in whole.items() if len(v) <= 3}; n.first = {a for a, _ in n.pairs} | {a.split()[0] for a, _ in n.whole}
    return n, NO_COUNT


COMMON = set("ai us uk eu ceo cfo ipo etf gdp fed sec nyse q1 q2 q3 q4 a b c d e f g h i the to of in on at by for and or is it as an be we vs inc corp co ltd llc plc nv sa ag new buy sell stock stocks share shares says will can all now one two big top low high best real life open cost key main play fast true safe love cash gold fund bank tech info data news live next post plus pay run car cars fun eat see nice well good go up so no do he me my am are any key man men sun son hot day days ago has had its our out own per set she tell tv app apps dc la ny tx ca".split())


def by_ticker(n, w):
    """The companies whose name and own ticker are in the headline, the ticker within four words."""
    t, out = w.split(), set()
    for i, a in enumerate(t):
        if a not in n.first:
            continue
        for k in range(1, 5):
            if i + k < len(t) and (a, t[i + k]) in n.pairs and (a != t[i + k] or k == 1):
                out.update(n.pairs[a, t[i + k]])
        for k in range(1, 5):
            if i + k < len(t) and (q := (" ".join(t[i:i + k]), t[i + k])) in n.whole:
                out.update(n.whole[q])
    return out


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
                seen.update(*heads.headline(w.replace("price target", "price goal")), by_ticker(heads, w))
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
