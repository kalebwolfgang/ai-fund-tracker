"""Seventeen years for testing: prices, company numbers, insiders and big managers' holdings, Jan 2010 to now, with companies that are gone. One time, by hand:
GitHub > Actions > Research data > script: long_history, args: prices, numbers, insiders or holders. Plain Python and SQL, no AI. Public domain SEC records from open copies.

prices    Closes from the SEC's failed-delivery files, for every company (CUSIP) that has numbers in SEC reports: one every 2 days or so. Raw: splits not taken out, no dividends
          SAVES data/long/prices_{year}.csv.xz: day (the trading day the price is the close of), k (CUSIP), price;  data/long/companies.csv: k, cik, symbols, name, sic, first, last
numbers   One row per 10-Q, 10-K, 20-F, 40-F: when it was public and, from that report and earlier ones only, the last four quarters added up and the same a year before
          SAVES data/long/numbers.csv.xz
insiders  Officers and directors who bought or sold on the open market, per report  SAVES data/long/insiders.csv.xz
holders   Per quarter and stock, from 13F reports: how many managers held it, first bought it, added, cut, sold out, and when the typical report was public. 2013 on
          SAVES data/long/holders.csv.xz
"""
import datetime
import glob
import os
import sys

import duckdb
import numpy as np
import pandas as pd
from huggingface_hub import snapshot_download

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "data", "long")
os.makedirs(OUT, exist_ok=True)
db = duckdb.connect("x.db")
db.execute("set timezone='America/New_York'; set memory_limit='11GB'; set preserve_insertion_order=false")
xz = {"method": "xz", "preset": 9}


THIS_YEAR = datetime.date.today().year
SINCE = int(os.environ.get("SINCE", "2009"))          # the weekly job (collector/slow.py) only needs the last years of prices and managers


def save(x, name):
    p = os.path.join(OUT, name)
    x.to_csv(p, index=False, lineterminator="\n", float_format="%.7g", compression=xz if name.endswith("xz") else None)
    print(name, len(x), round(os.path.getsize(p) / 1e6, 2), "MB", flush=True)


def newest_reports():
    """Only the weekly job: the reports the open copy doesn't have yet (collector/filings.py, Dec 30, 2026). The test's files stay as they are."""
    if SINCE > 2009:
        sys.path.insert(0, ROOT)
        from collector import filings
        filings.add_to("w1", filings.our_companies())


