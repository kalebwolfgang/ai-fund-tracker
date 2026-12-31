"""Who do developers and tech people talk about? Every Hacker News post and comment since 2010, from an open copy (Hugging Face adhikasp/hackernews, license ODC-BY, new every day; source: Hacker News. Until Dec 30, 2026 open-index/hacker-news, which stopped on Aug 23, 2026). No text is kept, only counts by month.
SAVES in data/long: hn_talk.csv.xz  (names of talk_ask.csv: month, name, form: "Upper" if written with a capital, "lower" if not; people = different writers, posts = posts and comments)
                    hn_talk_months.csv (month, people, posts): for shares
hn_names.csv.xz, hn_months.csv: the same from the old copy to Aug 2026, kept because the choice of names for the news was made with it."""
import os, sys, glob, time
import duckdb, pandas as pd
from huggingface_hub import HfApi, hf_hub_download
OUT = os.path.join("data", "long", "")
import re
REPO = "adhikasp/hackernews"
month = lambda f: "{}-{:02d}".format(*map(int, re.search(r"year=(\d+)/month=(\d+)/", f).groups()))
files = sorted(f for f in HfApi().list_repo_files(REPO, repo_type="dataset") if re.search(r"year=\d+/month=\d+/.*\.parquet$", f))
files = sorted((f for f in files if month(f) >= "2010-01"), key=month)
SINCE = os.environ.get("SINCE")                         # "2026-10": only these months, for the weekly job (collector/slow.py): one small file, *all* = everybody
if SINCE:
    files = [f for f in files if month(f) >= SINCE]
PART = sys.argv[1:3]                                    # "2010-01 2013-12": only these months, saved as a part, so that several machines can share the work; "join" puts the parts together
if PART == ["join"]:
    for name, by in (("hn_talk", ["month", "name", "form"]), ("hn_talk_months", ["month"])):
        end = ".csv.xz" if name == "hn_talk" else ".csv"; ps = sorted(glob.glob(OUT + name + "_part_*")); x = pd.concat([pd.read_csv(q, keep_default_na=False) for q in ps]).drop_duplicates(by).sort_values(by); x.to_csv(OUT + name + end, index=False); [os.remove(q) for q in ps]; print(name, len(x), x.month.min(), x.month.max(), x.month.nunique())
    sys.exit()
if PART:
    files = [f for f in files if PART[0] <= month(f) <= PART[1]]
print(len(files), files[:2], files[-2:])
names = pd.read_csv(OUT + "talk_ask.csv", dtype=str, keep_default_na=False)[["name", "words"]]
db = duckdb.connect(); db.execute("set threads=4"); db.execute("set memory_limit='11GB'"); db.register("nm", names); db.execute("create table n as select name, words::int w from nm")
N, T = [], []
first = True
for f in files:
    t0 = time.time(); m = month(f)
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
    os.remove(p)
    if m.endswith("-01") or m.endswith("-07"): print(m, T[-1], len(a), round(time.time() - t0), "s", flush=True)
if SINCE:
    pd.concat([*N, pd.DataFrame([(m, "*all*", "", a, b) for m, a, b in T], columns=["month", "name", "form", "people", "posts"])]).to_csv("talk_new.csv", index=False)
    sys.exit()
tail = f"_part_{PART[0]}" if PART else ""
pd.concat(N).to_csv(OUT + f"hn_talk{tail}.csv.xz", index=False)
pd.DataFrame(T, columns=["month", "people", "posts"]).to_csv(OUT + f"hn_talk_months{tail}.csv", index=False)
print("saved", len(N))
