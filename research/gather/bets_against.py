"""Signs that people are betting against a stock, from public domain SEC records (source 3). FINRA's short interest itself can't be
kept in a public project, so these three stand in for it. They are NOT the number of shares sold short. One time, by hand:
GitHub > Actions > Research data > script: bets_against, args: fails, funds or puts. Plain Python and SQL, no AI.

fails   Shares sold but not delivered on time, per stock and day. High when a stock is hard to borrow, which is often when many bet against
        it, but also from plain delays. From https://huggingface.co/datasets/XOOMAR/sec-fails-to-deliver (copy of the SEC's files)
        SAVES bets_fails_{year}.csv.xz: day, stock, shares, price (the close before), how (matched by cusip or symbol), public
        public is worked out, not recorded: the SEC posts the first half of a month at its end and the second half around the 15th of
        the next, without a promise, so 5 days are added. A stock with no line that day had no fails.
funds   Stocks that US mutual funds and ETFs bet against themselves. From the fund reports in ZipLime/fund-holdings-nport
        SAVES bets_funds.csv.xz: public (day filed), month (the day it describes), fund, name, stock, kind (stock or derivative), shares, usd, pct of the fund
puts    Put options (gain when a stock falls) and call options (gain when it rises) in big managers' quarterly 13F reports, a
        month and a half late. From ZipLime/institutional-portfolio-13f. Trading firms hold huge amounts of both only to balance their books: compare puts with calls
        SAVES bets_puts_{year}.csv.xz: public (New York time), quarter, manager, stock, side, shares (under the options), usd (value of those shares, not the price paid)
"""
import glob
import os
import pickle
import re
import sys

import duckdb
import pandas as pd
from huggingface_hub import snapshot_download

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "data", "outside")
db = duckdb.connect("x.db")
db.execute("set timezone='America/New_York'; set memory_limit='11GB'; set preserve_insertion_order=false")
with open(os.path.join(ROOT, "research", "data", "cusip_to_stock.pkl"), "rb") as f:
    c = pd.DataFrame(list(pickle.load(f).items()), columns=["cusip", "stock"])
s = pd.DataFrame({"stock": sorted(set(c.stock))})
s["symbol"] = s.stock.map(lambda t: re.sub(r"[^A-Z0-9]", "", t.upper()))
db.register("c", c); db.register("s", s)


def save(x, name):
    p = os.path.join(OUT, name)
    x.to_csv(p, index=False, lineterminator="\n", float_format="%.10g", compression={"method": "xz", "preset": 9})
    print(name, len(x), "lines", x.stock.nunique(), "stocks", round(os.path.getsize(p) / 1e6, 2), "MB", flush=True)


def fails():
    snapshot_download("XOOMAR/sec-fails-to-deliver", repo_type="dataset", local_dir="f", allow_patterns=["*.csv", "*.parquet", "*.gz"])
    files = [p for p in glob.glob("f/**/*", recursive=True) if p.endswith((".csv", ".csv.gz", ".parquet"))]
    print(files)
    src = f"read_csv({[p for p in files if 'csv' in p]}, all_varchar=true, header=true)" if any("csv" in p for p in files) else f"read_parquet({files})"
    db.execute(f"""create table f as select try_cast(settlement_date as date) d, upper(cusip) cusip, regexp_replace(upper(symbol), '[^A-Z0-9]', '', 'g') symbol, try_cast(quantity as double) q, try_cast(price as double) p
                   from {src} where settlement_date >= '2017-01-01'""")
    print(db.execute("select count(*), min(d), max(d), count(distinct d), count(*) filter (q is null) from f").fetchone())
    # by CUSIP first; by symbol only on days when no CUSIP of that stock is there
    db.execute("""create table g as with a as (select d, c.stock, sum(q) shares, max(p) price, 'cusip' how from f join c using (cusip) group by 1, 2),
                    b as (select d, s.stock, sum(q) shares, max(p) price, 'symbol' how from f join s using (symbol) where cusip not in (select cusip from c) group by 1, 2)
                  select * from a union all select * from b where not exists (select 1 from a where a.d = b.d and a.stock = b.stock)""")
    for y in range(2017, 2027):
        x = db.execute(f"select d as day, stock, shares, price, how from g where year(d) = {y} order by 1, 2").df()
        d = pd.to_datetime(x.day)
        x["public"] = (d.dt.to_period("M").dt.to_timestamp() + pd.offsets.MonthBegin(1) + pd.to_timedelta((d.dt.day <= 15).map({True: 4, False: 19}), unit="D")).dt.strftime("%Y-%m-%d")
        x["day"] = d.dt.strftime("%Y-%m-%d")
        save(x, f"bets_fails_{y}.csv.xz")
    print(db.execute("select strftime(d, '%Y-%m') as mo, count(distinct d) as n_days, count(*) as n from g group by 1 order by 2 limit 8").fetchall())
    print("by symbol", db.execute("select how, count(*), count(distinct stock) from g group by 1").fetchall())