def prices():
    snapshot_download("XOOMAR/sec-fails-to-deliver", repo_type="dataset", local_dir="f", allow_patterns=["*.csv"])
    snapshot_download("ZipLime/security-master", repo_type="dataset", local_dir="w2", allow_patterns=["data/issuers/*", "data/identifiers/*", "data/cusip_map/*"])
    snapshot_download("ZipLime/company-fundamentals", repo_type="dataset", local_dir="w1", allow_patterns=["data/filings/*", *(f"data/fundamentals_wide/period_year={y}*" for y in range(THIS_YEAR - 4, THIS_YEAR + 2))] if SINCE > 2009 else ["data/filings/*"])
    newest_reports()
    db.execute("""create table f as select try_cast(settlement_date as date) d, upper(cusip) k, regexp_replace(upper(symbol), '[^A-Z0-9]', '', 'g') s, description, try_cast(price as double) p
                  from read_csv('f/sec-fails-to-deliver.csv', all_varchar=true, header=true)""")
    db.execute("create table rep as select distinct cik from read_parquet('w1/data/filings/*/*.parquet', union_by_name=true) where form in ('10-K','10-Q','20-F','40-F')")
    # CUSIP to company: the map first, then the ticker it used at the time
    db.execute("""create table m1 as select upper(cusip) k, any_value(cik) cik, bool_or(coalesce(looks_like_fund, false)) fund from read_parquet('w2/data/cusip_map/*.parquet') where cik is not null and match_confidence in ('high', 'medium') group by 1""")
    db.execute("""create table u as select k, mode(s) s, arg_max(s, d) newest, string_agg(distinct s, ' ') symbols, mode(description) as company, min(d) a, max(d) b, count(distinct d) n, median(p) p from f where p > 0 group by 1 having count(distinct d) >= 60""")
    db.execute("""create table m2 as select k, cik from (select u.k, i.cik, row_number() over (partition by u.k order by greatest(0, date_diff('day', greatest(u.a, i.valid_from), least(u.b, i.valid_to))) desc) r
                  from u join read_parquet('w2/data/identifiers/*.parquet') i on i.kind = 'ticker' and regexp_replace(upper(i.value), '[^A-Z0-9]', '', 'g') = u.s and i.valid_from <= u.b and i.valid_to >= u.a where i.cik in (select cik from rep)) where r = 1""")
    db.execute("""create table c as select u.*, coalesce(m1.cik, m2.cik) cik, coalesce(m1.fund, false) fund, m1.cik is not null by_cusip from u left join m1 using (k) left join m2 using (k)
                  where coalesce(m1.cik, m2.cik) in (select cik from rep) and not regexp_matches(upper(company), '( ETF|WARRANT| WTS|WT EXP|RIGHTS|UNIT |UNITS| PFD|PREFERRED|PREF | NOTE|DEPOSITARY SH.*PF|ISHARES|PROSHARES|SPDR|VANGUARD|DIREXION|FUND)')
                  and length(s) <= 5""")
    # FIXED Dec 30, 2026: the map calls every "... TRUST" a fund, also Digital Realty, Northern Trust or Essex. A company that files 10-Ks and has a real industry number is no fund (gold, oil and coin trusts have 6221, 6799 or none)
    db.execute("""update c set fund = false where fund and cik in (select cik from (select cik, value, row_number() over (partition by cik order by valid_to desc) r from read_parquet('w2/data/identifiers/*.parquet') where kind = 'sic') where r = 1 and value not in ('6221', '6199', '6722', '6726', '6799', '8880', '8888', '0', ''))
                  and cik in (select cik from read_parquet('w1/data/filings/*/*.parquet', union_by_name=true) where form in ('10-K', '10-Q'))""")
    sic = db.execute("select cik, value sic from (select cik, value, row_number() over (partition by cik order by valid_to desc) r from read_parquet('w2/data/identifiers/*.parquet') where kind = 'sic') where r = 1").df().set_index("cik").sic
    c = db.execute("select k, cik, s as symbol, newest, symbols, company, by_cusip, a as first, b as last, n as prices, round(p, 2) as usual_price from c where not fund order by k").df()
    if True:
        # In the weekly job the new number takes the old one's place; in the test's files it comes next to it (column "later", since Dec 30, 2026; research/lab.py puts the two companies' reports one after the other). The open map names the FIRST company behind a stock, but after a merger the new company has a new number at the SEC (Disney 2019, Marvell 2021, BlackRock 2024, Chubb, Cigna, Johnson Controls), so its reports were missing. The SEC's own list of today's tickers decides for stocks that still trade.
        now = dict(db.execute("""select regexp_replace(upper(value), '[^A-Z0-9]', '', 'g'), any_value(cik) from read_parquet('w2/data/identifiers/*.parquet') where kind = 'ticker' and is_current and sources like '%company_tickers%' and cik in (select cik from rep) group by 1 having count(distinct cik) = 1""").fetchall())
        alive = pd.to_datetime(c["last"]) >= pd.to_datetime(c["last"]).max() - pd.Timedelta(days=60)
        save(pd.DataFrame(sorted(now.items()), columns=["symbol", "cik"]), "tickers_now.csv")
        if SINCE > 2009:          # for the list of who's missing (collector/coverage.py): every stock the SEC knows, with its exchange, also those without a report yet
            every = db.execute("""select regexp_replace(upper(i.value), '[^A-Z0-9]', '', 'g') symbol, i.cik, any_value(s.exchange) exchange, any_value(s.name) as name from read_parquet('w2/data/identifiers/*.parquet') i left join read_parquet('w2/data/issuers/*.parquet') s using (cik)
                                  where i.kind = 'ticker' and i.is_current and i.sources like '%company_tickers%' group by 1, 2 order by 1, 2""").df()
            save(every.drop_duplicates("symbol"), "tickers_all.csv")
        new = c.newest.map(now).where(alive & c.by_cusip)          # by the ticker it has NOW: RBC was Regal Beloit's before it was RBC Bearings', SATS was EchoStar's (fixed Dec 30, 2026)
        if SINCE > 2009:
            c["was"] = c.cik.where(new.notna() & (new != c.cik))
            c["cik"] = new.where(new.notna(), c.cik)
            c.loc[alive, "symbol"] = c.newest[alive]
            print("companies with a new number:", c[c.was.notna()][["symbol", "was", "cik"]].values.tolist())
        else:
            c["later"] = new.where(new.notna() & (new != c.cik))
    c = c.drop(columns="newest")
    c["sic"] = c.cik.map(sic)
    save(c, "companies.csv")
    days = sorted(pd.to_datetime(db.execute("select distinct d from f where d is not null").df().d).dt.strftime("%Y-%m-%d"))
    before = dict(zip(days[1:], days))
    x = db.execute("select d, k, median(p) price from f where p > 0 and k in (select k from c where not fund) group by 1, 2").df()
    x["day"] = pd.to_datetime(x.d).dt.strftime("%Y-%m-%d").map(before)
    x = x.dropna(subset=["day"]).sort_values(["k", "day"])
    by = x.groupby("k").price; n, b = by.shift(-1), by.shift(1)          # a stock with a new number often starts with a made-up price of one cent (Sirius, Sept 2024: 0.01, then 27.38), which looked like a rise of 270,000% (found Dec 30, 2026)
    x = x[~((x.price < .05 * n) & (b.isna() | (x.price < .05 * b)))]
    for y in range(max(2010, SINCE), THIS_YEAR + 1):
        save(x[x.day.str[:4] == str(y)][["day", "k", "price"]], f"prices_{y}.csv.xz")
    print("companies", len(c), "CIKs", c.cik.nunique(), "matched by CUSIP", int(c.by_cusip.sum()))


