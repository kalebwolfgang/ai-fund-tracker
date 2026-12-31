"""Which outlets does the free news index (GDELT) see, and how often do they name one of the 1,000 biggest companies in a headline? A few whole days of every year since 2013. By hand: Actions > Research data > news_outlets. SAVES data/outside/news_outlets.csv: day, version of the index, outlet, stories, stories that name a company, different companies"""
import csv, datetime as dt, io, os, re, sys, urllib.parse, zipfile
from collections import Counter, defaultdict
import pandas as pd, requests
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); sys.path[:0] = [ROOT, HERE]
import news_names as N
from collector.news_history import words
csv.field_size_limit(10**9)
heads, skip = N.headlines(N.table()); big = set(pd.read_csv(os.path.join(ROOT, "data/labels/company_size.csv"), dtype=str).cik.str.zfill(10))
def home(u):
    h = urllib.parse.urlsplit(u).netloc.lower().split(":")[0]; p = h.split("."); return ".".join(p[-3:] if len(p) > 2 and p[-2] in ("co", "com", "org", "net") and len(p[-1]) == 2 else p[-2:])
def look(d, urls, v, out):
    n, c, k, seen = Counter(), Counter(), defaultdict(set), set()
    for u in urls:
        w = words(u); o = home(u)
        if (o, w) in seen: continue
        seen.add((o, w)); n[o] += 1; s, _, t = w.partition("|"); who = set().union(*heads.headline(t), N.by_ticker(heads, t)) & big
        if who: c[o] += 1; k[o] |= who
    out += [(d, v, o, q, c[o], len(k[o])) for o, q in n.items() if q >= 5 or c[o] >= 2]; print(d, v, sum(n.values()), "stories", sum(c.values()), "name a company", c.most_common(8), flush=True)
out = []
for y in range(2013, 2027):
    for md in ("06-12", "10-16"):
        d = dt.date.fromisoformat(f"{y}-{md}")
        try:
            r = requests.get(f"http://data.gdeltproject.org/gkg/{d:%Y%m%d}.gkg.csv.zip", timeout=180); z = zipfile.ZipFile(io.BytesIO(r.content)); urls = []
            with z.open(z.namelist()[0]) as f:
                f.readline()
                for line in f:
                    x = line.decode("utf-8", "replace").rstrip("\n").split("\t")
                    if len(x) > 10: urls += re.split(r"<UDIV>|;(?=https?:)", x[10])
            look(str(d), urls, 1, out)
        except Exception as e: print(d, "v1", type(e).__name__, e, flush=True)
        if y >= 2016 and md == "10-16":
            urls = []
            for h in range(96):
                t = dt.datetime(d.year, d.month, d.day) + dt.timedelta(minutes=15 * h)
                try:
                    r = requests.get(f"http://data.gdeltproject.org/gdeltv2/{t:%Y%m%d%H%M%S}.gkg.csv.zip", timeout=60)
                    if r.status_code != 200: continue
                    z = zipfile.ZipFile(io.BytesIO(r.content))
                    for line in z.read(z.namelist()[0]).decode("utf-8", "replace").split("\n"):
                        x = line.split("\t")
                        if len(x) > 4 and x[2] == "1": urls.append(x[4])
                except Exception: pass
            look(str(d), urls, 2, out)
pd.DataFrame(out, columns=["day", "index", "outlet", "stories", "named", "companies"]).to_csv(os.path.join(ROOT, "data/outside/news_outlets.csv"), index=False)
