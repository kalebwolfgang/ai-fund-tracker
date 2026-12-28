"""What company insiders bought and sold on the open market (SEC Form 4), for testing ideas. One time, by hand:
GitHub > Actions > Research data > script: insiders. Plain Python and SQL, no AI.

WHERE FROM. Public domain SEC filings. The SEC turns away GitHub's machines, so this reads an open copy (Apache 2.0):
  https://huggingface.co/datasets/ZipLime/insider-trading

SAVES in data/outside/, for the companies in results_companies.csv, reports from 2017 on:
  insider_buys.csv.xz           every open-market buy (code P), one line each as filed
  insider_sales_{year}.csv.xz   open-market sales (code S), added up per report, person and day, because one sale is often split in dozens of lines
      public    the minute the SEC published it, New York time. Use this for tests, never `traded`
      plan      1 = sold or bought on a schedule set long before (rule 10b5-1), 0 = the report says not, blank = not known (the box exists since April 2023)
      status    original, or how a correction (4/A) changes an earlier line. An earlier line is never rewritten
      flags     what looked wrong in the filing, like a mistyped price. Check it before adding up dollars
Grants, options, gifts and shares held back for tax aren't in here: nobody chose to buy or sell.
"""
import os

import duckdb
import pandas as pd
from huggingface_hub import snapshot_download

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "outside")
years = range(2017, 2027)
snapshot_download("ZipLime/insider-trading", repo_type="dataset", local_dir="w4", allow_patterns=[f"data/transactions/knowledge_year={y}/*" for y in years])
db = duckdb.connect()
db.execute("set timezone='America/New_York'")
m = pd.read_csv(os.path.join(OUT, "results_companies.csv"), dtype=str)
db.register("m", m[["cik"]].drop_duplicates())
stocks = pd.DataFrame({"t": sorted({t.replace("/", "").replace(".", "").replace("-", "") for t in m.ticker} |
                                   {t.replace("/", "").replace(".", "").replace("-", "") for t in pd.read_csv(os.path.join(OUT, "companies.csv"), keep_default_na=False).ticker})})
db.register("s", stocks)
db.execute("""create table t as select strftime(knowledge_date, '%Y-%m-%d %H:%M') public, transaction_date traded, issuer_cik cik, ticker, issuer_name company, insider_cik person, insider_name name,
                 case when is_director then 'director ' else '' end || case when is_officer then 'officer ' else '' end || case when is_ten_percent_owner then 'owner10 ' else '' end || case when is_other then 'other' else '' end roles,
                 officer_title title, transaction_code code, acquired_disposed way, shares, price, transaction_value usd, shares_owned_after owned_after, ownership_type direct, is_10b5_1 plan, amendment_status status,
                 array_to_string(quality_flags, ' ') flags, reporting_owner_count people, accession_number report, filing_transaction_index line, knowledge_estimated guess
               from read_parquet('w4/data/transactions/*/*/*.parquet', hive_partitioning=false, union_by_name=true)
               where transaction_code in ('P', 'S') and not coalesce(is_derivative, false) and (issuer_cik in (select cik from m) or regexp_replace(upper(ticker), '[^A-Z0-9]', '', 'g') in (select t from s))""")
db.execute("delete from t where public < '2017'")
print("lines", db.execute("select code, count(*), count(distinct cik), min(public), max(public), sum(guess::int) from t group by 1").fetchall())
save = lambda x, name: (x.to_csv(os.path.join(OUT, name), index=False, lineterminator="\n", float_format="%.10g", compression={"method": "xz", "preset": 9}),
                        print(name, len(x), round(os.path.getsize(os.path.join(OUT, name)) / 1e6, 2), "MB"))
day = lambda x: x.assign(traded=pd.to_datetime(x.traded, errors="coerce").dt.strftime("%Y-%m-%d"), roles=x.roles.str.strip(), plan=x.plan.map({True: "1", False: "0"}))
save(day(db.execute("select * exclude (code, guess) from t where code = 'P' order by public, report, line").df()), "insider_buys.csv.xz")
for y in years:
    save(day(db.execute(f"""select public, traded, cik, any_value(ticker) ticker, person, any_value(name) as "name", any_value(roles) roles, any_value(title) title, sum(shares) shares, sum(usd) / nullif(sum(shares) filter (usd is not null), 0) price,
                 sum(usd) usd, arg_max(owned_after, line) owned_after, any_value(direct) direct, plan, status, string_agg(distinct nullif(flags, ''), ' ') flags, any_value(people) people, count(*) lines, report
               from t where code = 'S' and public[1:4] = '{y}' group by public, traded, cik, person, plan, status, report order by public, report""").df()), f"insider_sales_{y}.csv.xz")
print(db.execute("""select public[1:4] y, count(*) filter (code='P') buys, count(distinct cik) filter (code='P') companies_bought, count(distinct report) filter (code='P') buy_reports, count(*) filter (code='S') sales, count(distinct cik) filter (code='S') companies_sold,
                    median(date_diff('day', traded, public[1:10]::date)) filter (code='P') days_late, quantile_cont(date_diff('day', traded, public[1:10]::date), .9) filter (code='P') days_late_9in10 from t group by 1 order by 1""").df().to_string())
p = db.execute("select public[1:7] mo, count(*) filter (code='P') buys, count(*) filter (code='S') sales from t group by 1 order by 1").df()
print("months", len(p), "| fewest buys in a month", p.nsmallest(5, "buys").to_string()); print(p.tail(7).to_string())
print("flags", db.execute("select flags, count(*) from t where code='P' group by 1 order by 2 desc limit 12").fetchall())
print("status", db.execute("select status, count(*) from t group by 1 order by 2 desc").fetchall())