FLOWS = ["revenue", "gross_profit", "cost_of_revenue", "operating_income", "net_income", "operating_cash_flow", "capital_expenditure", "dividends_paid", "share_repurchase", "stock_issued", "research_and_development"]
STOCKS_ = ["total_assets", "common_equity", "total_equity", "cash_and_equivalents", "long_term_debt", "total_liabilities"]


NO_MONEY = {"0001883685"}          # DraftKings' class B has votes but no part in the money: only class A counts (Dec 30, 2026; it was 889 in place of 497 million)


def by_class():
    """{report: [(day, shares)]} for companies that only say how many shares of EACH class there are (Visa, Berkshire, Constellation; added Dec 30, 2026). The average of the quarter summed over the classes, or the biggest one where each stands for all of them ("equivalent" shares, Berkshire's B); without an average the count of the last day.
    The weekly job only reads the last two years."""
    import re
    from huggingface_hub import HfApi, hf_hub_download
    out, avg = {}, "WeightedAverageNumberOfSharesOutstandingBasic"
    first = f"{THIS_YEAR - 2}q1" if SINCE > 2009 else "2009q1"
    files = [f for f in HfApi().list_repo_files("ZipLime/company-fundamentals", repo_type="dataset") if f.startswith("data/facts_dimensional/") and re.search(r"=(\d{4}q\d)", f)[1] >= first]
    for f in sorted(files):
        p = hf_hub_download("ZipLime/company-fundamentals", f, repo_type="dataset", local_dir="w1")
        x = db.execute(f"""select accession_number rep, tag, date_diff('day', date '2000-01-01', period_end) e, quarters n, value v, replace(replace(segments, 'ClassOfStock=', ''), ';', '') as cls from read_parquet('{p}')
                           where tag in ('{avg}', 'CommonStockSharesOutstanding') and form in ('10-Q','10-K','10-KT') and segments like 'ClassOfStock=%' and length(segments) - length(replace(segments, ';', '')) = 1 and value > 0""").df()
        os.remove(p)
        for rep, g in x.groupby("rep"):
            got = {}
            for (tag, e, n), z in g.sort_values("n").drop_duplicates(["tag", "e", "n", "cls"]).groupby(["tag", "e", "n"]):
                z = z[~z.cls.str.contains("(?i)non.?voting|preferred|convertible|restricted|warrant")]          # side classes that some banks list on their own (Flagstar's 15 shares)
                if not len(z):
                    continue
                names, v = list(z.cls), list(z.v)
                if tag == avg:
                    k = max(v) if any("quivalent" in q for q in names) else sum(v)
                    got.setdefault((1, e), k)                                  # the shortest stretch comes first: the quarter
                else:
                    both = [i for i, q in enumerate(names) if "And" not in q]          # "B1, B2 and B3" is the sum of others
                    got.setdefault((0, e), sum(v[i] for i in both))
            days = {e for _, e in got}
            out[rep] = {e: got.get((1, e), got.get((0, e))) for e in days}
    print("reports with shares by class:", len(out), flush=True)
    return out


