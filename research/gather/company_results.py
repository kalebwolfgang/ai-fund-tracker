"""Company results from quarterly and yearly SEC reports (10-Q, 10-K, 20-F, 40-F), for testing ideas. One time, by hand:
GitHub > Actions > Research data > script: company_results. Plain Python and SQL, no AI.

WHERE FROM. The SEC's own Financial Statement Data Sets (public domain). The SEC turns away GitHub's machines (checked
again Dec 27, 2026), so this reads an open copy, Apache 2.0, from the same maker as the fund reports used since Dec 24:
  https://huggingface.co/datasets/ZipLime/company-fundamentals    the numbers, with the minute each report became public
  https://huggingface.co/datasets/ZipLime/security-master         which SEC company number (CIK) had which ticker, and when

SAVES in data/outside/
  results_companies.csv     ticker, cik, SEC name, how it was matched (cusip or ticker), the days the SEC saw that ticker on it
  results_{year}.csv.xz     every number as first filed, by the year it became public. One row per report and period.
      public      the minute the SEC published it, New York time. Use this for tests, never `end`
      end, kind   last day of the period, and its length: quarter, half_year, nine_months, year (or instant, a balance date)
      form        10-K, 10-Q, ... (/A = a correction). A report also repeats the same period a year earlier
Nothing is overwritten: a corrected number is a later row. Share counts aren't adjusted for splits.
"""
import glob
import os
import pickle
import re

import duckdb
import pandas as pd
from huggingface_hub import snapshot_download

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "data", "outside")
KEEP = ["revenue", "cost_of_revenue", "gross_profit", "research_and_development", "operating_income", "interest_expense", "pretax_income", "net_income", "eps_diluted",
        "shares_basic_weighted", "shares_diluted_weighted", "shares_outstanding", "share_based_compensation", "cash_and_equivalents", "inventory", "accounts_receivable",
        "total_assets", "long_term_debt", "total_liabilities", "common_equity", "total_equity", "operating_cash_flow", "capital_expenditure", "dividends_paid",
        "share_repurchase", "stock_issued"]
plain = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper())


def main():
    snapshot_download("ZipLime/company-fundamentals", repo_type="dataset", local_dir="w1", allow_patterns=["data/fundamentals_wide/*", "data/filings/*"])
    snapshot_download("ZipLime/security-master", repo_type="dataset", local_dir="w2", allow_patterns=["data/issuers/*", "data/identifiers/*", "data/cusip_map/*"])
    db = duckdb.connect()
    db.execute("set timezone='America/New_York'")
    get = lambda sql: db.execute(sql).df()
    # which SEC company is which stock: by CUSIP number, and by the ticker it used since 2016
    with open(os.path.join(ROOT, "research", "data", "cusip_to_stock.pkl"), "rb") as f:
        cusips = pickle.load(f)
    stocks = {plain(t): t for t in cusips.values()}
    c = get("select cusip, cik, match_confidence sure from read_parquet('w2/data/cusip_map/*.parquet') where cik is not null and match_confidence in ('high','medium')")
    c["ticker"] = c.cusip.map(cusips)
    c = c.dropna(subset=["ticker"])
    t = get("select value, cik, valid_from f, valid_to t, observations n from read_parquet('w2/data/identifiers/*.parquet') where kind = 'ticker' and valid_to >= date '2016-01-01'")
    t["ticker"] = t.value.map(plain).map(stocks)
    t = t.dropna(subset=["ticker"]).groupby(["ticker", "cik"], as_index=False).agg(first=("f", "min"), last=("t", "max"), seen=("n", "sum"))
    m = c.groupby(["ticker", "cik"], as_index=False).agg(cusip=("sure", "first")).merge(t, how="outer", on=["ticker", "cik"])
    names = get("select cik, name from read_parquet('w2/data/issuers/*.parquet')").drop_duplicates("cik").set_index("cik").name
    m["name"] = m.cik.map(names)
    m["first"], m["last"] = (pd.to_datetime(m[k]).dt.strftime("%Y-%m-%d") for k in ("first", "last"))
    m["seen"] = m.seen.fillna(0).astype(int)
    m = m[["ticker", "cik", "name", "cusip", "first", "last", "seen"]].sort_values(["ticker", "seen"], ascending=[True, False])
    print("stocks", len(stocks), "matched", m.ticker.nunique(), "with more than one SEC number", int((m.groupby("ticker").size() > 1).sum()))
    m.to_csv(os.path.join(OUT, "results_companies.csv"), index=False, lineterminator="\n")
    db.register("m", m[["cik"]].drop_duplicates())
    db.execute(f"""create table r as select cik, strftime(accepted_at, '%Y-%m-%d %H:%M') public, filed_date filed, period_end "end", period_kind kind, form, currency, accession_number report,
                     shares_outstanding_quality shares_ok, {', '.join(KEEP)}
                   from read_parquet('w1/data/fundamentals_wide/*/*.parquet', union_by_name=true) where cik in (select cik from m) and accepted_at >= timestamptz '2017-01-01'
                     and period_kind in ('instant', 'quarter', 'half_year', 'nine_months', 'year') and coalesce({', '.join(KEEP)}) is not null""")
    print("reports of all companies: newest", db.execute("select max(accepted_at) from read_parquet('w1/data/filings/*/*.parquet')").fetchone(), "| rows kept", db.execute("select count(*), count(distinct cik), min(public), max(public) from r").fetchone())
    print(get("select substr(public, 1, 4) y, kind, count(*) n, count(revenue) revenue, count(net_income) net, count(shares_diluted_weighted) shares, count(currency) cur from r group by all order by 1, 2").to_string())
    print(get("select form, count(distinct report) n from r group by 1 order by 2 desc").to_string())
    for y in range(2017, 2027):
        x = get(f"select * from r where substr(public, 1, 4) = '{y}' order by cik, public, \"end\", kind")
        for k in KEEP:
            x[k] = x[k].map(lambda v: "" if pd.isna(v) else f"{v:.10g}")
        x["filed"], x["end"] = (pd.to_datetime(x[k]).dt.strftime("%Y-%m-%d") for k in ("filed", "end"))
        path = os.path.join(OUT, f"results_{y}.csv.xz")
        x.to_csv(path, index=False, lineterminator="\n", compression={"method": "xz", "preset": 9})
        print(y, len(x), "rows", round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
