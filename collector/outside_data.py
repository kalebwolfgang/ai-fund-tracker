"""One-time jobs, run by hand: what can be gathered about companies from outside the market (Dec 27, 2026).
Nothing here is part of the daily run or feeds the pretend account. The files go in data/outside.

  wiki-map    which English Wikipedia article is which stock, from Wikidata's stock listings, then by name
  wiki-more   the ones that missed: other names of the same company, and data/outside/wiki_hand.csv, kept by hand
  wiki-views  how many people read each article every day since 2018 (people only, no bots), with the article's older
              names added in, because a renamed page starts again from zero. Wikimedia gives this data away freely.
  gov-list    what the US Treasury's award archive (usaspending.gov) has, and whether the Pentagon's own daily contract
              page can be read
  gov YEAR contracts|assistance
              one fiscal year of federal contracts, or grants and loans: money per parent company and day, and every award of
              $1M or more, with the day it was reported. Defense contracts are published 90 days late.

Run with:  python -m collector.outside_data JOB [...]     (data/outside/companies.csv: ticker and name, also of companies that are gone)
"""
import csv
import datetime as dt
import glob
import io
import json
import lzma
import os
import re
import sys
import threading
import time
import urllib.parse
import zipfile
from concurrent.futures import ThreadPoolExecutor

import requests

from collector.headlines import core_name

UA = {"User-Agent": "ai-fund-tracker/1.0 (https://github.com/kalebwolfgang/ai-fund-tracker; research, one-time)"}
FIRST = "20180101"
WIKI = "https://en.wikipedia.org/w/api.php"
VIEWS = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{}/{}/{}/{}"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "outside")
BUSINESS = re.compile(r"compan|corporat|bank|business|retail|manufactur|firm|chain|operator|provider|developer|producer|insurer|insurance|airline|trust|"
                      r"restaurant|brand|conglomerate|contractor|holding|biotech|pharmac|utility|broker|publisher|studio|network|railroad|brewer|maker|supplier|service", re.I)
_lock, _next = threading.Lock(), [0.0]


def get(url, params=None, pace=0.1, **kw):
    """A polite request: never faster than one every `pace` seconds, and it waits when told to."""
    for n in range(6):
        with _lock:
            wait = _next[0] - time.time()
            _next[0] = max(time.time(), _next[0]) + pace
        if wait > 0:
            time.sleep(wait)
        try:
            r = requests.get(url, params=params, headers={**UA, **kw.get("headers", {})}, timeout=90)
            if r.status_code in (200, 404):
                return r
            time.sleep(float(r.headers.get("Retry-After") or 5 * (n + 1)))
        except (requests.RequestException, ValueError):
            time.sleep(5 * (n + 1))
    return None