def _do(part):
    return _WORK(part)


def numbers():
    snapshot_download("ZipLime/company-fundamentals", repo_type="dataset", local_dir="w1", allow_patterns=["data/fundamentals_wide/*"])
    # the class counts come from the old copy, also for reports the newer one has
    newest = os.path.exists("w1/data/fundamentals_wide/newest/part-0.parquet")          # made in the step before (prices)
    db.execute("create or replace view twice as " + ("select distinct accession_number from read_parquet('w1/data/fundamentals_wide/newest/*.parquet')" if newest else "select '' accession_number"))
    classes = by_class()
    c = pd.read_csv(os.path.join(OUT, "companies.csv"), dtype=str)
    db.register("cc", pd.DataFrame({"cik": sorted(set(c.cik) | (set(c.later.dropna()) if "later" in c else set()))}))
    have = {d[0] for d in db.execute("describe select * from read_parquet('w1/data/fundamentals_wide/*/*.parquet', union_by_name=true)").fetchall()}
    EPS = [k for k in ("eps_diluted", "eps_basic") if k in have]; print("profit per share:", EPS, [k for k in have if "share" in k or "eps" in k])
    cols = FLOWS + STOCKS_ + ["shares_diluted_weighted", "shares_basic_weighted", "shares_outstanding"] + EPS
    x = db.execute(f"""select cik, strftime(accepted_at, '%Y-%m-%d %H:%M') public, date_diff('day', date '2000-01-01', period_end) e, period_kind kind, form, currency, accession_number rep, pretax_income, interest_expense, {', '.join(cols)}
                       from read_parquet('w1/data/fundamentals_wide/*/*.parquet', union_by_name=true, filename=true) where (filename like '%/newest/%' or accession_number not in (select accession_number from twice)) and cik in (select cik from cc) and form in ('10-Q','10-K','20-F','40-F','10-KT','10-Q/A','10-K/A','20-F/A','40-F/A')
                         and period_kind in ('instant', 'quarter', 'half_year', 'nine_months', 'year') order by cik, accepted_at, accession_number, period_end""").df()
    # Some companies leave the line "operating income" out (KLA, IBM, ADP, Coherent: 1 in 8 of the biggest outside banks). Then it is the profit before taxes and interest, if the whole report has no such line. Not for banks, insurers and land (added Dec 30, 2026)
    sic = pd.to_numeric(c.drop_duplicates("cik", keep="last").set_index("cik").sic, errors="coerce")
    none = ~x.operating_income.notna().groupby(x.rep).transform("any") & ~x.cik.map(sic).between(6000, 6799) & x.pretax_income.notna()
    x.loc[none, "operating_income"] = (x.pretax_income + x.interest_expense.abs().fillna(0))[none]
    x["worked_out"] = none.groupby(x.rep).transform("any")
    print("rows", len(x), "companies", x.cik.nunique(), "| reports with operating income worked out", x[none].rep.nunique(), flush=True)
    # Research spending under its other names (Dec 30, 2026): only where the open copy has none in the whole report
    sys.path.insert(0, ROOT)
    from collector import filings
    w = filings.research(set(x.cik))
    w["e"] = (pd.to_datetime(w.period_end) - pd.Timestamp("2000-01-01")).dt.days
    more = dict(zip(zip(w.accession_number, w.e, w.period_kind), w.research_and_development))
    empty = ~x.research_and_development.notna().groupby(x.rep).transform("any")
    x["found"] = [more.get(q, np.nan) for q in zip(x.rep, x.e, x.kind)]
    x["research_and_development"] = x.research_and_development.where(~empty, x.found)
    print("research spending found under another name: reports", x[empty & x.found.notna()].rep.nunique(), "companies", x[empty & x.found.notna()].cik.nunique(), flush=True)
    front = dict(db.execute("select accession_number, max(shares_front) from read_parquet('w1/data/fundamentals_wide/newest/*.parquet') where shares_front > 0 group by 1").fetchall()) if newest else {}
    less = {"year": ("nine_months", 91), "nine_months": ("half_year", 91), "half_year": ("quarter", 91)}

    def work(ciks):
        return some_companies(x[x.cik.isin(ciks)])

    def some_companies(x):
      out = []
      for cik, g in x.groupby("cik", sort=False):
          known = {}

          def at(item, kind, e, room=12):
              d = known.get((item, kind))
              if not d:
                  return np.nan
              if e in d:
                  return d[e]
              k = min(d, key=lambda q: abs(q - e))
              return d[k] if abs(k - e) <= room else np.nan

          def quarter(item, e):
              v = at(item, "quarter", e)
              for kind, (sm, dd) in less.items():
                  if v == v:
                      break
                  v = at(item, kind, e) - at(item, sm, e - dd, 15)
              return v

          def four(item, e):
              """The last four quarters added up: the year itself, or year before + this year so far - the same part of last year, or four quarters."""
              v = at(item, "year", e)
              for part in ("nine_months", "half_year", "quarter"):
                  if v == v:
                      break
                  d = {"nine_months": 273, "half_year": 182, "quarter": 91}[part]
                  v = at(item, "year", e - d, 15) + at(item, part, e) - at(item, part, e - 365)
              return v if v == v else sum(quarter(item, e - 91 * i) for i in range(4))
          for rep, r in g.groupby("rep", sort=False):
              v = r[["e", "kind"] + cols].values
              for row in v:
                  for item, z in zip(cols, row[2:]):
                      if z == z and z is not None:
                          known.setdefault((item, row[1]), {})[int(row[0])] = float(z)
              ends = [int(q[0]) for q in v if q[1] != "instant" and any(z == z and z is not None for z in q[2:2 + len(FLOWS)])]
              if not ends:
                  continue
              e = max(ends)
              o = dict(cik=cik, public=r.public.iloc[0], form=r.form.iloc[0], end=e, **({"report": rep} if SINCE > 2009 else {}), currency=r.currency.dropna().iloc[0] if r.currency.notna().any() else "")
              for item in FLOWS:
                  o[item], o[item + "_ago"] = four(item, e), four(item, e - 365)
              for item in ("revenue", "net_income", "operating_income"):
                  o["q_" + item], o["q_" + item + "_ago"] = quarter(item, e), quarter(item, e - 365)
              o["q_revenue_before"], o["q_revenue_before_ago"] = quarter("revenue", e - 91), quarter("revenue", e - 91 - 365)
              for item in STOCKS_:
                  z = [at(item, kk, e) for kk in ("instant", "quarter", "year", "nine_months", "half_year")]
                  o[item] = next((q for q in z if q == q), np.nan)
                  z = [at(item, kk, e - 365) for kk in ("instant", "year", "quarter")]
                  o[item + "_ago"] = next((q for q in z if q == q), np.nan) if item == "total_assets" else np.nan
              sh = r.shares_outstanding.dropna()
              o["shares_out"] = float(sh.iloc[-1]) if len(sh) else np.nan
              # About 1 in 6 big companies (Exxon, Bristol-Myers) give no average share count here. Profit / profit per share is the same number (added Dec 28, 2026).
              # The newest quarter if profit per share is big enough to be exact to 3% or so, else a longer part of the year.
              def by_eps(e):
                  for least in (.15, .05):
                      for kind in ("quarter", "half_year", "nine_months", "year"):
                          for item in EPS:
                              a, b = at("net_income", kind, e), at(item, kind, e)
                              if a == a and b == b and abs(b) >= least and a / b > 1e5 and a / b < 6e10:
                                  return a / b
                  return np.nan
              for kind in ("quarter", "year", "nine_months", "half_year"):
                  for item in ("shares_diluted_weighted", "shares_basic_weighted"):
                      if not o.get("shares", np.nan) == o.get("shares", np.nan):
                          o["shares"], o["shares_ago"] = at(item, kind, e), at(item, kind, e - 365)
              o["shares_by"] = ""
              if not o.get("shares", np.nan) == o.get("shares", np.nan) and rep in classes and cik not in NO_MONEY:
                  near = lambda day: next((classes[rep][q] for q in sorted(classes[rep], key=lambda q: abs(q - day)) if abs(q - day) <= 12), np.nan)
                  a, b = near(e), by_eps(e)
                  if a == a and not (o["shares_out"] == o["shares_out"] and a < .5 * o["shares_out"]) and not (b == b and a < .5 * b):          # less than half of what the front page or the profit per share says: only some of the classes
                      o["shares"], o["shares_ago"], o["shares_by"] = a, near(e - 365), "classes"
              if not o.get("shares", np.nan) == o.get("shares", np.nan):
                  o["shares"], o["shares_ago"] = by_eps(e), by_eps(e - 365)
                  o["shares_by"] = "profit per share" if o["shares"] == o["shares"] else ""
                  if SINCE > 2009 and not o["shares"] == o["shares"]:
                      o["shares_ago"] = np.nan                   # last year's alone looks like a split to slow.right_shares
              if SINCE > 2009:
                  o["front"], o["shares_eps"] = front.get(rep, np.nan), by_eps(e)          # the count on the front page, and profit / profit per share: a second number to check a share count with (collector/slow.py, odd)
              out.append(o)
      return out

    global _WORK
    _WORK = work                                               # the companies don't need each other: shared among the processors
    import multiprocessing as mp
    every = list(x.cik.unique())
    parts, order = [set(every[i::64]) for i in range(64)], {k: i for i, k in enumerate(every)}
    with mp.get_context("fork").Pool(os.cpu_count() or 2) as pool:
        out = [o for some in pool.imap_unordered(_do, parts) for o in some]
    out.sort(key=lambda o: order[o["cik"]])                    # stable: a company's reports stay in their order
    out = pd.DataFrame(out)
    print("share counts from profit per share:", (out.shares_by == "profit per share").mean(), "added up from classes:", (out.shares_by == "classes").mean())
    out = out.drop(columns=[k for k in out if out[k].isna().all()])
    out["y"] = out.public.str[:4].astype(int)
    print(out.groupby("y").agg(reports=("cik", "size"), companies=("cik", "nunique"), revenue=("revenue", lambda v: v.notna().mean()), profit=("net_income", lambda v: v.notna().mean()), cash=("operating_cash_flow", lambda v: v.notna().mean()), shares=("shares", lambda v: v.notna().mean()), ago=("net_income_ago", lambda v: v.notna().mean())).round(2).to_string())
    for a, b in ((2009, 2013), (2014, 2017), (2018, 2021), (2022, 2026)):
        save(out[(out.y >= a) & (out.y <= (b if b < 2026 else 9999))].drop(columns="y"), f"numbers_{a}_{b}.csv.xz")


