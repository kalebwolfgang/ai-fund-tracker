"""The newest company reports, in the same shape as the open copy the weekly job already reads (Kaleb, Dec 30, 2026). Plain Python and SQL, no AI.

WHY. research/gather/long_history.py reads ZipLime/company-fundamentals, which is made from the SEC's quarterly files: it gets a whole quarter at once, up to three months late. On Dec 30, 2026 it stopped at Sep 30, so about 5,200 reports for the summer quarter were missing and the accounts looked at spring numbers.
WHERE FROM, the later one counts:
  1. huggingface.co/datasets/japan-opendata/us-sec-edgar-company-facts-xbrl (CC0): a copy of the SEC's own bulk file "companyfacts", foreign companies (20-F, 40-F, 6-K) included.
  2. the SEC itself (data.sec.gov), for reports filed after that copy was made. The SEC allows programs that say who they are and ask at most 10 times a second; we ask 5 times. The contact address is a hidden setting (SEC_CONTACT). If the SEC says no, this step is left out and said so in data/status/filings.json. Nothing is tried to get around it.
WHAT. to_wide() turns single facts into one row per report and period, with the same choice of lines as the open copy (its recipe/concepts.py, Apache 2.0), plus the lines of the international rules (IFRS) most foreign companies use. The day a report became public is the day it was filed.
Run by research/gather/long_history.py (numbers and prices). `python -m collector.filings check` compares with the open copy where both have a report.
"""
import datetime as dt
import json
import os
import sys
import time

import numpy as np
import pandas as pd

from collector import common

