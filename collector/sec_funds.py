"""Seven years of what every US mutual fund and ETF held, boiled down to small files for testing ideas.

By hand (GitHub: Actions > SEC fund history > Run workflow), and once a quarter only for the number of active
managers that own each stock (collector/managers.py), which the pretend account uses.

WHERE IT COMES FROM. Every US fund reports its holdings to the SEC on Form N-PORT; the report for the last month
of the fund's quarter becomes public about 60 days later. The SEC's own files are public domain, but the SEC turns
away GitHub's machines, so this reads an open copy of them (Apache 2.0 license, with fingerprints of the SEC files):
https://huggingface.co/datasets/ZipLime/fund-holdings-nport

WHAT IT SAVES in data/sec_funds/ (each a packed .csv.xz):
  moves     US-traded stock x month the reports became public x kind of fund: funds holding it, and how many bought it new,
            bought more, cut or sold out BY CHOICE, plus the points of the fund that moved
  areas     area x month x kind of fund: how many funds moved money into or out of the area by choice
  members   area x quarter x stock: average weight in that area's own topic funds (what the area was made of then)
  prices    stock x month end: price per share, from the funds' own reports (so failed companies are in here too)
  reports   month x kind of fund: how many reports became public
  stocks    stock ID (CUSIP, or ISIN abroad), name, ticker

NO HINDSIGHT. "month" is always the month the report was FILED, when anyone could first read it. Only a report's first
version is used, never a later correction. An area is made of what its topic funds held in reports already public.

BY CHOICE. A fund that takes in money buys a little of everything; the typical (median) change in share counts between
two reports, about 3 months apart, is taken out first. Splits are taken out too. A change under 5% isn't counted. A
stock whose ID disappears everywhere (bought out, renamed) isn't "sold", and one nobody reported before isn't "bought
new" (a new ID after a merger or a rename looks the same as a stock market debut, so both are left out).

KINDS. index: the name says so, or it has 150+ stocks and 90%+ of them move together. topic: the name says it can only own one area.
active: everything else. Plain Python and SQL, no AI.
"""
import glob
import os
import sys

import duckdb

REPO = "ZipLime/fund-holdings-nport"
WORK, OUT = "sec_work", os.path.join("data", "sec_funds")
AREAS = [       # first match wins; (area, pattern in the fund's name, not in the name)
    ("Cybersecurity", r"cyber|\bhack\b", ""),
    ("Semiconductors", r"semiconductor|\bchips?\b|\bdram\b|memory", "blue chip"),
    ("Nuclear and uranium", r"nuclear|uranium", ""),
    ("Solar, wind and clean energy", r"solar|\bwind\b|clean|renewable|alternative energy|green energy|climate|hydrogen|low carbon|decarbon", ""),
    ("Batteries, EVs and lithium", r"lithium|batter|electric vehicle|\bev\b|autonomous|self-driving|mobility", ""),
    ("Robots and AI", r"robot|artificial intel|\bai\b|automation|machine learning", ""),
    ("Cloud and software", r"cloud|software|\bsaas\b", ""),
    ("Internet and social", r"internet|social media|e-commerce|online|digital (age|consumer)|communication", ""),
    ("Crypto and blockchain", r"blockchain|crypto|bitcoin|digital asset|digital transformation", ""),
    ("Fintech", r"fintech|financial tech|digital payment|mobile payment", ""),
    ("Space, defense and aerospace", r"aerospace|defense|defence|\bspace\b|drone", "defensive"),
    ("Biotech and genomics", r"biotech|genom|genetic|gene therap|immuno|biopharm", ""),
    ("Health care", r"health|medical|pharma|life science", ""),
    ("Gold and silver miners", r"gold|silver|precious metal|junior miner", "goldman|golden"),
    ("Metals and mining", r"copper|metals|mining|miners|steel|rare earth|natural resource|materials", ""),
    ("Oil and gas", r"\boil\b|\bgas\b|energy|mlp|pipeline|midstream|exploration", ""),
    ("Banks and financials", r"bank|financial|insurance|broker|capital markets", ""),
    ("Homebuilders", r"homebuild|home construction|housing", ""),
    ("Real estate", r"real estate|reit|realty|property", ""),
    ("Utilities", r"utilit", ""),
    ("Infrastructure and power grid", r"infrastructure|smart grid|electrif|power", "powershares|empower"),
    ("Video games and esports", r"gaming|esports|video game|betting|casino", ""),
    ("Cannabis", r"cannabis|marijuana|\bweed\b", ""),
    ("Travel and airlines", r"airline|travel|jets|leisure", ""),
    ("Retail and consumer", r"retail|consumer|staples|discretionary|food|restaurant", ""),
    ("Transport", r"transport|shipping|logistics", ""),
    ("Industrials", r"industrials?\b", "dow jones"),
    ("Water", r"\bwater\b", ""),
    ("Farming", r"agri|farm|timber", ""),
    ("China", r"china|chinese", "ex-china|ex china"),
    ("Technology", r"technolog|\btech\b|\binnovat|disrupt|next gen", ""),
]
INDEX = (r"index|\bs&p\b|russell|nasdaq|msci|ftse|dow jones|\bcrsp\b|ishares|\bspdr\b|select sector|proshares|direxion|total (stock|market|international)|"
         r"equal weight|\d{3,4}( |$)|velocityshares|wisdomtree|first trust.*alphadex")