def insiders():
    snapshot_download("ZipLime/insider-trading", repo_type="dataset", local_dir="w4", allow_patterns=[f"data/transactions/knowledge_year={y}/*" for y in range(2009, THIS_YEAR + 1)])
    c = pd.read_csv(os.path.join(OUT, "companies.csv"), dtype=str)
    db.register("cc", c[["cik"]].drop_duplicates())
    x = db.execute("""select strftime(knowledge_date, '%Y-%m-%d %H:%M') public, issuer_cik cik, insider_cik person, transaction_code code, coalesce(is_10b5_1, false)::int plan, bool_or(is_officer)::int officer, sum(transaction_value) usd
                      from read_parquet('w4/data/transactions/*/*/*.parquet', hive_partitioning=false, union_by_name=true) where transaction_code in ('P', 'S') and not coalesce(is_derivative, false) and (is_director or is_officer)
                        and issuer_cik in (select cik from cc) and amendment_status in ('original', 'added_by_amendment') and not array_to_string(quality_flags, ' ') similar to '.*(implausible|mismatch).*' group by 1, 2, 3, 4, 5 order by 1, 2""").df()
    save(x, "insiders.csv.xz")
    print(x.groupby([x.public.str[:4], "code"]).cik.agg(["size", "nunique"]).unstack().to_string())


