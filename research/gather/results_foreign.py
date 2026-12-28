"""Company results of foreign companies that use international accounting (IFRS), such as TSMC, Novo Nordisk and SAP. The main file
(company_results.py) only knows the US labels, so these were missing. One time, by hand:
GitHub > Actions > Research data > script: results_foreign. Plain Python and SQL, no AI.

SAVES data/outside/results_foreign.csv.xz with the same columns as results_{year}.csv.xz, 2017 on.
Most of these report to the SEC in full only once a year (20-F, 40-F), 2 to 4 months after their year ends; a few add quarters (6-K).
Numbers are in the company's own currency (`currency`): compare a company with itself, never dollars with yen.
"""
import os

import duckdb
import pandas as pd
from huggingface_hub import snapshot_download

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "outside")
TAGS = {        # our column: labels, best first
    "revenue": ["Revenue", "RevenueFromContractsWithCustomers", "RevenueFromSaleOfGoods", "RevenueFromInterest"],
    "cost_of_revenue": ["CostOfSales"], "gross_profit": ["GrossProfit"], "research_and_development": ["ResearchAndDevelopmentExpense"],
    "operating_income": ["ProfitLossFromOperatingActivities"], "interest_expense": ["InterestExpense", "FinanceCosts"], "pretax_income": ["ProfitLossBeforeTax"],
    "net_income": ["ProfitLossAttributableToOwnersOfParent", "ProfitLoss"], "eps_diluted": ["DilutedEarningsLossPerShare"],
    "shares_basic_weighted": ["WeightedAverageShares", "WeightedAverageNumberOfOrdinarySharesOutstanding"],
    "shares_diluted_weighted": ["AdjustedWeightedAverageShares", "AdjustedWeightedAverageNumberOfOrdinarySharesOutstanding"],
    "shares_outstanding": ["NumberOfSharesOutstanding", "EntityCommonStockSharesOutstanding"], "share_based_compensation": ["AdjustmentsForSharebasedPayments"],
    "cash_and_equivalents": ["CashAndCashEquivalents"], "inventory": ["Inventories"], "accounts_receivable": ["TradeAndOtherCurrentReceivables", "CurrentTradeReceivables"],
    "total_assets": ["Assets"], "long_term_debt": ["NoncurrentPortionOfNoncurrentBorrowings", "LongtermBorrowings"], "total_liabilities": ["Liabilities"],
    "common_equity": ["EquityAttributableToOwnersOfParent"], "total_equity": ["Equity"], "operating_cash_flow": ["CashFlowsFromUsedInOperatingActivities"],
    "capital_expenditure": ["PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"],
    "dividends_paid": ["DividendsPaidClassifiedAsFinancingActivities", "DividendsPaidToEquityHoldersOfParentClassifiedAsFinancingActivities"],
    "share_repurchase": ["PaymentsToAcquireOrRedeemEntitysShares"], "stock_issued": ["ProceedsFromIssuingShares"]}
snapshot_download("ZipLime/company-fundamentals", repo_type="dataset", local_dir="w1", allow_patterns=[f"data/facts/knowledge_quarter={y}q{q}/*" for y in range(2017, 2027) for q in range(1, 5)])
db = duckdb.connect()
db.execute("set timezone='America/New_York'; set memory_limit='11GB'")
m = pd.read_csv(os.path.join(OUT, "results_companies.csv"), dtype=str)
t = pd.DataFrame([(tag, col, i) for col, tags in TAGS.items() for i, tag in enumerate(tags)], columns=["tag", "col", "rank"])
db.register("m", m[["cik"]].drop_duplicates()); db.register("t", t)
db.execute("""create table f as select x.*, t.col, t.rank from read_parquet('w1/data/facts/*/*.parquet', union_by_name=true) x join t using (tag)
              where x.taxonomy ilike 'ifrs%' and x.cik in (select cik from m) and x.value is not null and x.period_kind in ('instant', 'quarter', 'half_year', 'nine_months', 'year')""")
# one currency per report: the one most of its numbers are in (some repeat the newest year in dollars for convenience)
db.execute("""create table c as select accession_number, unit from (select accession_number, unit, row_number() over (partition by accession_number order by count(*) desc, unit) r
              from f where regexp_full_match(unit, '[A-Z]{3}') group by 1, 2) where r = 1""")
x = db.execute("""select f.cik, strftime(f.accepted_at, '%Y-%m-%d %H:%M') public, f.filed_date filed, f.period_end "end", f.period_kind kind, f.form, c.unit currency, f.accession_number report, f.col, f.rank, f.value
                  from f left join c using (accession_number) where f.unit = c.unit or not regexp_full_match(f.unit, '[A-Z]{3}')""").df()
keys = ["cik", "public", "filed", "end", "kind", "form", "currency", "report"]
x["currency"] = x.currency.fillna("")
x = x.sort_values(keys + ["col", "rank"]).drop_duplicates(keys + ["col"]).pivot(index=keys, columns="col", values="value").reset_index()
# balance numbers are filed on their own date line; put them next to the period that ends the same day, as in the main file
stock = ["shares_outstanding", "cash_and_equivalents", "inventory", "accounts_receivable", "total_assets", "long_term_debt", "total_liabilities", "common_equity", "total_equity"]
i = x[x.kind == "instant"].drop_duplicates(["report", "end"]).set_index(["report", "end"])
at = pd.MultiIndex.from_frame(x[["report", "end"]])
for k in stock:
    x[k] = x[k].fillna(pd.Series(i[k].reindex(at).values, index=x.index)) if k in x else float("nan")
x["shares_ok"] = ""
x = x.reindex(columns=keys + ["shares_ok"] + list(TAGS)).sort_values(["cik", "public", "end", "kind"])
for k in ("filed", "end"):
    x[k] = pd.to_datetime(x[k]).dt.strftime("%Y-%m-%d")
p = os.path.join(OUT, "results_foreign.csv.xz")
x.to_csv(p, index=False, lineterminator="\n", float_format="%.10g", compression={"method": "xz", "preset": 9})
print(len(x), "lines", x.cik.nunique(), "companies", x.report.nunique(), "reports", x.public.min(), x.public.max(), round(os.path.getsize(p) / 1e6, 2), "MB")
print(x.drop_duplicates("report").groupby([x.public.str[:4], "form"]).size().unstack().fillna(0).astype(int).to_string())
print((x[x.kind == "year"][["revenue", "net_income", "total_assets", "shares_basic_weighted", "gross_profit"]].notna().mean() * 100).round().to_string())
