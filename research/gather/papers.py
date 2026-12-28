"""Whose tools do scientists use? Europe PMC, the open index of life-science papers with their full text: how many papers of each quarter name a company in their METHODS section, where the tools and materials are listed (Dec 28, 2026).
Its service is free, for any use, no key, up to 10 questions a second; this asks at most 9. Only counts are kept.
EVERY name of data/long/names.csv is asked once for all years (`papers.py all`); those with 60 papers or more that are not everyday words are then asked by quarter from 2010 (`papers.py`).
SAVES data/long/paper_names.csv.xz: quarter, name, papers; and paper_totals.csv: quarter, papers with a methods section. `quarter` is when the paper first came out online or in print."""
import os, sys, time, threading, queue
import pandas as pd, requests
OUT = os.path.join("data", "long", "")
URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
s = requests.Session(); s.headers["User-Agent"] = "ai-fund-tracker research (github.com/kalebwolfgang/ai-fund-tracker)"
lock, last = threading.Lock(), [0.]


def ask(q):
    for n in range(6):
        with lock:
            w = last[0] + 1 / 9 - time.time()
            if w > 0: time.sleep(w)
            last[0] = time.time()
        try:
            r = s.get(URL, params={"query": q, "format": "json", "pageSize": 1, "resultType": "idlist", "synonym": "false"}, timeout=60)
            if r.status_code == 200: return int(r.json()["hitCount"])
            if r.status_code in (403, 429): time.sleep(60)
        except Exception: pass
        time.sleep(3 * (n + 1))
    return None


def many(jobs):
    out, q = {}, queue.Queue()
    for j in jobs: q.put(j)
    def work():
        while True:
            try: k, x = q.get_nowait()
            except queue.Empty: return
            out[k] = ask(x)
            if len(out) % 2000 == 0: print(len(out), "of", len(jobs), flush=True)
    t = [threading.Thread(target=work) for _ in range(20)]
    [x.start() for x in t]; [x.join() for x in t]
    return out


Q = [f"{y}-Q{k}" for y in range(2010, 2027) for k in range(1, 5)]
end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
when = lambda q: f"FIRST_PDATE:[{q[:4]}-{int(q[-1]) * 3 - 2:02}-01 TO {q[:4]}-{end[int(q[-1])]}]"
print("try:", ask('METHODS:"illumina"'), ask('METHODS:"nvidia"'), ask('METHODS:"zzqqxx"'), ask('METHODS:"nvidia" AND ' + when("2018-Q2")))
tot = many([(q, "METHODS:* AND " + when(q)) for q in Q] + [("the " + q, 'METHODS:"the" AND ' + when(q)) for q in Q])
pd.DataFrame([(q, tot[q], tot["the " + q]) for q in Q], columns=["quarter", "papers", "papers_the"]).to_csv(OUT + "paper_totals.csv", index=False); print(tot)
names = pd.read_csv(OUT + "names.csv", dtype=str).name.drop_duplicates().tolist()
if sys.argv[1:] == ["all"]:                                    # step 1: every name once, all years
    a = many([(n, f'METHODS:"{n}"') for n in names])
    d = pd.DataFrame([(n, a[n]) for n in names], columns=["name", "papers"]).sort_values("papers", ascending=False)
    d.to_csv(OUT + "paper_all_years.csv", index=False); print(d.head(60).to_string(), (d.papers >= 60).sum()); sys.exit()
ask_ = pd.read_csv(OUT + "paper_ask.csv")       # step 2: by quarter, only names that are not everyday words (made by research/talk.py from hn_names)
start = lambda q: f"{q[:4]}-{int(q[-1]) * 3 - 2:02}"            # only the quarters from 27 months before the stock's first price to its last
b = many([((r["name"], q), f'METHODS:"{r["name"]}" AND {when(q)}') for r in ask_.to_dict("records") for q in Q if r["first"][:7] <= start(q) <= r["last"][:7]])
pd.DataFrame([(q, n, v) for (n, q), v in b.items() if v], columns=["quarter", "name", "papers"]).sort_values(["name", "quarter"]).to_csv(OUT + "paper_names.csv.xz", index=False)
print("saved", len(b), "missing", sum(v is None for v in b.values()))
