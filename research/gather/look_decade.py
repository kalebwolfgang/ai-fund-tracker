"""Can the tests go back to 2010, with companies that are gone? Looks only, saves nothing."""
import glob
import duckdb
from huggingface_hub import HfApi, snapshot_download
api = HfApi(); db = duckdb.connect(); run = lambda q: print(db.execute(q).df().to_string())
i = api.dataset_info("XOOMAR/sec-fails-to-deliver", files_metadata=True)
print([(f.rfilename, round((f.size or 0) / 1e6, 1)) for f in i.siblings][:40], i.card_data.get("license") if i.card_data else None)
snapshot_download("XOOMAR/sec-fails-to-deliver", repo_type="dataset", local_dir="f", allow_patterns=["*.csv", "*.gz", "*.parquet"])
files = [p for p in glob.glob("f/**/*", recursive=True) if p.endswith((".csv", ".csv.gz"))]
F = f"read_csv({files}, all_varchar=true, header=true)"
run(f"""select substr(settlement_date, 1, 4) y, count(*) n, count(distinct settlement_date) as n_days, count(distinct cusip) cusips, count(distinct symbol) symbols, avg((try_cast(price as double) > 0)::int) priced from {F} group by 1 order by 1""")
snapshot_download("ZipLime/security-master", repo_type="dataset", local_dir="w2", allow_patterns=["data/issuers/*", "data/identifiers/*", "data/cusip_map/*"])
I, C = "read_parquet('w2/data/identifiers/*.parquet')", "read_parquet('w2/data/cusip_map/*.parquet')"
run(f"describe select * from {C}"); run(f"select kind, count(*) n, min(valid_from) a, max(valid_to) b, count(distinct cik) ciks from {I} group by 1")
db.execute(f"create table f as select try_cast(settlement_date as date) d, upper(cusip) cusip, regexp_replace(upper(symbol), '[^A-Z0-9]', '', 'g') symbol, description, try_cast(price as double) p from {F}")
for y in (2011, 2014, 2018):
    print(y); run(f"""with s as (select cusip, any_value(symbol) symbol, count(distinct d) as n_days, median(p) as p from f where year(d) = {y} group by 1 having count(distinct d) >= 60 and median(p) >= 5)
      select count(*) stocks_60days, avg((cusip in (select cusip from {C} where cik is not null))::int) by_cusip, avg((symbol in (select value from {I} where kind = 'ticker' and valid_from <= date '{y}-12-31' and valid_to >= date '{y}-01-01'))::int) by_ticker from s""")
for r in ("ZipLime/company-fundamentals", "ZipLime/insider-trading", "ZipLime/institutional-portfolio-13f"):
    n = {}
    for f in api.dataset_info(r, files_metadata=True).siblings:
        k = "/".join(f.rfilename.split("/")[:3]) if f.rfilename.startswith("data") else ""
        n[k] = n.get(k, 0) + (f.size or 0) / 1e6
    print(r, {k: round(v) for k, v in sorted(n.items()) if k and ("wide" in k or "holdings" in k or "transactions" in k or "changes" in k or "moves" in k)})