def companies():
    with open(os.path.join(OUT, "companies.csv"), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def alike(a, b):
    """Do two company names start the same?"""
    a, b = core_name(a).split(), core_name(b).split()
    return bool(a and b) and (a[0] == b[0] or "".join(a)[:6] == "".join(b)[:6])


# ---------------------------------------------------------------- Wikipedia
def wiki_map():
    q = """SELECT ?ticker ?name ?title ?until WHERE {
      VALUES ?exchange { wd:Q13677 wd:Q82059 wd:Q846626 wd:Q1019992 wd:Q59199009 }
      ?item p:P414 ?s . ?s ps:P414 ?exchange ; pq:P249 ?ticker . OPTIONAL { ?s pq:P582 ?until }
      ?page schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> ; schema:name ?title .
      ?item rdfs:label ?name . FILTER(LANG(?name) = "en") }"""
    r = get("https://query.wikidata.org/sparql", {"query": q, "format": "json"})
    by = {}
    for b in r.json()["results"]["bindings"]:
        by.setdefault(b["ticker"]["value"].upper().replace(".", "/").replace("-", "/"), []).append((b["title"]["value"], b["name"]["value"], b.get("until", {}).get("value", "")))
    print("Wikidata: tickers with an article", len(by), flush=True)
    out, left = {}, []
    for c in companies():
        hit = [x for x in by.get(c["ticker"].upper(), []) if alike(c["name"], x[0]) or alike(c["name"], x[1])]
        if hit:
            out[c["ticker"]] = [c["ticker"], c["name"], sorted(hit, key=lambda x: x[2] != "")[0][0], "ticker and name"]
        else:
            left.append((c, by.get(c["ticker"].upper(), [])))
    print("matched by ticker and name", len(out), "left", len(left), flush=True)

    def search(x):
        c, cand = x
        name = core_name(c["name"])
        r = get(WIKI, {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{name} company", "gsrlimit": 6, "prop": "description|pageprops", "ppprop": "wikibase_item|disambiguation"})
        pages = sorted((r.json().get("query", {}).get("pages", {}) if r else {}).values(), key=lambda p: p["index"])
        for p in pages:
            t = core_name(re.sub(r"\(.*?\)", "", p["title"]))
            if "disambiguation" in p.get("pageprops", {}) or not BUSINESS.search(p.get("description", "")):
                continue
            if t == name or (len(name) > 5 and (t.startswith(name + " ") or name.startswith(t + " ") and len(t) > 5)):
                return [c["ticker"], c["name"], p["title"], "same name" if t == name else "name starts the same"], c, p.get("description", "")
        return None, c, "; ".join(x[0] for x in cand[:3]) or "; ".join(p["title"] for p in pages[:3])
    missing = []
    with ThreadPoolExecutor(4) as ex:
        for row, c, note in ex.map(search, left):
            if row:
                out[c["ticker"]] = row
            else:
                missing.append([c["ticker"], c["name"], note])
    with open(os.path.join(OUT, "wiki_map.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ticker", "name", "article", "how"])
        w.writerows(sorted(out.values()))
    with open(os.path.join(OUT, "wiki_missing.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ticker", "name", "closest"])
        w.writerows(sorted(missing))
    print("articles found", len(out), "none", len(missing))


def wiki_more():
    """The rest: a page or an old name that is exactly the company's name (Fair Isaac leads to FICO), then the hand-kept fixes."""
    path = lambda n: os.path.join(OUT, n)
    read = lambda n: list(csv.DictReader(open(path(n), encoding="utf-8", newline="")))
    found, left = {r["ticker"]: r for r in read("wiki_map.csv")}, read("wiki_missing.csv")
    hand = {r["ticker"]: r["article"] for r in read("wiki_hand.csv")}
    tries, still = {}, []
    for r in left:
        n = " ".join(w.capitalize() for w in core_name(r["name"]).split())
        raw = re.sub(r"[,.]? (?:common stock|com|cl(?:ass)? [ab]|usd|adr|spon|sponsored|ordinary|ord|npv|eur|a|co)\b.*$", "", r["name"], flags=re.I).strip(" ,.")
        raw = " ".join(w.capitalize() if w.isupper() and len(w) > 4 else w for w in raw.split())
        tries[r["ticker"]] = [x for x in dict.fromkeys([raw, raw + ".", n + " Inc.", n + ", Inc.", n + " Corporation", n + " (company)", n, n.upper()]) if len(n) > 2]
    every, to = sorted({x for v in tries.values() for x in v}), {}
    for i in range(0, len(every), 50):
        j = get(WIKI, {"action": "query", "format": "json", "titles": "|".join(every[i:i + 50]), "redirects": 1, "prop": "description|pageprops", "ppprop": "disambiguation"}).json().get("query", {})
        step = {x["from"]: x["to"] for k in ("normalized", "redirects") for x in j.get(k, ())}
        page = {p["title"]: p for p in j.get("pages", {}).values() if "missing" not in p and "disambiguation" not in p.get("pageprops", {})}
        for x in every[i:i + 50]:
            y = x
            for _ in range(3):
                y = step.get(y, y)
            if y in page:
                to[x] = (y, page[y].get("description", ""))
    for r in left:
        hit = next(((x, *to[x]) for x in tries[r["ticker"]] if x in to and (BUSINESS.search(to[x][1]) or re.search(r"(Inc\.?|Corporation|Corp\.?|\(company\)|Ltd\.?|plc)$", x)) and not to[x][1].lower().startswith(("list", "topics"))), None)
        if hit:
            found[r["ticker"]] = {"ticker": r["ticker"], "name": r["name"], "article": hit[1], "how": f"known as {hit[0]}"}
        else:
            still.append(r)
    names = {c["ticker"]: c["name"] for c in companies()}
    for t, a in hand.items():
        found.pop(t, None)
        if a:
            found[t] = {"ticker": t, "name": names.get(t, ""), "article": a, "how": "by hand"}
    # the title a page has today: views are counted under it
    titles, now = sorted({r["article"] for r in found.values()}), {}
    for i in range(0, len(titles), 50):
        j = get(WIKI, {"action": "query", "format": "json", "titles": "|".join(titles[i:i + 50]), "redirects": 1, "prop": "description"}).json().get("query", {})
        step = {x["from"]: x["to"] for k in ("normalized", "redirects") for x in j.get(k, ())}
        page = {p["title"]: p.get("description", "") for p in j.get("pages", {}).values() if "missing" not in p}
        for x in titles[i:i + 50]:
            y = step.get(x, x)
            y = step.get(y, y)
            if y in page:
                now[x] = (y, page[y])
    rows = [[t, r["name"], *now[r["article"]], r["how"]] for t, r in sorted(found.items()) if r["article"] in now]
    print("no such page:", [(t, r["article"]) for t, r in found.items() if r["article"] not in now][:60])
    with open(path("wiki_map.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ticker", "name", "article", "about", "how"])
        w.writerows(rows)
    have = {r[0] for r in rows}
    with open(path("wiki_missing.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ticker", "name", "closest"])
        w.writerows([r["ticker"], r["name"], r["closest"]] for r in left if r["ticker"] not in have)
    print("articles found", len(rows))


def views(title, grain="daily", last=None):
    last = last or (dt.date.today() - dt.timedelta(1)).strftime("%Y%m%d")
    r = get(VIEWS.format(urllib.parse.quote(title.replace(" ", "_"), safe=""), grain, FIRST, last), pace=0.06)
    return {x["timestamp"][:8]: x["views"] for x in r.json()["items"]} if r is not None and r.status_code == 200 else None if r is None else {}


def wiki_views():
    with open(os.path.join(OUT, "wiki_map.csv"), encoding="utf-8", newline="") as f:
        titles = sorted({r["article"] for r in csv.DictReader(f)})
    # the names an article had before are redirects to it now
    old = {t: [] for t in titles}
    for i in range(0, len(titles), 40):
        p = {"action": "query", "format": "json", "titles": "|".join(titles[i:i + 40]), "prop": "redirects", "rdlimit": "max", "rdnamespace": 0}
        while True:
            j = get(WIKI, p).json()
            for x in j.get("query", {}).get("pages", {}).values():
                old.setdefault(x["title"], []).extend(y["title"] for y in x.get("redirects", ()))
            if "continue" not in j:
                break
            p.update(j["continue"])
    print("articles", len(titles), "older or other names", sum(map(len, old.values())), flush=True)
    end = (dt.date.today() - dt.timedelta(1)).replace(day=1).strftime("%Y%m%d")

    def one(t):
        v, added = views(t), []
        if v is None:
            return t, None, []
        # a name that people really read under in some year is an old title, not a typo
        for o in old.get(t, ()):
            m = views(o, "monthly", end)
            if m and max(m.values()) >= 300:
                y = {}
                for d, n in m.items():
                    mine = sum(v.get(f"{d[:6]}{k:02d}", 0) for k in range(1, 32))
                    if n > mine:
                        y[d] = n
                if len(y) >= 2:
                    for d, n in (views(o) or {}).items():
                        v[d] = v.get(d, 0) + n
                    added.append(o)
        return t, v, added
    a = dt.date(2018, 1, 1)
    days = [(a + dt.timedelta(n)).strftime("%Y%m%d") for n in range((dt.date.today() - a).days)]
    done, failed = 0, []
    with ThreadPoolExecutor(8) as ex, lzma.open(os.path.join(OUT, "wiki_views.csv.xz"), "wt", encoding="utf-8", newline="", preset=9) as f, open(os.path.join(OUT, "wiki_joined.csv"), "w", encoding="utf-8", newline="") as g:
        w, w2 = csv.writer(f), csv.writer(g)
        w.writerow(["article", *days])
        w2.writerow(["article", "older_name"])
        for t, v, added in ex.map(one, titles):
            if v is None:
                failed.append(t)
                continue
            w.writerow([t, *(v.get(d, "") for d in days)])
            w2.writerows([t, o] for o in added)
            done += 1
            if done % 250 == 0:
                print(done, flush=True)
    print("articles saved", done, "failed", failed[:20], "size MB", round(os.path.getsize(os.path.join(OUT, "wiki_views.csv.xz")) / 1e6, 1))


# ---------------------------------------------------------------- government money
API = "https://api.usaspending.gov/api/v2/bulk_download/list_monthly_files/"


def archive(year, kind):
    for n in range(8):
        r = requests.post(API, json={"agency": "all", "fiscal_year": int(year), "type": kind}, headers=UA, timeout=90)
        if r.ok:
            break
        time.sleep(30 * (n + 1))
    return [x for x in r.json().get("monthly_files", []) if "_Full_" in x["file_name"]] if r.ok else [{"file_name": f"error {r.status_code}", "url": ""}]


def gov_list():
    for kind in ("contracts", "assistance"):
        for y in range(2018, 2028):
            for x in archive(y, kind):
                size = requests.head(x["url"], headers=UA, timeout=60).headers.get("Content-Length") if x["url"] else None
                print(kind, y, x["file_name"], x.get("updated_date"), f"{int(size) / 1e9:.2f} GB" if size else "", flush=True)
    for u in ("https://www.war.gov/robots.txt", "https://www.war.gov/News/Contracts/", "https://www.war.gov/DesktopModules/ArticleCS/RSS.ashx?ContentType=400&Site=945&max=10",
              "https://www.defense.gov/News/Contracts/"):
        try:
            r = requests.get(u, headers=UA, timeout=60)
            print(u, r.status_code, len(r.text), re.sub(r"\s+", " ", r.text)[:700], flush=True)
        except requests.RequestException as e:
            print(u, type(e).__name__)


COLS = {"contracts": ["contract_transaction_unique_key", "award_id_piid", "modification_number", "federal_action_obligation", "potential_total_value_of_award", "action_date", "initial_report_date",
                      "awarding_agency_name", "awarding_sub_agency_name", "recipient_name", "recipient_parent_name", "recipient_parent_uei", "naics_description", "transaction_description"],
        "assistance": ["assistance_transaction_unique_key", "award_id_fain", "modification_number", "federal_action_obligation", "face_value_of_loan", "action_date", "initial_report_date",
                       "awarding_agency_name", "awarding_sub_agency_name", "recipient_name", "recipient_parent_name", "recipient_parent_uei", "cfda_title", "transaction_description"]}


# Government suppliers that go by another name than the company that owns them.
SUBSIDIARIES = set("electric sikorsky rockwell raytheon pratt bell express health bath gulfstream newport hamilton goodrich alion perspecta engility csra pae vectrus aerojet orbital "
                   "kellogg kbr wyle cerner optum national nassco spacex space x3 blackrock maxar collins hughes hawker textron westinghouse ingalls mantech navistar pfizer patheon genentech janssen "
                   "amerisourcebergen cencora verily red mandiant tableau siemens philips roche sanofi emergent bavarian novavax moderna cue inovio astrazeneca l3 glaxosmithkline gsk triwest".split())


def first_words():
    """The first word of every company on the list, but not words that start thousands of names."""
    common = set("american united national general first global international advanced us the new north south western eastern pacific central federal applied universal standard premier".split())
    w = {core_name(c["name"]).split(" ")[0] for c in companies()}
    return SUBSIDIARIES | {x for x in w if len(x) > 2 and x not in common} | {x for x in common if x in ("general", "united", "applied", "advanced")}


def gov(year, kind):
    import duckdb
    db = duckdb.connect()
    db.execute("create table t (k varchar, award varchar, mod varchar, usd double, ceiling double, day varchar, reported varchar, agency varchar, office varchar, name varchar, parent varchar, uei varchar, about varchar, what varchar)")
    for x in archive(year, kind):
        print(x["file_name"], flush=True)
        with requests.get(x["url"], headers=UA, stream=True, timeout=300) as r, open("a.zip", "wb") as f:
            r.raise_for_status()
            for b in r.iter_content(1 << 22):
                f.write(b)
        z = zipfile.ZipFile("a.zip")
        for n in z.namelist():
            z.extract(n)
            with open(n, encoding="utf-8", errors="replace") as f:
                head = next(csv.reader(f))
            # the columns' names change a little over the years
            use = ", ".join(f'"{c}"' if c in head else "null" for c in COLS[kind])
            if any(c not in head for c in COLS[kind]):
                print("not in this file:", [c for c in COLS[kind] if c not in head], flush=True)
            a = use.split(", ")
            a[3], a[4] = f"try_cast({a[3]} as double)", f"try_cast({a[4]} as double)"
            db.execute(f"insert into t select {', '.join(a)} from read_csv('{n}', all_varchar=true, header=true, quote='\"', escape='\"', ignore_errors=true, parallel=false)")
            os.remove(n)
        os.remove("a.zip")
    print("rows", db.execute("select count(*), min(day), max(day), sum(usd) / 1e9 from t").fetchone(), flush=True)
    print("days until reported, middle and 90% by department", db.execute("""select agency, count(*) n, median(d) mid, quantile_cont(d, .9) late from (
        select agency, date_diff('day', try_cast(day as date), try_cast(substr(reported, 1, 10) as date)) d from t) group by 1 order by 2 desc limit 8""").fetchall(), flush=True)
    mine = first_words()
    long = tuple(x for x in mine if len(x) >= 7 and x not in ("general", "national", "electric", "advanced", "express", "applied"))   # MODERNATX is Moderna
    names = [x[0] for x in db.execute("select distinct coalesce(nullif(trim(parent), ''), trim(name)) from t").fetchall() if x[0]]
    print("top recipients", db.execute("select coalesce(nullif(trim(parent), ''), trim(name)) w, round(sum(usd) / 1e9, 2) b from t group by 1 order by 2 desc nulls last limit 40").fetchall(), flush=True)
    db.execute("create table ours (w varchar)")
    db.executemany("insert into ours values (?)", [[n] for n in names if (w := core_name(n).split(" ")[0]) in mine or any(w.startswith(x) for x in long)] or [[""]])
    db.execute("create table p as select * from (select *, coalesce(nullif(trim(parent), ''), trim(name)) who, agency ilike '%defense%' or agency ilike '%war%' dod from t) where who in (select w from ours)")
    db.execute(f"""copy (select who, uei, day, dod, round(sum(usd)) usd, count(*) n, round(max(case when mod in ('0', '', 'P00000') or mod is null then ceiling end)) new_award,
        median(date_diff('day', try_cast(day as date), try_cast(substr(reported, 1, 10) as date))) late from p
        where who in (select who from p group by who having sum(abs(usd)) >= 3e6) group by all order by who, day) to 'gov_{kind}_{year}_days.csv' (header)""")
    db.execute(f"""copy (select who, name, uei, day, substr(reported, 1, 10) reported, agency, office, award, mod, round(usd) usd, round(ceiling) ceiling, about, substr(what, 1, 160) what from p
        where usd >= 1e6 or usd <= -1e6 or (ceiling >= 1e8 and (mod in ('0', '', 'P00000') or mod is null)) order by who, day) to 'gov_{kind}_{year}_big.csv' (header)""")
    for p in glob.glob(f"gov_{kind}_{year}_*.csv"):
        with open(p, "rb") as f, lzma.open(os.path.join(OUT, p + ".xz"), "wb", preset=9) as g:
            g.write(f.read())
        os.remove(p)
        print(p, round(os.path.getsize(os.path.join(OUT, p + ".xz")) / 1e6, 1), "MB")


if __name__ == "__main__":
    {"wiki-map": wiki_map, "wiki-more": wiki_more, "wiki-views": wiki_views, "gov-list": gov_list, "gov": gov}[sys.argv[1]](*sys.argv[2:])
