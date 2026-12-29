"""The full text of the quarterly results press releases, one company at a time.

The SEC's own site turned our requests away, so this reads an open copy of its daily public feed:
huggingface.co/datasets/lfqian/sec-edgar-feed (one file a day, 1993 to now, every attachment included; public filings).

  python release_text.py recent          who of our 50 filed what since the other list ends  -> data/long/reports/recent.csv
  python release_text.py get AAPL        every results release of one company               -> data/long/reports/AAPL.csv.xz
  python release_text.py more BRK 20030101 20271231    one company's other 8-K filings with a results release in them, whatever the item number  -> data/long/reports/text_more_BRK.csv.xz
  python release_text.py tech 2010 2012  the same for the tech companies of data/labels/tech.csv, only the press release itself, first 30,000 letters   -> data/long/reports/tech_2010_2012.csv.xz
  python release_text.py other 2012 2014  the same for the companies outside tech of data/labels/other.csv   -> data/long/reports/other_2012_2014.csv.xz
  python release_text.py all 2010 2013   every results release of all 50 in those years      -> data/long/reports/text_2010_2013.csv.xz
"""
import html, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
import duckdb
import pandas as pd
from huggingface_hub import HfApi

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); OUT = os.path.join(ROOT, "data", "long", "reports", ""); N = "lfqian/sec-edgar-feed"
TECH = len(sys.argv) > 1 and sys.argv[1] in ("tech", "other"); KIND = sys.argv[1] if TECH else "text"
L = pd.read_csv(os.path.join(ROOT, "data", "labels", KIND + ".csv" if TECH else "largest50.csv"), dtype=str); L = L[L["read"] == "1"] if TECH and "read" in L else L; WHO = {c.zfill(10): t for t, cs in zip(L.ticker, L.ciks) for c in cs.split()}
if len(sys.argv) > 2 and sys.argv[1] == "more": M = pd.read_csv(os.path.join(ROOT, "data", "labels", "tech.csv"), dtype=str); WHO.update({c.zfill(10): t for t, cs in zip(M.ticker, M.ciks) for c in cs.split() if t == sys.argv[2]})
files = sorted(x for x in HfApi().list_repo_files(N, repo_type="dataset") if re.search(r"/\d{8}\.parquet$", x)); days = [x[-16:-8] for x in files]; at = dict(zip(days, files))


def ask(q, tries=6):
    for n in range(tries):
        try:
            db = duckdb.connect(); db.execute("install httpfs; load httpfs; set threads=4"); return db.execute(q).fetchall()
        except Exception as e:
            err = repr(e)[:200]; time.sleep(10 * (n + 1))
    print("gave up", q[:160], err, flush=True); return []


def words(t):
    """Plain text out of a web page or typed document, table rows kept on one line."""
    if re.search(r"<(html|div|p|table|font)\b", t, re.I):
        t = re.sub(r"(?is)<(script|style|head)\b.*?</\1>", " ", t); t = re.sub(r"\s+", " ", t); t = re.sub(r"(?i)</t[dh]>", " | ", t); t = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|h\d|li|table|center)>", "\n", t); t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t).replace("\xa0", " ").replace("\u200b", ""); t = re.sub(r"[ \t]+", " ", t); t = re.sub(r"(?:\| )+\|?", "| ", t)
    return re.sub(r"\n\s*\n+", "\n", "\n".join(x.strip(" |") for x in t.split("\n"))).strip()