def download():
    from huggingface_hub import snapshot_download
    return snapshot_download(REPO, repo_type="dataset", allow_patterns=["data/holdings/*", "data/filings/*", "data/quarters/*"], local_dir=WORK, max_workers=6)


def q(text):
    return "'" + text.replace("'", "''") + "'"


def main(save):
    os.makedirs(WORK, exist_ok=True)
    download()
    db = duckdb.connect(os.path.join(WORK, "x.db"))
    db.execute("set memory_limit='12GB'; set preserve_insertion_order=false; set temp_directory='sec_work/tmp'")
    run = db.execute
    area = "case " + " ".join(f"when regexp_matches(nm, {q(p)}) " + (f"and not regexp_matches(nm, {q(no)}) " if no else "") + f"then {q(a)}" for a, p, no in AREAS) + " end"
    run(f"""create table f as with a as (
              select coalesce(series_id, registrant_cik) sid, lower(coalesce(series_name, registrant_name)) nm, report_date d, filed_date filed, net_assets na, accession_number acc,
                     row_number() over (partition by coalesce(series_id, registrant_cik), report_date order by filed_date, accession_number) v
              from read_parquet('{WORK}/data/filings/*/*.parquet') where net_assets > 0)
            select row_number() over () rid, sid, nm, d, filed, na, acc, regexp_matches(nm, {q(INDEX)}) idx, {area} area from a where v = 1""")
    print("reports", run("select count(*), count(distinct sid), min(d), max(d), min(filed), max(filed) from f").fetchone())
    # Many funds report a company registered abroad (Royal Caribbean, Accenture, Shopify) only by its foreign ISIN, others by
    # its CUSIP. The reports that give both say which belong together, so every fund counts under the one CUSIP.
    run(f"""create table both_ids as select isin, cusip from (
              select isin, upper(cusip) cusip, count(*) n, sum(count(*)) over (partition by isin) total, row_number() over (partition by isin order by count(*) desc, upper(cusip)) best
              from read_parquet('{WORK}/data/holdings/*/*.parquet')
              where asset_category = 'EC' and regexp_full_match(isin, '[A-Z]{{2}}[0-9A-Z]{{10}}') and isin not like 'US%'
                and regexp_full_match(upper(cusip), '[0-9A-Z]{{9}}') and not regexp_full_match(cusip, '0+|9+') group by isin, upper(cusip))
            where best = 1 and n >= 5 and n >= 0.6 * total""")
    print("foreign IDs joined to a CUSIP", run("select count(*), count(distinct cusip) from both_ids").fetchone())
    os.makedirs(OUT, exist_ok=True)
    run(f"copy (select isin, cusip from both_ids order by 2, 1) to '{OUT}/joined.csv' (header)")
    run(f"""create table h as select f.rid, k, sum(balance) b, sum(value_usd) v, sum(percent_of_net_assets) p, any_value(x.nm) nm, any_value(x.tk) tk from (
              select accession_number acc, balance, value_usd, percent_of_net_assets, issuer_name nm, ticker tk,
                     case when regexp_full_match(upper(cusip), '[0-9A-Z]{{9}}') and not regexp_full_match(cusip, '0+|9+') then upper(cusip)
                          when regexp_full_match(isin, 'US[0-9A-Z]{{10}}') then substr(isin, 3, 9)
                          else coalesce((select b.cusip from both_ids b where b.isin = y.isin), isin) end k
              from read_parquet('{WORK}/data/holdings/*/*.parquet') y
              where asset_category = 'EC' and unit = 'NS' and payoff_profile = 'Long' and balance > 0 and value_usd > 0) x
            join f using (acc) where k is not null group by f.rid, k""")
    print("stock lines", run("select count(*), count(distinct k) from h").fetchone())
    run("""create table px as select k, d, median(v / b) p, count(*) n from h join f using (rid) group by all""")
    # each report next to the same fund's report from about three months before
    run("""create table pr as select * from (select rid, sid, d, lag(rid) over w rid0, lag(d) over w d0 from f window w as (partition by sid order by d))
           where rid0 is not null and d - d0 between 80 and 101""")
    print("report pairs", run("select count(*) from pr").fetchone())
    run("""create table c as select pr.rid, pr.d0, pr.d, h1.k, h0.b b0, h1.b b1, h1.v v1 from pr join h h1 on h1.rid = pr.rid join h h0 on h0.rid = pr.rid0 and h0.k = h1.k""")
    run("""create table sp as with r as (select k, d0, d, median(b1 / b0) r, count(*) n from c group by all having count(*) >= 3 and (median(b1 / b0) >= 1.35 or median(b1 / b0) <= 0.74)),
             s as (select unnest([1.5,2,3,4,5,6,7,8,10,12,15,20,25,30,40,50]) x), t as (select x from s union all select 1 / x from s)
           select r.k, r.d0, r.d, arg_min(t.x, abs(ln(r.r / t.x))) x from r join px a on a.k = r.k and a.d = r.d0 join px b on b.k = r.k and b.d = r.d, t
           where abs(ln(r.r / t.x)) < 0.1 and abs(ln(b.p / a.p * t.x)) < 0.5 and abs(ln(b.p / a.p * t.x)) < abs(ln(b.p / a.p)) group by all""")
    # in a real split most funds' shares change by about the same number of times, give or take investors' money
    run("""delete from sp where not exists (select 1 from (select c.k, c.d0, c.d, avg(case when abs(b1 / b0 / sp.x - 1) < (case when sp.x between 0.6 and 1.6 then 0.08 else 0.2 end) then 1.0 else 0 end) same from c join sp using (k, d0, d) group by all) z
           where z.k = sp.k and z.d0 = sp.d0 and z.d = sp.d and z.same >= 0.55)""")
    print("splits", run("select count(*), count(distinct k) from sp").fetchone())
    run("""create table c2 as select c.*, b1 / (b0 * coalesce(sp.x, 1)) r from c left join sp on sp.k = c.k and sp.d0 = c.d0 and sp.d = c.d""")
    run("""create table g as select rid, median(r) g, count(*) n, avg(case when abs(r / m - 1) < 0.02 then 1.0 else 0 end) even from (select *, median(r) over (partition by rid) m from c2) group by rid""")
    run("""create table fund as with e as (select sid, median(even) even, max(n) n from g join f using (rid) group by sid), z as (select rid, sum(p) eq, count(*) cnt from h group by rid)
           select f.rid, f.sid, f.d, f.na, strftime(f.filed, '%Y-%m') mon, f.area, f.nm, g.g, case when f.idx or (e.even >= 0.9 and e.n >= 150) then 'index' when f.area is not null then 'topic' else 'active' end kind, f.area is not null topic
           from f join e using (sid) join z using (rid) left join g on g.rid = f.rid where z.eq >= 50 and z.cnt >= 15""")
    print("funds by kind", run("select kind, count(distinct sid), count(*) from fund group by 1 order by 1").fetchall())
    print("topic funds", run("select area, count(distinct sid) n, any_value(nm) from fund where area is not null group by 1 order by 2 desc").fetchall())
    # what each fund chose to do with each stock
    run("""create table born as select k, min(d) first, max(d) last from px where n >= 1 group by k""")
    run("""create table mv as
           select rid, k, 'x' what, r / g.g - 1 ch, v1 * (1 - g.g / r) usd from c2 join g using (rid) where g.n >= 10
           union all select pr.rid, h.k, 'new', null, h.v from pr join g on g.rid = pr.rid and g.n >= 10 join h on h.rid = pr.rid join born on born.k = h.k and born.first <= pr.d0
             where not exists (select 1 from h o where o.rid = pr.rid0 and o.k = h.k)
           union all select pr.rid, h.k, 'out', null, -h.v from pr join g on g.rid = pr.rid and g.n >= 10 join h on h.rid = pr.rid0 join born on born.k = h.k and born.last >= pr.d
             where not exists (select 1 from h o where o.rid = pr.rid and o.k = h.k)""")
    run("""create table mvf as select mv.*, fund.mon, fund.kind, fund.sid, usd / na * 100 pts from mv join fund using (rid)""")
    run("""create table moves as with hold as (select k, mon, kind, count(*) holders, sum(p) weight from h join fund using (rid) group by all),
             m as (select k, mon, kind, count(*) filter (what = 'new') n_new, count(*) filter (what = 'x' and ch > 0.05) n_up, count(*) filter (what = 'x' and ch < -0.05) n_down,
                          count(*) filter (what = 'out') n_out, sum(least(greatest(pts, -10), 10)) filter (what <> 'x' or abs(ch) > 0.05) pts from mvf group by all)
           select k, mon, kind, coalesce(holders, 0) holders, round(weight, 2) weight, coalesce(n_new, 0) n_new, coalesce(n_up, 0) n_up, coalesce(n_down, 0) n_down, coalesce(n_out, 0) n_out,
                  round(coalesce(pts, 0), 2) pts from hold full join m using (k, mon, kind)""")
    # US-traded stocks at least 10 funds held at some point (a CUSIP has 9 characters; stocks only traded abroad have a 12-character ISIN)
    run("create table keep as select k from (select k, mon, sum(holders) n from moves where length(k) = 9 group by all) group by k having max(n) >= 10")
    # what each area was made of, from its topic funds' reports filed that quarter
    run("""create table mem as with t as (select rid, area, year(strptime(mon, '%Y-%m')) || 'Q' || quarter(strptime(mon, '%Y-%m')) qt from fund where area is not null),
             n as (select area, qt, count(*) n from t group by all)
           select t.area, t.qt, h.k, round(sum(h.p) / any_value(n.n), 3) w, count(*) funds, any_value(n.n) of from t join h using (rid) join n on n.area = t.area and n.qt = t.qt
           group by all having sum(h.p) / any_value(n.n) >= 0.25""")
    # areas by month: a stock belongs to the areas whose topic funds held it in the quarter before
    run("""create table own as select area, k, w, strftime(strptime(substr(qt, 1, 4) || '-' || lpad(cast((cast(substr(qt, 6, 1) as int) * 3) as varchar), 2, '0'), '%Y-%m') + interval 1 month, '%Y') || 'Q' ||
                  quarter(strptime(substr(qt, 1, 4) || '-' || lpad(cast((cast(substr(qt, 6, 1) as int) * 3) as varchar), 2, '0'), '%Y-%m') + interval 1 month) qt from mem where w >= 0.5 and funds >= 2""")
    run("""create table am as with x as (select m.rid, m.sid, m.mon, m.kind, o.area, sum(least(greatest(m.pts, -10), 10)) pts from mvf m
               join own o on o.k = m.k and o.qt = year(strptime(m.mon, '%Y-%m')) || 'Q' || quarter(strptime(m.mon, '%Y-%m')) where m.what <> 'x' or abs(m.ch) > 0.05 group by all),
             e as (select h.rid, fund.mon, fund.kind, o.area, sum(h.p) w from h join fund using (rid) join own o on o.k = h.k and o.qt = year(strptime(fund.mon, '%Y-%m')) || 'Q' || quarter(strptime(fund.mon, '%Y-%m')) group by all)
           select e.area, e.mon, e.kind, count(*) own_it, round(avg(e.w), 3) avg_weight, count(*) filter (x.pts >= 0.5) f_in, count(*) filter (x.pts <= -0.5) f_out, count(*) filter (x.pts >= 2) f_in2,
                  count(*) filter (x.pts <= -2) f_out2, round(sum(coalesce(x.pts, 0)), 2) pts from e left join x on x.rid = e.rid and x.area = e.area group by all""")
    out = {
        "moves": "select k, mon, kind, holders, weight, n_new, n_up, n_down, n_out, pts from moves join keep using (k) order by k, kind, mon",
        "areas": "select * from am order by area, kind, mon",
        "members": "select area, qt, k, w, funds, of from mem order by area, k, qt",
        "prices": "select k, strftime(d, '%Y-%m-%d') d, cast(printf('%.5g', p) as double) p, n from px join keep using (k) order by k, d",
        "splits": "select k, strftime(d0, '%Y-%m-%d') d0, strftime(d, '%Y-%m-%d') d, round(x, 5) x from sp join keep using (k) order by k, d",
        "reports": "select mon, kind, count(*) reports, count(*) filter (rid in (select rid from g where n >= 10)) compared from fund group by all order by 1, 2",
        "stocks": "select k, mode(h.nm) name, mode(upper(tk)) ticker, max(d) last from h join f using (rid) join keep using (k) group by k order by k",
    }
    os.makedirs(OUT, exist_ok=True)
    for name, sql in out.items():
        x = run(sql).df()
        path = os.path.join(OUT, name + ".csv.xz")
        x.to_csv(path, index=False, lineterminator="\n", compression={"method": "xz", "preset": 9})
        print(f"\n{name}: {len(x)} rows, {os.path.getsize(path) / 1e6:.2f} MB")
        print(x.sample(min(4, len(x)), random_state=1).to_string())
    print("\nChecks")
    for t in ("NVDA", "RKLB", "CRWD", "SMCI"):
        print(t, run("select strftime(d,'%y-%m') , round(p,1) from px where k in (select k from h where upper(tk)=? group by k order by count(*) desc limit 1) order by d", [t]).fetchall()[::4])
    print("splits seen", run("select nm, d, x from (select sp.k, sp.d, x, (select mode(nm) from h where h.k = sp.k) nm from sp join (select k, max(n) n from px group by k) z on z.k = sp.k and z.n > 900) order by d limit 60").fetchall())
    if not save:
        print("trial run: nothing will be committed")


if __name__ == "__main__":
    main("save" in sys.argv)