def funds():
    snapshot_download("ZipLime/fund-holdings-nport", repo_type="dataset", local_dir="n", allow_patterns=["data/holdings/*", "data/filings/*"])
    H = "read_parquet('n/data/holdings/*/*.parquet', union_by_name=true)"
    db.execute(f"""create table joined as select isin, cusip from (select isin, upper(cusip) cusip, count(*) n, row_number() over (partition by isin order by count(*) desc) r from {H}
                     where asset_category = 'EC' and isin is not null and upper(cusip) in (select cusip from c) group by 1, 2) where r = 1""")
    x = db.execute(f"""with a as (select accession_number, report_date, balance, value_usd, percent_of_net_assets p, asset_category k, issuer_name,
                             coalesce(c1.stock, c2.stock, c3.stock) stock
                           from {H} h left join c c1 on c1.cusip = upper(h.cusip) left join c c2 on h.isin like 'US%' and c2.cusip = substr(h.isin, 3, 9)
                             left join joined j on j.isin = h.isin left join c c3 on c3.cusip = j.cusip
                           where payoff_profile = 'Short' and asset_category in ('EC', 'DE'))
                       select strftime(f.filed_date, '%Y-%m-%d') public, strftime(a.report_date, '%Y-%m-%d') "month", coalesce(f.series_id, f.registrant_cik) fund, coalesce(f.series_name, f.registrant_name) as "name", stock,
                         case when k = 'EC' then 'stock' else 'derivative' end kind, sum(balance) shares, sum(value_usd) usd, sum(p) pct
                       from a join (select * from read_parquet('n/data/filings/*/*.parquet', union_by_name=true)) f using (accession_number) where stock is not null group by all order by 1, 3, 5""").df()
    save(x, "bets_funds.csv.xz")
    print(x.groupby(x.public.str[:4]).agg(lines=("stock", "size"), stocks=("stock", "nunique"), funds=("fund", "nunique")).to_string(), x.public.max(), x.month.max())


def puts():
    years = range(2017, 2027)
    snapshot_download("ZipLime/institutional-portfolio-13f", repo_type="dataset", local_dir="t", allow_patterns=[f"data/{k}/knowledge_year={y}/*" for y in years for k in ("holdings", "filings")])
    db.execute("""create table l as select distinct accession_number, manager_name from read_parquet('t/data/filings/*/*.parquet', union_by_name=true)
                  where not coalesce(is_amendment, false) or upper(coalesce(amendment_type, '')) like '%NEW%'""")
    for y in years:
        x = db.execute(f"""select strftime(h.accepted_at, '%Y-%m-%d %H:%M') public, strftime(h.period_of_report, '%Y-%m-%d') as "quarter", h.manager_cik manager, any_value(l.manager_name) as "name", c.stock, lower(h.put_call) side,
                             sum(h.shares_or_principal) shares, sum(h.value_usd) usd, max(h.value_flagged::int) usd_doubtful
                           from read_parquet('t/data/holdings/knowledge_year={y}/*.parquet', union_by_name=true) h join l using (accession_number) join c on c.cusip = upper(h.cusip)
                           where lower(h.put_call) in ('put', 'call') group by all order by 1, 3, 5""").df()
        save(x, f"bets_puts_{y}.csv.xz")
        print(x.groupby(["quarter", "side"]).agg(n=("stock", "size"), stocks=("stock", "nunique"), managers=("manager", "nunique")).query("n > 500").unstack().to_string())


{"fails": fails, "funds": funds, "puts": puts}[sys.argv[1]]()