COPY = "japan-opendata/us-sec-edgar-company-facts-xbrl"
STATE = os.path.join(common.DATA, "status", "filings.json")
FORMS = ("10-Q", "10-K", "20-F", "40-F", "10-KT", "10-Q/A", "10-K/A", "20-F/A", "40-F/A", "6-K", "6-K/A")
# our name: (lines of US reports, best first), (lines of international reports, best first)
LINES = {
    "revenue": ("RevenueFromContractWithCustomerExcludingAssessedTax RevenueFromContractWithCustomerIncludingAssessedTax Revenues SalesRevenueNet SalesRevenueGoodsNet SalesRevenueServicesNet RevenuesNetOfInterestExpense TotalRevenuesAndOtherIncome RegulatedAndUnregulatedOperatingRevenue HealthCareOrganizationRevenue RealEstateRevenueNet InterestAndDividendIncomeOperating OilAndGasRevenue FinancialServicesRevenue ContractsRevenue PremiumsEarnedNet GrossInvestmentIncomeOperating InvestmentIncomeOperating InterestIncomeOperating DividendIncomeOperating",
                "Revenue RevenueFromContractsWithCustomers RevenueFromSaleOfGoods RevenueFromRenderingOfServices RevenueAndOperatingIncome InsuranceRevenue RevenueFromInterest"),
    "cost_of_revenue": ("CostOfGoodsAndServicesSold CostOfRevenue CostOfGoodsSold CostOfServices CostOfSales CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization", "CostOfSales"),
    "gross_profit": ("GrossProfit", "GrossProfit"),
    "research_and_development": ("ResearchAndDevelopmentExpense ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost ResearchAndDevelopmentExpenseSoftwareExcludingAcquiredInProcessCost", "ResearchAndDevelopmentExpense"),
    "operating_income": ("OperatingIncomeLoss", "ProfitLossFromOperatingActivities"),
    "interest_expense": ("InterestExpense InterestExpenseNonoperating InterestIncomeExpenseNet InterestExpenseDebt", "InterestExpense FinanceCosts"),
    "pretax_income": ("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments IncomeLossFromContinuingOperationsBeforeIncomeTaxesForeign", "ProfitLossBeforeTax"),
    "net_income": ("NetIncomeLoss ProfitLoss", "ProfitLossAttributableToOwnersOfParent ProfitLoss"),
    "eps_basic": ("EarningsPerShareBasic IncomeLossFromContinuingOperationsPerBasicShare", "BasicEarningsLossPerShare"),
    "eps_diluted": ("EarningsPerShareDiluted IncomeLossFromContinuingOperationsPerDilutedShare", "DilutedEarningsLossPerShare"),
    "shares_basic_weighted": ("WeightedAverageNumberOfSharesOutstandingBasic WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageShares"),
    "shares_diluted_weighted": ("WeightedAverageNumberOfDilutedSharesOutstanding WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "AdjustedWeightedAverageShares"),
    "cash_and_equivalents": ("CashAndCashEquivalentsAtCarryingValue CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents CashAndDueFromBanks", "CashAndCashEquivalents Cash"),
    "total_assets": ("Assets", "Assets"),
    "long_term_debt": ("LongTermDebtNoncurrent LongTermDebtAndCapitalLeaseObligations LongTermDebt LongTermNotesPayable NotesPayableNoncurrent ConvertibleDebtNoncurrent ConvertibleLongTermNotesPayable SecuredDebt SubordinatedDebt LoansPayable", "LongtermBorrowings NoncurrentPortionOfNoncurrentBorrowings Borrowings"),
    "total_liabilities": ("Liabilities", "Liabilities"),
    "common_equity": ("StockholdersEquity", "EquityAttributableToOwnersOfParent Equity"),
    "total_equity": ("StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest StockholdersEquity", "Equity"),
    "shares_outstanding": ("CommonStockSharesOutstanding EntityCommonStockSharesOutstanding CommonStockSharesIssued", "NumberOfSharesOutstanding EntityCommonStockSharesOutstanding"),
    "shares_front": ("EntityCommonStockSharesOutstanding", "EntityCommonStockSharesOutstanding"),          # the count on the report's front page, a few weeks newer than the rest. Companies with several classes give it by class only, so it is missing here
    "operating_cash_flow": ("NetCashProvidedByUsedInOperatingActivities NetCashProvidedByUsedInOperatingActivitiesContinuingOperations", "CashFlowsFromUsedInOperatingActivities"),
    "capital_expenditure": ("PaymentsToAcquirePropertyPlantAndEquipment PaymentsToAcquireProductiveAssets PaymentsForCapitalImprovements", "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"),
    "dividends_paid": ("PaymentsOfDividendsCommonStock PaymentsOfDividends PaymentsOfDividendsMinorityInterest", "DividendsPaidClassifiedAsFinancingActivities DividendsPaid"),
    "share_repurchase": ("PaymentsForRepurchaseOfCommonStock PaymentsForRepurchaseOfEquity", "PaymentsToAcquireOrRedeemEntitysShares"),
    "stock_issued": ("ProceedsFromIssuanceOfCommonStock", "ProceedsFromIssuingShares"),
}
SHARES = {"shares_front", "shares_basic_weighted", "shares_diluted_weighted", "shares_outstanding"}
LENGTHS = (("quarter", 1, 80, 100), ("half_year", 2, 170, 195), ("nine_months", 3, 260, 285), ("year", 4, 350, 380))


def _index():
    rows = []
    for item, both in LINES.items():
        for tax, tags in zip(("us-gaap", "ifrs-full"), both):
            for i, tag in enumerate(tags.split()):
                rows.append((item, "dei" if tag.startswith("Entity") else tax, tag, i))
    return pd.DataFrame(rows, columns=["item", "tax", "tag", "place"]).drop_duplicates(["item", "tax", "tag"])


def to_wide(f):
    """f: one row per fact: cik, tax, tag, unit, val, a (first day or None), b (last day), accn, form, filed  ->  one row per report and period, columns as in the open copy."""
    f = f.merge(_index(), on=["tax", "tag"])
    a, b = pd.to_datetime(f.a, errors="coerce"), pd.to_datetime(f.b, errors="coerce")
    days = (b - a).dt.days + 1
    f["period_kind"] = np.select([f.a.isna()] + [days.between(x, y) for _, _, x, y in LENGTHS], ["instant"] + [k for k, *_ in LENGTHS], "")
    share = f["item"].isin(SHARES)
    money = f.unit.str.fullmatch(r"[A-Z]{3}(/shares)?") & (f.unit.str.contains("/") == f["item"].str.startswith("eps"))
    f = f[(f.period_kind != "") & b.notna() & np.where(share, f.unit == "shares", money)].copy()
    f["currency"] = f.unit.str[:3].where(~f["item"].isin(SHARES))
    # a report has one currency; some foreign ones add a column in dollars: the one most numbers are in counts, a tie goes to dollars
    c = f.dropna(subset=["currency"]).groupby(["accn", "currency"]).size().reset_index(name="n")
    c["usd"] = c.currency == "USD"
    main = c.sort_values(["n", "usd"]).drop_duplicates("accn", keep="last").set_index("accn").currency
    f = f[f.currency.isna() | (f.currency == f.accn.map(main))]
    # Where a report gives a total and a part of it under another name, the total is wanted (Freeport: sales from contracts 13.171, all sales 13.263 billion; a company's own research next to research paid to a relative)
    total = f["item"].isin(["revenue", "research_and_development"]) & (f.place < 3)
    f["place"] = f.place.where(~total, 0)
    f["order"] = f.val.where(~total, -f.val)
    f = f.sort_values(["place", "order"]).drop_duplicates(["accn", "b", "period_kind", "item"])
    if not len(f):
        return pd.DataFrame()
    key = ["cik", "accn", "form", "filed", "b", "period_kind"]
    w = f.pivot(index=key, columns="item", values="val").reset_index()
    for k in LINES:
        if k not in w:
            w[k] = np.nan
    w["currency"] = w.accn.map(main)
    w["quarters"] = w.period_kind.map({"instant": 0, **{k: n for k, n, *_ in LENGTHS}})
    w = w.rename(columns={"accn": "accession_number", "b": "period_end"})
    w["accepted_at"] = pd.to_datetime(w.filed + " 17:30").dt.tz_localize("America/New_York")
    w["filed_date"], w["period_end"] = pd.to_datetime(w.filed).dt.date, pd.to_datetime(w.period_end).dt.date
    w["period_year"] = [d.year for d in w.period_end]
    return w.drop(columns="filed")


def from_copy(since, folder="w3", ciks=None):
    """Facts of every report filed on or after `since` in the open copy, and the last day it has."""
    import duckdb
    from huggingface_hub import snapshot_download
    snapshot_download(COPY, repo_type="dataset", local_dir=folder, allow_patterns=["data/facts_part_*"])
    db = duckdb.connect()
    db.register("i", _index()[["tax", "tag"]].drop_duplicates())
    got = f"read_parquet('{folder}/data/facts_part_*.parquet')"
    f = db.execute(f"""select cik, taxonomy tax, f.tag, unit, val, start_date a, end_date b, accn, form, filed_date filed from {got} f join i on i.tax = f.taxonomy and i.tag = f.tag
                       where filed_date >= '{since}' and form in {FORMS} and end_date between '2005-01-01' and '2100-01-01'""").df()
    return f, db.execute(f"select max(filed_date) from {got}").fetchone()[0]


def research(ciks, folder="w3"):
    """Research spending of every report by any of its names (LINES), one row per report, last day and length. The older open copy only knows the first name, so software companies (Adobe, Cadence, Take-Two, Tyler) looked as if they spent nothing (found Dec 30, 2026)."""
    import duckdb
    from huggingface_hub import snapshot_download
    snapshot_download(COPY, repo_type="dataset", local_dir=folder, allow_patterns=["data/facts_part_*"])
    db, i = duckdb.connect(), _index()
    db.register("i", i[i["item"] == "research_and_development"][["tax", "tag"]])
    db.register("k", pd.DataFrame({"cik": sorted(ciks)}))
    f = db.execute(f"""select cik, taxonomy tax, f.tag, unit, val, start_date a, end_date b, accn, form, filed_date filed from read_parquet('{folder}/data/facts_part_*.parquet') f join i on i.tax = f.taxonomy and i.tag = f.tag
                       where cik in (select cik from k) and form in {FORMS} and start_date is not null and end_date between '2005-01-01' and '2100-01-01'""").df()
    w = to_wide(f)
    return w[w.research_and_development > 0][["accession_number", "period_end", "period_kind", "currency", "research_and_development"]]


# ---------------------------------------------------------------- the SEC itself
class No(Exception):
    """The SEC said no, or no contact address is set. That is the answer: this step is left out."""


LAST = {}                                           # what the SEC wrote when it said no


def ask(url, state={"last": 0.0, "s": None}):
    import requests
    who = os.environ.get("SEC_CONTACT", "").strip()
    if "@" not in who:
        raise No("no contact address set (the hidden setting SEC_CONTACT)")
    if state["s"] is None:
        state["s"] = requests.Session()
        state["s"].headers.update({"User-Agent": f"AI Fund Tracker {who}", "Accept-Encoding": "gzip, deflate"})
    for again in (0, 1):
        time.sleep(max(0, .2 - (time.time() - state["last"])))
        r = state["s"].get(url, timeout=60)
        state["last"] = time.time()
        if r.status_code == 404:
            return None
        if r.status_code == 403 and "<Code>AccessDenied</Code>" in r.text[:600]:          # the SEC's file store says this for a file that isn't there (Christmas Day, a day not posted yet); a real no is a page that says so
            return None
        if r.status_code in (403, 429):
            LAST["text"] = r.text.replace(who, "(our address)")
            raise No(f"the SEC answered {r.status_code}")
        if r.ok:
            return r
        time.sleep(3)
    r.raise_for_status()


def filed_since(day, ours=None):
    """{company number: newest day} of who filed one of FORMS after `day`, from the SEC's lists of each day. ours: only reports one of these companies has a part in (a parent's report can stand under a subsidiary, so all who filed it together are kept)."""
    out, d = {}, dt.date.fromisoformat(day) + dt.timedelta(1)
    folders = sorted({(x.year, (x.month - 1) // 3 + 1) for x in (d + dt.timedelta(i) for i in range(max(0, (dt.date.today() - d).days) + 1))})
    for y, q in folders:
        base = f"https://www.sec.gov/Archives/edgar/daily-index/{y}/QTR{q}/"
        r = ask(base + "index.json")
        names = sorted(x["name"] for x in r.json()["directory"]["item"] if x["name"].startswith("form.") and x["name"].endswith(".idx")) if r is not None else []
        for name in names:
            on = f"{name[5:9]}-{name[9:11]}-{name[11:13]}"
            if on <= day:
                continue
            r, by = ask(base + name), {}
            for line in (r.text.splitlines() if r is not None else ()):
                at = line.find("edgar/data/")
                if at > 0 and line[:20].split("  ")[0].strip() in FORMS:
                    cik, report = line[at + 11:].split()[0].split("/")[:2]
                    by.setdefault(report, set()).add(cik.zfill(10))
            for ciks in by.values():
                if ours is None or ciks & ours:
                    out.update(dict.fromkeys(ciks, on))
    return out


def from_sec(ciks, since):
    """Facts filed on or after `since`, asked of the SEC company by company."""
    want, rows = set(_index()[["tax", "tag"]].itertuples(index=False, name=None)), []
    for k in sorted(ciks):
        r = ask(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{k}.json")
        if r is None:
            continue
        for tax, tags in r.json().get("facts", {}).items():
            for tag, z in tags.items():
                if (tax, tag) in want:
                    for unit, all_ in z["units"].items():
                        rows += [(k, tax, tag, unit, float(q["val"]), q.get("start"), q["end"], q["accn"], q["form"], q["filed"]) for q in all_ if q["filed"] >= since and q["form"] in FORMS and q.get("val") is not None]
    return pd.DataFrame(rows, columns=["cik", "tax", "tag", "unit", "val", "a", "b", "accn", "form", "filed"])


SHARE_LINES = ["shares_basic_weighted", "shares_diluted_weighted", "shares_outstanding", "eps_basic", "eps_diluted"]


def put_right(w, old, until, kept):
    """Two things the newer copy gets wrong, seen where both copies have the same report (`old`: a = report, cik):
    1. A report that a company files together with its subsidiaries stands under one of the subsidiaries (Duke Energy's under Duke Energy Carolinas, also Southern, NextEra, Prologis). It belongs to the company the old copy names; later ones go the same way.
    2. Of a company with several classes of shares it gives the count of ONE class as if it were all (TKO 74 of 190 million, EVgo). For such companies the share lines of the old copy are kept (`kept`: its rows with only those lines), and what it leaves open is added up from the classes (long_history.by_class). In a report it doesn't have yet, the count stays open: then the last good one is kept (slow.right_shares)."""
    o = old.set_index("a")
    n = w.drop_duplicates("accession_number").set_index("accession_number")[["cik", "filed_date"]].join(o, rsuffix="_old", how="inner").sort_values("filed_date")
    moved = n[n.cik != n.cik_old]
    last = n.drop_duplicates("cik", keep="last")
    parent = dict(zip(last.cik, last.cik_old))
    mine = w.accession_number.map(o.cik)
    late = (w.filed_date.astype(str) > until) & mine.isna()
    w["cik"] = mine.fillna(w.cik.map(parent).where(late)).fillna(w.cik)
    front = w.groupby("accession_number").shares_front.transform("max").notna()          # a total on the front page: one class only, nothing to put right
    both = ~front & mine.notna()
    before = w[mine.notna()].assign(front=front).sort_values("filed_date").drop_duplicates("cik", keep="last").set_index("cik").front          # did its last report in both copies have a total?
    later = late & ~front & w.form.str.startswith("10-") & w.cik.map(before).eq(False)
    w.loc[both | later, SHARE_LINES] = np.nan
    keep = kept[kept.accession_number.isin(set(w[both].accession_number))].dropna(subset=SHARE_LINES, how="all")
    print("reports put under the company they belong to:", len(moved), "and", int(w[late & w.cik.isin(set(moved.cik_old))].accession_number.nunique()), "new ones | no total of shares: as in the old copy", int(w[both].accession_number.nunique()), ", left open", int(w[later].accession_number.nunique()), flush=True)
    return pd.concat([w, keep], ignore_index=True)


def our_companies():
    """The company numbers of every stock on our lists, for what is asked of the SEC itself."""
    from collector import market
    return {r["cik"].zfill(10) for n in ("all_companies.csv", "company_size.csv", "k7_more.csv") for r in market._read(os.path.join(common.DATA, "labels", n)) if r.get("cik")} or None


def add_to(folder="w1", companies=None):
    """Writes every report since the start of the year before last next to the old open copy in `folder`. Where both have a report, this one counts (long_history.py leaves the old row out): the old copy often takes a part of the sales for all of them (Humana, first half of 2025: 2.7 in place of 64.5 billion)."""
    import duckdb
    db = duckdb.connect()
    until = str(db.execute(f"select max(filed_date) from read_parquet('{folder}/data/fundamentals_wide/period_year=*/*.parquet', union_by_name=true)").fetchone()[0])
    f, copy_to = from_copy(f"{dt.date.today().year - 2}-01-01")
    said = {"ran": common.COLLECTED_AT, "old_copy_to": until, "newer_copy_to": copy_to, "sec": ""}
    try:
        late = filed_since(copy_to, companies)
        more = from_sec(late, copy_to)
        f = pd.concat([f[~f.accn.isin(set(more.accn))], more], ignore_index=True)
        said.update(sec="answered", sec_companies=len(late), sec_reports=int(more.accn.nunique()), sec_to=max(late.values(), default=copy_to))
    except No as e:
        said["sec"] = str(e)
    old = f"read_parquet('{folder}/data/fundamentals_wide/period_year=*/*.parquet', union_by_name=true)"
    kept = db.execute(f"select cik, accession_number, form, period_end, period_kind, quarters, currency, accepted_at, filed_date, year(period_end) period_year, {', '.join(SHARE_LINES)} from {old} where filed_date >= '{dt.date.today().year - 2}-01-01'").df()
    kept["filed_date"], kept["period_end"] = pd.to_datetime(kept.filed_date).dt.date, pd.to_datetime(kept.period_end).dt.date
    kept["accepted_at"] = pd.to_datetime(kept.accepted_at, utc=True).dt.tz_convert("America/New_York")
    w = put_right(to_wide(f), db.execute(f"select accession_number a, any_value(cik) cik from {old} group by 1").df(), until, kept)
    late = w[w.filed_date.astype(str) > until]
    said.update(reports=int(w.accession_number.nunique()), reports_after_old_copy=int(late.accession_number.nunique()), newest=str(max(w.filed_date)))
    if len(w) < 100000 or w.accession_number.nunique() < 20000:
        raise SystemExit(f"The newer copy looks cut short: {said}")
    for k in ("fundamentals_wide", "filings"):
        os.makedirs(f"{folder}/data/{k}/newest", exist_ok=True)
    w.to_parquet(f"{folder}/data/fundamentals_wide/newest/part-0.parquet", index=False)
    w.drop_duplicates("accession_number")[["cik", "accession_number", "form", "filed_date", "accepted_at"]].to_parquet(f"{folder}/data/filings/newest/part-0.parquet", index=False)
    with open(STATE, "w") as out:
        json.dump(said, out, indent=1)
    print("newest reports:", said, flush=True)


def check(folder="w1"):
    """Reports both sources have: how often is each number the same?"""
    import duckdb
    db = duckdb.connect()
    old = db.execute(f"select * from read_parquet('{folder}/data/fundamentals_wide/period_year=*/*.parquet', union_by_name=true) where filed_date >= '2026-07-20'").df()
    f, _ = from_copy("2026-07-20")
    new = to_wide(f[f.accn.isin(set(old.accession_number))])
    # the SEC's quarterly files round the last day to the end of the nearest month
    near = lambda d: (pd.to_datetime(d) + pd.Timedelta(days=15)).dt.to_period("M").dt.start_time - pd.Timedelta(days=1)
    for x in (old, new):
        x["m"] = near(x.period_end)
    m = old.drop_duplicates(["accession_number", "m", "period_kind"]).merge(new.drop_duplicates(["accession_number", "m", "period_kind"]), on=["accession_number", "m", "period_kind"], suffixes=("", "_n"))
    print("reports", old.accession_number.nunique(), "also in the newer copy", new.accession_number.nunique(), "| rows", len(m))
    for k in LINES:
        a, b = m[k], m[k + "_n"]
        both = a.notna() & b.notna()
        print(f"{k:28} same {(abs(a - b) <= abs(a) * .001)[both].mean():7.2%} of {both.sum():6}   only old {(a.notna() & b.isna()).sum():5}   only new {(a.isna() & b.notna()).sum():5}")
    return m


if __name__ == "__main__":
    {"check": check, "add": add_to}[sys.argv[1]]()
