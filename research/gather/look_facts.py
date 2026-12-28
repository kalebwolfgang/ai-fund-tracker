"""Looks at the as-filed table for foreign companies (ifrs tags). Saves nothing."""
import duckdb
from huggingface_hub import snapshot_download
snapshot_download("ZipLime/company-fundamentals", repo_type="dataset", local_dir="w1", allow_patterns=["data/facts/knowledge_quarter=2024q[12]/*", "data/filings/knowledge_quarter=2024q[12]/*"])
db = duckdb.connect(); F = "read_parquet('w1/data/facts/*/*.parquet')"
print(db.execute(f"describe select * from {F}").df()[["column_name", "column_type"]].to_string()); print(db.execute(f"select * from {F} where tag ilike 'Revenue' limit 3").df().T.to_string())
print(db.execute(f"select tag, count(*) n, count(distinct f.cik) c from {F} f join read_parquet('w1/data/filings/*/*.parquet') l using (accession_number) where l.form in ('20-F','40-F','6-K') group by 1 order by 3 desc limit 90").df().to_string())
print(db.execute("select form, count(*) n, count(distinct cik) c from read_parquet('w1/data/filings/*/*.parquet') group by 1 order by 2 desc limit 12").df().to_string())
print(db.execute("select company_name, form, period_end, accepted_at from read_parquet('w1/data/filings/*/*.parquet') where company_name ilike any (['TAIWAN SEMI%','ASTRAZENECA%','AGNICO%','NOVO NORDISK%','SAP SE%','SHELL PLC%','NU HOLD%'])").df().to_string())