def day_rows(day, cik):
    q = lambda d: ask(f"""select accession, form_type, cast(filed_date as varchar), period, feed_day, documents from read_parquet('hf://datasets/{N}/{at[d]}') where form_type in ('8-K', '8-K/A') and (cik in ({cik}) or list_has_any(ciks, [{cik}]))""")
    return q(day) if day in at else []


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); ks = ", ".join(f"'{c}'" for c in WHO); print(len(files), "days,", days[0], "to", days[-1], flush=True)
    if sys.argv[1] == "recent":
        since = [d for d in days if d >= "20250701"]
        f = lambda d: [(d, *r) for r in ask(f"select accession, cik, form_type, cast(filed_date as varchar), period from read_parquet('hf://datasets/{N}/{at[d]}') where form_type in ('8-K', '8-K/A') and (cik in ({ks}) or list_has_any(ciks, [{ks}]))")]
        with ThreadPoolExecutor(6) as ex:
            r = [z for x in ex.map(f, since) for z in x]
        d = pd.DataFrame(r, columns=["feed_day", "accession", "cik", "form", "filed", "period"]); d["ticker"] = d.cik.map(WHO); d.to_csv(OUT + "recent.csv", index=False); print(len(since), len(d)); print(d.groupby("ticker").feed_day.agg(["size", "min", "max"]).to_string())
    if sys.argv[1] == "get":
        T = sys.argv[2]; mine = [c for c, t in WHO.items() if t == T]; ck = ", ".join(f"'{c}'" for c in mine)
        a = pd.read_csv(OUT + "list.csv", dtype=str); a = a[a.ticker == T]; b = pd.read_csv(OUT + "recent.csv", dtype=str); b = b[b.ticker == T]
        want = set(a.accession) | set(b.accession); near = set(b.feed_day)
        for d in set(a.day):                       # a filing sent in the evening is in the next day's file
            i = next((n for n, x in enumerate(days) if x >= d), None)
            if i is not None and d >= "20010101": near |= set(days[i:i + 2])
        t0 = time.time(); rows, seen = [], set()
        with ThreadPoolExecutor(6) as ex:
            got = [z for x in ex.map(lambda d: day_rows(d, ck), sorted(near)) for z in x]
        for acc, form, filed, period, feed, docs in got:
            if acc in seen: continue
            seen.add(acc); docs = docs or []; cover = " ".join(words(x["text"]) for x in docs if x["text"] and str(x["type"]).upper().startswith("8-K")); items = sorted(set(re.findall(r"(?i)\bitem\s+(\d{1,2}(?:\.\d\d)?)", cover)))
            for x in docs:
                if x["text"] and not x["is_binary"] and (str(x["type"]).upper().startswith(("EX-99", "8-K"))):
                    rows.append((T, acc, form, filed, period, feed, " ".join(items), x["type"], x["description"], x["filename"], words(x["text"])))
        d = pd.DataFrame(rows, columns=["ticker", "accession", "form", "filed", "period", "feed_day", "items", "type", "description", "filename", "text"]).sort_values(["feed_day", "accession", "type"]); old = {w for w in want if any(w == s for s in seen)}
        print(len(near), "days read,", len(seen), "filings,", len(want), "wanted,", round(time.time() - t0), "seconds"); d["chars"] = d.text.str.len()
        res = d[d["items"].str.contains(r"2\.02|\b12\b") | ((d.filed < "2004-09-01") & d.type.str.upper().str.startswith("EX-99"))]; keep = d[d.accession.isin(res.accession)]; keep.to_csv(OUT + f"{T}.csv.xz", index=False)
        print(keep[keep.type.str.upper().str.startswith("EX-99")][["filed", "period", "items", "type", "description", "chars"]].to_string())
    if sys.argv[1] in ("all", "tech", "other"):
        import pyarrow as pa, pyarrow.parquet as pq
        from huggingface_hub import HfFileSystem
        fs = HfFileSystem(); y0, y1 = sys.argv[2], sys.argv[3]; t0 = time.time(); mine = [d for d in days if y0 <= d[:4] <= y1]; done = [0]; SEA = os.environ.get("SEASON", "")          # SEASON=1: only the four busy stretches of the year, SEASON=2: the other days
        busy = lambda d: any(lo <= d[4:] <= hi for lo, hi in (("0118", "0305"), ("0414", "0512"), ("0714", "0812"), ("1014", "1112"))); mine = [d for d in mine if not SEA or busy(d) == (SEA == "1")]; TAG = {"": "", "1": "_busy", "2": "_quiet"}[SEA]

        def one(day):
            """Look at who filed first (small), then open only the pieces of the day's file with our companies in them."""
            keep_ = f"/tmp/feed_{KIND}/{day}.json"; os.makedirs(os.path.dirname(keep_), exist_ok=True)          # every finished day is kept, so a stopped run goes on where it was
            if os.path.exists(keep_): return [tuple(x) for x in json.load(open(keep_))]
            for n in range(6):
                try:
                    out = []
                    with fs.open(f"datasets/{N}/{at[day]}", block_size=2 ** 20, cache_type="readahead") as h:
                        f = pq.ParquetFile(h, pre_buffer=False); who = f.read(columns=["cik", "ciks", "form_type"]).to_pylist(); hit = [i for i, r in enumerate(who) if r["form_type"] in ("8-K", "8-K/A") and (r["cik"] in WHO or any(c in WHO for c in r["ciks"] or []))]; lo = 0
                        for g in range(f.num_row_groups):
                            hi = lo + f.metadata.row_group(g).num_rows; own = [i - lo for i in hit if lo <= i < hi]; lo = hi
                            if not own: continue
                            need, at0 = set(own), 0
                            for bt in f.iter_batches(batch_size=8, row_groups=[g], columns=["accession", "form_type", "cik", "ciks", "filed_date", "period", "documents"], use_threads=False):
                                k = [i - at0 for i in range(at0, at0 + bt.num_rows) if i in need]; at0 += bt.num_rows
                                for i in k:
                                    b1 = bt.slice(i, 1); D1 = b1.column("documents").flatten(); ty = [str(x).upper() for x in D1.field("type").to_pylist()]; bi = D1.field("is_binary").to_pylist(); docs = [dict(type=D1.field("type")[n].as_py(), description=D1.field("description")[n].as_py(), filename=D1.field("filename")[n].as_py(), text=D1.field("text")[n].as_py()) for n in range(len(ty)) if ty[n].startswith(("EX-99", "8-K")) and not bi[n]]; docs = [x for x in docs if x["text"]]
                                    r = {n: b1.column(n)[0].as_py() for n in ("accession", "form_type", "cik", "ciks", "filed_date", "period")}; t = WHO.get(r["cik"]) or next(WHO[c] for c in r["ciks"] if c in WHO); cover = " ".join(words(x["text"]) for x in docs if str(x["type"]).upper().startswith("8-K")); items = sorted(set(re.findall(r"(?i)\bitem\s+(\d{1,2}(?:\.\d\d)?)", cover))); filed = str(r["filed_date"])
                                    if not ("2.02" in items or (filed < "2004-09-01" and set(items) & {"12", "9", "5", "7"})): continue
                                    out += [(t, r["accession"], r["form_type"], filed, r["period"], day, " ".join(items), x["type"], x["description"], x["filename"], words(x["text"])) for x in docs]
                                del bt
                                if at0 > max(own): break
                    json.dump(out, open(keep_ + '.part', 'w'), default=str); os.replace(keep_ + '.part', keep_)
                    done[0] += 1
                    if done[0] % 50 == 0: print(done[0], "of", len(mine), day, round(time.time() - t0), "seconds", flush=True)
                    return out
                except Exception as e:
                    err = repr(e)[:200]; time.sleep(15 * (n + 1))
            print("gave up", day, err, flush=True); return []
        with ThreadPoolExecutor(int(os.environ.get("HANDS", 5))) as ex:
            rows = [z for x in ex.map(one, mine) for z in x]
        d = pd.DataFrame(rows, columns=["ticker", "accession", "form", "filed", "period", "feed_day", "items", "type", "description", "filename", "text"]).drop_duplicates(["accession", "type", "filename"]).sort_values(["ticker", "feed_day", "accession", "type"])
        if TECH: d = d[d.type.str.upper().str.startswith("EX-99")].copy(); d["letters"] = d.text.str.len(); d["text"] = d.text.str[:30000]
        d.to_csv(OUT + f"{KIND}_{y0}_{y1}{TAG}.csv.xz", index=False); e = d[d.type.str.upper().str.startswith("EX-99")]
        print(len(d), round(os.path.getsize(OUT + f"{KIND}_{y0}_{y1}{TAG}.csv.xz") / 1e6, 1), "MB"); print(e.groupby("ticker").agg(releases=("accession", "nunique"), first=("filed", "min"), last=("filed", "max"), letters=("text", lambda s: int(s.str.len().median()))).to_string())
    if sys.argv[1] == "more":
        T, d0, d1 = sys.argv[2:5]; ck = ", ".join(f"'{c}'" for c, t in WHO.items() if t == T); a = pd.read_csv(OUT + "list.csv", dtype=str); a = a[(a.ticker == T) & a.day.between(d0, d1)]; b = pd.read_csv(OUT + "recent.csv", dtype=str); b = b[(b.ticker == T) & b.feed_day.between(d0, d1)]; near = set(b.feed_day)
        if len(sys.argv) > 5 and sys.argv[5] == "season": near |= set(x for x in days if d0 <= x <= d1 and any(lo <= x[4:] <= hi for lo, hi in (z.split("-") for z in sys.argv[6:])))      # only the weeks in which it reports: "season 0225-0312 0520-0610"
        elif len(sys.argv) > 5: near |= set(x for x in days if d0 <= x <= d1)
        for d in set(a.day):
            i = next((n for n, x in enumerate(days) if x >= d), None); near |= set(days[i:i + 2]) if i is not None else set()
        with ThreadPoolExecutor(5) as ex:
            got = [z for x in ex.map(lambda d: day_rows(d, ck), sorted(near)) for z in x]
        rows = []
        for acc, form, filed, period, feed, docs in got:
            for x in docs or []:
                if x["text"] and not x["is_binary"] and str(x["type"]).upper().startswith("EX-99"):
                    w = words(x["text"])
                    if re.search(r"(?i)results|earnings", w[:3000]): rows.append((T, acc, form, filed, period, feed, "2.02?", x["type"], x["description"], x["filename"], w))
        d = pd.DataFrame(rows, columns=["ticker", "accession", "form", "filed", "period", "feed_day", "items", "type", "description", "filename", "text"]).drop_duplicates(["accession", "type", "filename"]).sort_values("feed_day"); d.to_csv(OUT + f"text_more_{T}.csv.xz", index=False); print(len(near), "days", len(got), "filings"); print(d.assign(n=d.text.str.len(), h=d.text.str[:90])[["filed", "type", "n", "h"]].to_string())
