"""Who do developers and tech people talk about? Every Hacker News post and comment since 2010, from an open copy (Hugging Face open-index/hacker-news, license ODC-BY; source: Hacker News). No text is kept, only counts by month.
SAVES in data/long: hn_names.csv.xz  (month, name, form: "Upper" if written with a capital, "lower" if not; people = different writers, posts = posts and comments)
                    hn_words_{years}.csv.xz (month, word, people): every word of 3+ letters used by 40 or more people that month, to see new words coming up
                    hn_months.csv (month, people, posts): for shares"""
import os, sys, glob, time
import duckdb, pandas as pd
from huggingface_hub import HfApi, hf_hub_download
OUT = os.path.join("data", "long", "")
REPO = "open-index/hacker-news"
files = sorted(f for f in HfApi().list_repo_files(REPO, repo_type="dataset") if f.startswith("data/") and f.endswith(".parquet"))
files = [f for f in files if os.path.basename(f)[:4].isdigit() and os.path.basename(f)[:7] >= "2010-01"]
SINCE = os.environ.get("SINCE")                         # "2026-10": only these months, for the weekly job (collector/slow.py): one small file, *all* = everybody
if SINCE:
    files = [f for f in files if os.path.basename(f)[:7] >= SINCE]
print(len(files), files[:2], files[-2:])
names = pd.read_csv(OUT + "names.csv", dtype=str)[["name", "words"]]
db = duckdb.connect(); db.execute("set threads=4"); db.execute("set memory_limit='11GB'"); db.register("nm", names); db.execute("create table n as select name, words::int w from nm")
N, W, T = [], [], []
first = True
for f in files:
    t0 = time.time(); m = os.path.basename(f)[:7]
    p = hf_hub_download(REPO, f, repo_type="dataset", local_dir="hn")
    if first:
        print(db.execute(f"describe select * from '{p}'").df()[["column_name", "column_type"]].to_string()); first = False
    db.execute(f"""create or replace temp table t as select id, "by" as who, regexp_replace(regexp_replace(coalesce(title,'') || ' . ' || coalesce(text,''), '<a [^>]*>|https?://\\S+|<[^>]+>', ' ', 'g'), '&[#a-z0-9]+;', ' ', 'g') as x
        from '{p}' where "by" is not null and coalesce(title, text) is not null""")
    T.append((m, *db.execute("select count(distinct who), count(*) from t").fetchone()))
    db.execute("create or replace temp table k as select id, who, unnest(l) as g, generate_subscripts(l, 1) as i from (select id, who, regexp_extract_all(x, '[A-Za-z0-9]+') as l from t)")
    db.execute("create or replace temp table g3 as select id, who, g a, lead(g) over w b, lead(g, 2) over w c from k window w as (partition by id order by i)")
    a = db.execute("""with u as (select who, id, a as s, 1 as w from g3 union all select who, id, a || ' ' || b, 2 from g3 where b is not null union all select who, id, a || ' ' || b || ' ' || c, 3 from g3 where c is not null)
        select n.name, case when regexp_matches(u.s, '^[A-Z0-9]') then 'Upper' else 'lower' end as form, count(distinct who) people, count(distinct id) posts from u join n on lower(u.s) = n.name and u.w = n.w group by 1, 2""").df()
    a.insert(0, "month", m); N.append(a)
    b = db.execute("select lower(g) as word, count(distinct who) people from k where length(g) between 3 and 24 and not regexp_matches(g, '^[0-9]+$') group by 1 having count(distinct who) >= 40").df()
    b.insert(0, "month", m); W.append(b)
    os.remove(p)
    if m.endswith("-01") or m.endswith("-07"): print(m, T[-1], len(a), len(b), round(time.time() - t0), "s", flush=True)
if SINCE:
    pd.concat([*N, pd.DataFrame([(m, "*all*", "", a, b) for m, a, b in T], columns=["month", "name", "form", "people", "posts"])]).to_csv("talk_new.csv", index=False)
    sys.exit()
pd.concat(N).to_csv(OUT + "hn_names.csv.xz", index=False)
w = pd.concat(W); w["y"] = w.month.str[:4].astype(int)
for lo, hi in ((2010, 2013), (2014, 2017), (2018, 2020), (2021, 2023), (2024, 2026)):
    w[(w.y >= lo) & (w.y <= hi)].drop(columns="y").to_csv(OUT + f"hn_words_{lo}_{hi}.csv.xz", index=False)
pd.DataFrame(T, columns=["month", "people", "posts"]).to_csv(OUT + "hn_months.csv", index=False)
print("saved", len(w))