def holders():
    c = pd.read_csv(os.path.join(OUT, "companies.csv"), dtype=str)
    db.register("cc", c[["k"]].drop_duplicates())
    db.execute("create table h (q date, m varchar, k varchar, sh double, usd double, pub timestamp)")
    for y in range(max(2013, SINCE), THIS_YEAR + 1):
        snapshot_download("ZipLime/institutional-portfolio-13f", repo_type="dataset", local_dir="t", allow_patterns=[f"data/{k}/knowledge_year={y}/*" for k in ("holdings", "filings")])
        if not glob.glob(f"t/data/holdings/knowledge_year={y}/*.parquet"):
            print(y, "nothing there yet"); continue          # early January
        db.execute(f"""insert into h select h.period_of_report, h.manager_cik, upper(h.cusip), sum(h.shares_or_principal), sum(h.value_usd), max(h.accepted_at::timestamp) from read_parquet('t/data/holdings/knowledge_year={y}/*.parquet', union_by_name=true) h
                       join (select distinct accession_number from read_parquet('t/data/filings/knowledge_year={y}/*.parquet', union_by_name=true) where not coalesce(is_amendment, false)) using (accession_number)
                       where (h.put_call is null or h.put_call = '') and upper(h.cusip) in (select k from cc) and date_diff('day', h.period_of_report, h.accepted_at::date) between 1 and 60 group by 1, 2, 3""")
        os.system("rm -rf t")
        print(y, db.execute("select count(*) from h").fetchone(), flush=True)
    # managers who pick: 20 to 400 stocks. Shares compared with the quarter before; a change over 45% shared by most holders is a split, handled by the median
    db.execute("""create table s as select q, m, k, sum(sh) sh, sum(usd) usd, max(pub) pub from h group by 1, 2, 3""")
    db.execute("create table size as select q, m, count(*) n, sum(usd) tot from s group by 1, 2")
    db.execute("create table a as select s.*, n, usd / nullif(tot, 0) w, last_day(q + interval 3 month) nq from s join size using (q, m) where q = last_day(q)")
    x = db.execute("""with r as (select b.q, b.k, median(b.sh / a.sh) f from a b join a on a.m = b.m and a.k = b.k and a.nq = b.q where a.sh > 0 group by 1, 2 having count(*) >= 5),
        j as (select coalesce(b.q, a.nq) q, coalesce(b.k, a.k) k, coalesce(b.m, a.m) m, a.sh s0, b.sh s1, a.w w0, b.w w1, coalesce(b.n, a.n) n from (select * from a where nq in (select distinct q from a)) a full join a b on a.m = b.m and a.k = b.k and a.nq = b.q),
        e as (select distinct q, m from size), z as (select j.*, coalesce(case when abs(ln(r.f)) > .37 then r.f end, 1) f from j left join r using (q, k) join e using (q, m))
      select q as "quarter", k, count(s1) all_holders, count(s1) filter (n between 20 and 400) pickers, count(*) filter (n between 20 and 400 and s0 is null and s1 is not null and (m, last_day(q - interval 3 month)) in (select (m, q) from e)) new,
        count(*) filter (n between 20 and 400 and s0 is not null and s1 > s0 * f * 1.02) up, count(*) filter (n between 20 and 400 and s1 is not null and s1 < s0 * f * .98) down, count(*) filter (n between 20 and 400 and s0 is not null and s1 is null) gone,
        sum(w1) filter (n between 20 and 400) weight, count(*) filter (n between 20 and 400 and w1 > .03) big from z group by 1, 2 having count(s1) > 0 order by 1, 2""").df()
    save(x.assign(quarter=pd.to_datetime(x["quarter"]).dt.strftime("%Y-%m-%d")), "holders.csv.xz")
    print(x.groupby("quarter").agg(stocks=("k", "size"), holders=("all_holders", "median"), pickers=("pickers", "median"), new=("new", "sum")).to_string())


{"prices": prices, "numbers": numbers, "insiders": insiders, "holders": holders}[sys.argv[1]]()
