"""Quick checks (a few seconds) for problems found and fixed on Dec 24, 2026, so they can't come back.
Run with:  python tests/checks.py      Nothing here touches the real data folder."""
import csv
import datetime as dt
import numpy as np
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collector import archive, common, health, ids, launches, market, paper, papercheck, prices, site_data      # noqa: E402
from collector.readers import capitalgroup, cohensteers, davis      # noqa: E402

BAD = []


def check(ok, what):
    print(("ok       " if ok else "PROBLEM  ") + what)
    if not ok:
        BAD.append(what)


def write(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


common.DATA = tempfile.mkdtemp()
market.ROOT = os.path.join(common.DATA, "market")

# calendar
days = health.trading_days("2026-12-21", "2027-01-05")
check("2026-12-25" not in days and "2027-01-01" not in days and "2026-12-24" in days, "Christmas and New Year's Day are not trading days")
check(common.is_trading_day(dt.date(2015, 6, 19)) and not common.is_trading_day(dt.date(2026, 6, 19)), "Juneteenth is a holiday only since 2022")
early = ["2026-12-24", "2026-12-28", "2026-12-29"]
check(prices.first_close("2026-12-24T19:00:00Z", early) == "2026-12-28", "data that came in after a 1pm close is not bought the same day")
check(prices.first_close("2026-12-29T20:00:00Z", early) == "2026-12-29", "data that came in by 3pm is bought at that day's close")

# the same fund and day twice in one batch (VanEck's weekend rows are Friday's)
row = lambda d: common.stats_row("AAA", dt.date.fromisoformat(d), d, shares_outstanding=10, nav=5, shares_method="reported", shares_margin="exact", source="t")
n = common.save_stats([row("2026-12-18"), row("2026-12-19"), row("2026-12-20")])
with open(os.path.join(common.DATA, "fund_stats.csv")) as f:
    check(n == 1 and len(list(csv.DictReader(f))) == 1, "a weekend copy of Friday's fund numbers is saved once")


# a fund's own split is not investors' money or a crash
def fund(shares, navs):
    by = {f"2026-12-{10 + i}": {"nav": p, "shares_outstanding": s, "net_assets_usd": 1000.0} for i, (s, p) in enumerate(zip(shares, navs))}
    site_data.fund_splits(by)
    return [round(v["shares_outstanding"]) for v in by.values()], [round(v["nav"], 2) for v in by.values()]


check(fund([100, 100, 200, 202], [10, 10.1, 5.05, 5.1]) == ([200, 200, 200, 202], [5, 5.05, 5.05, 5.1]), "a 2-for-1 fund split is taken out")
check(fund([100, 100, 100, 300], [9, 9, 3, 3.1])[0] == [300, 300, 300, 300], "... also when the share count is posted a day later")
check(fund([1000, 1000, 100], [2, 2, 20.5])[0] == [100, 100, 100], "... and a 1-for-10 reverse split")
check(fund([100, 100, 210], [10, 10, 9.9]) == ([100, 100, 210], [10, 10, 9.9]), "real money doubling a fund is left alone")
check(fund([100, 100, 100], [10, 10, 5])[1] == [10, 10, 5], "a real 50% crash is left alone")

# a stock split does not change a pretend trade
check(market.before_splits({"X": [("2026-12-15", 3.0)]}, "X", "2026-12-14") == 3 and
      market.before_splits({"X": [("2026-12-15", 3.0)]}, "X", "2026-12-15") == 1, "prices from before a stock split are put on today's scale")

# one signal is logged and counted once, even when a late file changes its wording
paper.LEDGER = os.path.join(common.DATA, "paper", "signals.csv")
dates = health.trading_days("2026-12-14", "2027-02-26")
sig = lambda s, d, detail: {"signal": s, "date": d, "known_at": d + "T23:00:00Z", "side": "buy", "kind": "area", "id": "Space", "ticker": "", "name": "Space", "detail": detail}
from collector import paused
check(paused.OFF == {"signals", "combos", "baskets", "trends", "niches"}, "everything but the three-team account is paused")
check(paper._update_ledger([sig("area_turn", dates[5], "Net $1M")], dates[:6]) == [], "a paused strategy records nothing")
if os.path.exists(paper.LEDGER):
    os.remove(paper.LEDGER)
paused.OFF.clear()
paper._update_ledger([sig("area_turn", dates[5], "Net $1M"), sig("new_buy", dates[5], "AAA (One)")], dates[:6])
paper._update_ledger([sig("area_turn", dates[5], "Net $2M"), sig("new_buy", dates[5], "AAA (One)"), sig("new_buy", dates[5], "BBB (Two)")], dates[:6])
paper._update_ledger([sig("area_turn", dates[7], "Net $3M")], dates[:8])
rows = paper._update_ledger([sig("area_turn", dates[40], "Net $4M")], dates[:41])
check([r["signal"] for r in rows].count("area_turn") == 2, "a signal is logged once per 20 days, then can fire again")
check([r["signal"] for r in rows].count("new_buy") == 2, "each fund's new buy is still logged")
old = [sig("area_turn", dates[3], "a"), sig("area_turn", dates[3], "b"), sig("area_turn", dates[30], "c")]
check(paper._once(old, {d: i for i, d in enumerate(dates)})[1] == 1, "repeats logged in the past are not scored twice")

# the Nasdaq list on a holiday or weekend
launches.CHANGES = os.path.join(common.DATA, "status", "symbol_changes.csv")
os.makedirs(os.path.join(common.DATA, "status"))
head = "Symbol|Security Name|ETF|Test Issue\n"
launches.snapshot(head + "AA|Alpha|N|N\n", "2026-12-23")
launches.snapshot(head + "AB|Alpha|N|N\n", "2026-12-24")
for d in ("2026-12-25", "2026-12-25", "2026-12-26", "2026-12-27"):
    launches.snapshot(head + "AB|Alpha|N|N\n", d)
with open(launches.CHANGES) as f:
    check(len(list(csv.DictReader(f))) == 1, "a ticker change is logged once, not again on every holiday run")
check(sorted(os.listdir(os.path.join(archive.nasdaq_folder(), "2026-12-24"))) == [archive.CHANGES], "the list is saved once a day, as changes")
launches.snapshot(head + "AB|Alpha|N|N\nZZ|Zé 中|Y|N", "2026-12-28")
launches.snapshot(head + "ZZ|Zé 中|Y|N\n", "2027-01-04")
check(archive.nasdaq("2026-12-23") == head + "AA|Alpha|N|N\n" and archive.nasdaq("2026-12-28") == head + "AB|Alpha|N|N\nZZ|Zé 中|Y|N"
      and archive.newest_file("2027-01-04").endswith(archive.FULL), "every day's list can be rebuilt exactly, with a full copy each month")
with open(os.path.join(archive.nasdaq_folder(), "2026-12-24", archive.CHANGES), "wb") as f:
    f.write(b"broken")
launches.snapshot(head + "ZZ|Zé 中|Y|N\n", "2027-01-05")
check(archive.nasdaq("2027-01-05") == head + "ZZ|Zé 中|Y|N\n", "a broken old copy doesn't stop new ones")


# fund pages: one packed file per run
class Page:
    status_code, headers = 200, {"Content-Type": "application/json"}

    def __init__(self, text):
        self.text = text


text = "Página\r\n中文 " + "x" * 300
common.keep_page("https://a", Page(text))
common.keep_page("https://b", Page(text + "b"))
common.keep_page("https://a", Page(text))
common.save_pages()
common.keep_page("https://a", Page(text + "new"))
common.save_pages()
got = archive.pages(common.COLLECTED_AT[:10])
check([(p["url"], p["text"]) for p in got] == [("https://a", text), ("https://b", text + "b"), ("https://a", text + "new")], "saved pages read back exactly")

# a broken paper page is reported
papercheck.CRASH_LOG = os.path.join(common.DATA, "crash.txt")
with open(papercheck.CRASH_LOG, "w") as f:
    f.write("boom")
check(any("CRASHED" in x for x in papercheck.problems("2026-12-22", {"trades": []})), "a crashed paper page turns the run red")

# funds for the rest of the market stay out of the paper trading, and get sensible themes
fs = {"AIQ": {"company": "A", "theme": "AI and software", "group": ""}, "DTCR": {"company": "B", "theme": "Cloud and data centers", "group": ""},
      "XLF": {"company": "C", "theme": "Banks and insurance", "group": "wide"}, "XLRE": {"company": "C", "theme": "Real estate", "group": "wide"},
      "JAVA": {"company": "D", "theme": "Whole market", "group": "wide"}}
H = lambda f, w, v: {"fund": f, "company": fs[f]["company"], "weight": w, "value": v}
bank = [H("AIQ", 0.1, 5e6), H("XLF", 10, 5e9), H("JAVA", 3, 1e8)]
tower = [H("DTCR", 9, 1e7), H("XLRE", 8, 7e8)]
sizes = {v["theme"]: 1 for v in fs.values()}
check(site_data.site_theme(bank, fs, sizes) == "Banks and insurance", "a bank an AI fund owns a little of is a bank")
check(site_data.site_theme(tower, fs, sizes) == "Cloud and data centers", "a data center landlord stays with data centers")
kept = site_data.only({"AIQ", "DTCR"}, [{"id": "JPM", "holders": bank}, {"id": "WFC", "holders": bank[1:]}], fs)
check([(x["id"], x["funds"], x["theme"]) for x in kept] == [("JPM", 1, "AI and software")], "the paper trading doesn't see the wide funds")

# a bare foreign ticker is not the US company with the same letters
us = {"name": "AMERICAN AIRLINES GROUP INC", "security_id": "X"}
line = {"line_type": "stock", "ticker": "AAL", "cusip": "ACI2WVZ09", "name": "ANGLO AMERICAN PLC COMMON STOCK", "security_id": "X"}
check(ids.another_company(line, us) and ids.mixed_up(line, {"TICKER:AAL:US": us}), "Anglo American is not American Airlines")
check(not ids.another_company(dict(line, cusip="02376R102"), us), "a line with a real US code is left alone")
check(not ids.another_company({"cusip": "008474959", "name": "AGNICO EAGLE MINES LTD COMMON STOCK"}, {"name": "AGNICO EAGLE MINES LTD"}), "the same company is still matched")

# new readers
page = '"CGUS daily prices as of 2026-12-24","variableMeasured":[{"@type":"PropertyValue","name":"NAV","value":43.78,"unitText":"USD"}] \\"navChangeAmount\\":\\"0.32\\"'
check(capitalgroup.nav_on(dt.date(2026, 12, 23), capitalgroup.read_page(page)) == 43.46, "Capital Group: the holdings day's price is worked back from the next day's")
check(capitalgroup.nav_on(dt.date(2026, 12, 22), capitalgroup.read_page(page)) is None, "... and not guessed when the page is two days on")
r_ = capitalgroup.to_row("CGUS", dt.date(2026, 12, 23), "x", {"securityName": "MICROSOFT CORP COMMON STOCK USD.00000625", "ticker": "MSFT", "cusip": "594918104", "assetClass": "Equity", "sharesOrPrincipalAmount": "10.00", "marketValue": "4602.0", "percentageOfNetAssets": "6.31"})
check((r_["name"], r_["line_type"], r_["price_usd"], r_["weight_pct"]) == ("MICROSOFT CORP", "stock", 460.2, 6.31), "Capital Group: a stock line")
lab_, rows_ = davis.read_holdings('"Davis Select Financial ETF All Holdings as of 12/24/26"\nName,Ticker,"Weighting (%)",Shares,"Market Value ($)",Country,CUSIP\n"Berkshire","BRK B",6.49,"51,604","30,334,895",,084670702,2073390\n"Cash Component",,2.58,,,,,,\n')
out_ = [davis.to_row("DFNL", dt.date(2026, 12, 24), lab_, r, 1e8) for r in rows_]
check([(x["ticker"], x["line_type"], x["market_value_usd"]) for x in out_] == [("BRK.B", "stock", 30334895.0), ("", "cash", 2580000.0)], "Davis: a stock and the cash line")
try:
    cohensteers.read({"fullHoldings": [{"asOfDate": "2026-12-24T"}, {"asOfDate": "2026-12-23T"}]})
    check(False, "Cohen & Steers: a page with two dates is refused")
except RuntimeError:
    check(True, "Cohen & Steers: a page with two dates is refused")

check([prices.yahoo_symbol(t) for t in ("REI-U CN", "BP. LN", "LAND LN", "BRK.B", "RY CN")] == ["REI-UN.TO", "BP.L", "LAND.L", "BRK-B", "RY.TO"], "foreign tickers become the right price symbols")
check([cohensteers.ticker_of(t) for t in ("LAND.LN", "REI-U.CN", "WELL", "BRK.B")] == ["LAND LN", "REI-U CN", "WELL", "BRK.B"], "Cohen & Steers: a dot and an exchange are split")

air = {("AIR", "FP"), ("EADSF", "US")}
check([prices.with_exchange("AIR", air), prices.with_exchange("AIR", {("AIR", "US")}), prices.with_exchange("SM", {("SM", "PM")}), prices.with_exchange("BRK.B", {("BRK/B", "US")}),
       prices.with_exchange("NEW", None), prices.with_exchange("000660 KS", {("000660", "KS")})] == ["AIR FP", "AIR", "", "BRK.B", "NEW", "000660 KS"], "a foreign ticker without its exchange is not the US company with the same letters")

# no half-merged files
left = [p for d, _, fs in os.walk(common.ROOT) if ".git" not in d and "node_modules" not in d for p in (os.path.join(d, f) for f in fs)
        if p.endswith((".csv", ".json", ".py", ".js", ".html", ".md")) and "/raw/" not in p and b"\n<<<<<<< " in open(p, "rb").read()]
check(not left, f"no file has leftover merge marks {left[:3]}")

# the 13 funds added Dec 27, 2026
from collector.readers import blackrock, federated, guinness, mfs, oakmark, virtus
import collections, csv as csv_, glob
rows_ = list(csv_.DictReader(open(os.path.join(common.ROOT, "funds.csv"), encoding="utf-8")))
kinds = collections.defaultdict(set)
for r in rows_:
    kinds[r["company"]].add(r["bucket"])
check(all(len(k) == 1 for k in kinds.values()), f"every company has one label in funds.csv {[c for c, k in kinds.items() if len(k) > 1]}")
check(len({r["ticker"] for r in rows_}) == len(rows_), "no fund is listed twice")
check([common.guess_line_type("AAPL US 01/15/27 C350", "", "AAPL  270115C00350000"), common.guess_line_type("Apple Inc", "", "AAPL")] == ["option", "stock"], "an option written as a code is not a stock")
fx = {"Ticker": "EUR", "Name": "EUR/USD", "Asset Class": "Forwards", "Market Value": "44,376.71", "Weight (%)": "0.04", "Quantity": "-845,000.00", "Exchange": "-", "Market Currency": "USD"}
r_ = blackrock.to_row("BILT", dt.date(2026, 12, 24), "x", fx)
check((r_["line_type"], r_["shares"], r_["ticker"]) == ("other", None, ""), "BlackRock: a currency forward is not a stock")
check(blackrock.bloomberg_ticker("AENA", "Bolsa De Madrid") == "AENA SM", "BlackRock: Madrid")
check([guinness.full_ticker(*x) for x in (("NESN", "H57312649"), ("SU.FP", "F86921107"), ("AVGO", "11135F101"), ("ETN", "G29183103"), ("2020", "G04011105"), ("BKT", "G7S0C8107"), ("XYZ", "Z12345678"))]
      == ["NESN SW", "SU FP", "AVGO", "ETN", "2020 HK", "RKT LN", ""], "Guinness Atkinson: each foreign ticker gets its home exchange")

def line_(name, value, total, price, kind="Common Stock"):
    return {"name": name, "CUSIP": name, "ticker": name, "securityType": kind, "marketValue": value, "price": price, "marketValueWeight": round(value / total * 100, 4)}
one_, two_ = [("A", 60, 6), ("B", 39.9, 3), ("C", 0.1, 1)], [("A", 61, 6.1), ("B", 40.5, 3.04), ("C", 0.1, 1)]
sets_ = federated.day_sets([line_(n, v * 1e6, 101.6e6, p) for n, v, p in two_[:2]] + [line_(n, v * 1e6, 100e6, p) for n, v, p in one_] + [line_(n, v * 1e6, 101.6e6, p) for n, v, p in two_[2:]])
check([sorted((h["name"], h["price"]) for h in s) for s in sets_] == [[("A", 6), ("B", 3), ("C", 1)], [("A", 6.1), ("B", 3.04), ("C", 1)]], "Federated Hermes: two days in one answer are pulled apart")
check(len(federated.day_sets([line_(n, v * 1e6, 100e6, p) for n, v, p in one_])) == 1, "Federated Hermes: ... and one day stays one day")
try:
    federated.day_sets([line_(n, v * 1e6, 100e6, p) for n, v, p in one_[:1]] + [line_(n, v * 1e6, 101.6e6, p) for n, v, p in two_])
    check(False, "Federated Hermes: a day that doesn't add up is refused")
except RuntimeError:
    check(True, "Federated Hermes: a day that doesn't add up is refused")
page = '<table><tr><th>CUSIP/SEDOL</th><th>Ticker</th><th>Securities (on 12-24-26)</th><th>Shares or Par Amount</th><th>Value</th><th>Percent of Net Assets</th><th>GICS Sectors</th><th>Country</th></tr>' + "".join(
    f"<tr>{''.join(f'<td>{c}</td>' for c in x)}</tr>" for x in (("594918104", "MSFT US", "MICROSOFT CORP", "10.00", "$990.00", "99.00%", "IT", "US"), ("CASH", "CASH", "Cash", "-", "$10.00", "1.00%", "-", "-"), ("SWEEP", "CASH", "Cash", "-", "$10.00", "1.00%", "-", "-"))) + "</table>"
check([(r[0]) for r in mfs.read_holdings(page)[1]] == ["594918104", "SWEEP"], "MFS: cash is counted once")
r_ = oakmark.to_row("OAKM", dt.date(2026, 12, 23), "x", {"issue_name": "ACCENTURE PLC CL A COMMON STOCK USD.0000225", "ticker": "ACN", "isin": "IE00B4BNMY34", "cusip": "G1151C101", "sedol": "B4BNMY3", "shares_held": "120304.0", "base_market_value": "26934862.56", "weight": "2.24654753"})
check((r_["name"], r_["line_type"], r_["price_usd"]) == ("ACCENTURE PLC CL A", "stock", 223.89), "Oakmark: a stock line")
check(virtus.read_page("<p>NAV $ 78.7748</p> +0.68 Change (as of 12/23/2026) Shares Outstanding 13,200,004 (as of 12/23/2026) Net Assets $ 1,039,827,753 (as of 12/22/2026)") is None, "Virtus: numbers from two different days are refused")
from collector import trend_list
saved_ = common.holdings_path
import tempfile
with tempfile.TemporaryDirectory() as tmp_:
    common.holdings_path = lambda f, d: os.path.join(tmp_, "first.csv")
    open(os.path.join(tmp_, "first.csv"), "w").write("security_id\nOLD\n")
    got_ = [trend_list._from_start("F", s, {"F": d}) for s, d in (("OLD", ["2026-12-23", "2026-12-24"]), ("NEW", ["2026-12-23", "2026-12-24"]), ("NEW", ["2026-12-24"]), ("OLD", ["2026-12-2%d" % i for i in range(1, 5)]))]
common.holdings_path = saved_
check(got_ == [True, False, True, False], "a new fund's opening list is not a purchase, even when two days come at once")

# an incomplete file is refused, a real one never is
from collector.readers import filepoint
def list_(k, n=40, scale=1.0):
    """a fund of n stocks, biggest first, cut to the first k"""
    w = [2 * (n - i) / (n * (n + 1)) * 100 for i in range(n)]
    return [{"name": f"S{i}", "line_type": "stock", "weight_pct": w[i] * scale, "market_value_usd": w[i] * 1e4, "shares": 10} for i in range(k)]
with tempfile.TemporaryDirectory() as tmp_:
    old_data, common.DATA = common.DATA, tmp_
    d1, d2 = dt.date(2026, 12, 23), dt.date(2026, 12, 24)
    common.save_holdings("F", d1, list_(40))
    says = [bool(common.incomplete("F", d2, x)) for x in (list_(40), list_(20), list_(30), list_(36), [], list_(40) + list_(40), list_(39))]
    swapped = list_(40)
    for r in swapped[:20]:
        r["name"] = "N" + r["name"]
    says.append(bool(common.incomplete("F", d2, swapped)))
    says.append(bool(common.incomplete("NEWFUND", d2, list_(40))))
    try:
        common.save_holdings("F", d2, list_(20)); kept = True
    except common.IncompleteFile:
        kept = os.path.exists(common.holdings_path("F", d2))
    head_ = "Date,Account,StockTicker,CUSIP,SecurityName,Shares,Price,MarketValue,Weightings,NetAssets,SharesOutstanding,CreationUnits,MoneyMarketFlag\n"
    text_ = head_ + "12/28/2026,F,A,,S0,1,1,1,40%,1,1,1,\n" + "12/28/2026,G,A,,S0,1,1,1,60%,1,1,1,\n12/28/2026,G,B,,S1,1,1,1,40%,1,1,1,\n"
    rep_ = filepoint.collect("Test", "x.csv", text_, {"F", "G"})
    common.DATA = old_data
old_data, common.DATA = common.DATA, os.path.join(common.ROOT, "data")     # the real files
check(says == [False, True, True, True, True, True, False, False, False], f"incomplete lists are refused; whole ones, one sale, a big reshuffle and a new fund are not {says}")
check(not kept, "... and nothing is saved for that day")
check("FAILED" in rep_["funds"]["F"] and rep_["funds"]["G"].startswith("saved") and rep_["problems"] == ["F"], "one broken fund in a shared file doesn't stop the others")
bad_ = [p for p in glob.glob(os.path.join(common.DATA, "holdings", "*", "*.csv")) if common.incomplete(p.split(os.sep)[-2], dt.date.fromisoformat(os.path.basename(p)[:10]), list(csv_.DictReader(open(p, encoding="utf-8"))))]
check(not bad_ and len(glob.glob(os.path.join(common.DATA, "holdings", "*", "*.csv"))) > 1000, f"every file saved so far passes that test {bad_[:3]}")
sym_ = list(csv_.DictReader(open(os.path.join(common.DATA, "labels", "price_symbols.csv"), encoding="utf-8")))
common.DATA = old_data
check(len({r["id"] for r in sym_}) == len({r["symbol"] for r in sym_}) == len(sym_), "price symbols: one per stock, no symbol twice")
check(mfs.to_row("MFSV", dt.date(2026, 12, 24), "x", ["594918104", "MSFT US", "MICROSOFTCORP", "10", "$10", "1%", "", ""], {"594918104": "MICROSOFT CORP"})["name"] == "MICROSOFT CORP", "MFS: run-together names are cleaned")

src_ = open(os.path.join(common.ROOT, "data", "labels", "trend_log.csv"), encoding="utf-8").read().splitlines()
rows_all = list(csv_.DictReader(open(os.path.join(common.ROOT, "funds.csv"), encoding="utf-8")))
wide_new = {r["company"] for r in rows_all if "Dec 27, 2026" in r["notes"]} - {r["company"] for r in rows_all if "Dec 27, 2026" not in r["notes"]}
check(not [x for x in src_ if x.startswith("2026-12-27") and "Bought by" in x and any(c in x.split("Bought by")[1] for c in wide_new)], "the log has no purchase by a fund company on the day it was added")

# the five funds added after those
from collector.readers import americanbeacon, harbor, thrivent, touchstone
l_, r_ = thrivent.read_holdings('ETFTicker,AsOfDate,Ticker,CUSIP,ISIN,SecurityName,Quantity,PercentOfNetAssets,MarketValue,MaturityDate,CouponRate\nTMVE,12/24/2026,AYI,00508Y102,US00508Y1029,"ACUITY INC COMMON STOCK USD.01",10.0,1.3,3000.0,,0.0\n"Fine print.",,,,,,,,,,\n', "TMVE")
x_ = thrivent.to_row("TMVE", dt.date(2026, 12, 23), l_, r_[0])
check((l_, len(r_), x_["name"], x_["price_usd"]) == ("12/24/2026", 1, "ACUITY INC", 300.0), "Thrivent: a stock line, without the fine print")
nav_ = [{"fundKey": "X", "marketDate": "2026-12-24", "nav": 17.442174, "navChange": 0.113406}]
check([thrivent.nav_on(dt.date(2026, 12, d), nav_, "X") for d in (24, 23, 22)] == [17.442174, 17.328768, None], "Thrivent: the price of the holdings' own day, never a guess")
check(touchstone.read_page('<b>Full Holdings</b> as of 12/28/2026 "netAssetValue": "39.65", "asOfDateNavString": "12/24/2026"') == ("12/28/2026", 39.65, "12/24/2026"), "Touchstone: the date and price come from the page")
u_ = americanbeacon.read_page('href="/downloads/holdings/12222026_MGNR_Holdings.csv" href="/downloads/holdings/12232026_MGNR_Holdings.csv" Fund Details as of 12/24/2026 Ticker MGNR Shares Outstanding 25,500,001', "MGNR")
check(u_ == ("https://americanbeaconfunds.com/downloads/holdings/12232026_MGNR_Holdings.csv", "12/24/2026", 25500001.0), "American Beacon: the newest file on the page")
h_ = [["ELI LILLY & CO [LLY]", "EQUITY", "", "532457108", "10", "60", "600.00", "60.0"], ["BALL CORP [BALL]", "EQUITY", "", "058498106", "7", "50", "350.00", "35.0"], ["Total", "--", "--", "--", "--", "--", "950.00", "95.0"],
      ["Cash and Other Assets Less Liabilities"] + ["--"] * 6 + ["5.0"], ["Total Net Assets"] + ["--"] * 6 + ["100.0"]]
g_ = harbor.to_rows("GDIV", dt.date(2026, 12, 23), "12/23/2026", h_)
check([(x["ticker"], x["market_value_usd"], round(x["weight_pct"], 2)) for x in g_] == [("LLY", 600.0, 60.0), ("BALL", 350.0, 35.0), ("", 50.0, 5.0)], "Harbor: stocks and the cash worked out from its percent")
try:
    harbor.to_rows("GDIV", dt.date(2026, 12, 23), "12/23/2026", h_[1:]); check(False, "Harbor: a list that doesn't add up to its own total is refused")
except RuntimeError:
    check(True, "Harbor: a list that doesn't add up to its own total is refused")

# the five funds for stores, travel and everyday goods
from collector.readers import dana, davis, hotchkis, soundincome
hw_ = hotchkis.read_navs("Fund Name,Fund Ticker,CUSIP,Net Assets,Shares Outstanding,NAV,Rate Date\nx,HWZZ,1,472217.44,20000.000,23.61,12/24/2026\n")
row_ = {"Account": "HWZZ", "Date": "12/28/2026", "NetAssets": "368028815.04", "SharesOutstanding": "5404268"}
s_, n_ = hotchkis.share_count(row_, hw_)
check(s_["shares_outstanding"] == 15587836 and s_["as_of"] == "2026-12-24", "Hotchkis: the whole fund counted in ETF shares, never the file's mix of two kinds of shares")
check(hotchkis.share_count({**row_, "Date": "12/29/2026"}, hw_) == (None, "shares outstanding waiting: the NAV is for 2026-12-24"), "Hotchkis: waits for the price of the same day")
check(hotchkis.share_count(row_, {})[1].endswith("NOT estimated"), "Hotchkis: no price is reported as a problem")
check(davis.SLUGS.keys() >= set(common.funds_for("Davis")) and touchstone.FUNDS.keys() >= set(common.funds_for("Touchstone")), "Davis and Touchstone: every fund has its address")
check([common.funds_for(m.COMPANY) and True for m in (dana, soundincome, hotchkis)] == [True] * 3, "Dana, Sound Income and Hotchkis: the company names match funds.csv")

# the 90-day clock: not started until DAY_ONE is set, then counts only full days from there
from collector import trends as trends_
fd_ = {"A": ["2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24"], "B": ["2026-12-21", "2026-12-22", "2026-12-24"]}
c_ = trends_.coverage({"A", "B"}, fd_, None)
check(c_["done"] == 0 and c_["since"] is None and c_["likely"] is None, "90-day clock: not started without a day 1")
c_ = trends_.coverage({"A", "B"}, fd_, "2026-12-22")
check(c_["done"] == 2 and c_["since"] == "2026-12-22" and c_["missed"] == ["2026-12-23"], "90-day clock: counts full days from day 1 and names a missed one")
c_ = trends_.coverage({"A", "B"}, fd_, "2026-12-28")
check(c_["done"] == 0 and c_["likely"] == "2027-05-06", "90-day clock: a day 1 still ahead shows day 0")

# the 315 trends (Dec 27, 2026): the hand-kept files agree with each other, and no foreign stock can pass for a US one
lab_ = lambda n: list(csv_.DictReader(open(os.path.join(common.ROOT, "data", "labels", n), encoding="utf-8")))
tr_, homes_, listed_ = lab_("trends.csv"), lab_("trend_homes.csv"), lab_("trend_stocks.csv")
known_ = {r["trend"] for r in tr_}
check(len(known_) == len(tr_) and all(r["area"] and r["description"] for r in tr_), "every trend is there once, with an area and a description")
bad_ = {r["trend"] for r in homes_} - known_ - {trend_list.SKIP} | {x for r in homes_ for x in r["also"].split("; ") if x} - known_
check(not bad_, f"every home is a trend that exists {sorted(bad_)[:5]}")
check(len({r["id"] for r in homes_}) == len(homes_) and len({r["id"] for r in listed_}) == len(listed_), "every stock has one home")
bad_ = known_ - {"Other"} ^ {r["trend"] for r in lab_("trend_phrases.csv")}
check(not bad_, f"every trend has its headline words {sorted(bad_)[:5]}")
same_ = lambda a, b: a.upper().replace("/", ".").replace("-", ".") == b.upper().replace("/", ".").replace("-", ".")
us_ = {t for r in csv_.DictReader(open(os.path.join(common.ROOT, "data", "securities.csv"), encoding="utf-8")) for t in [r["ticker"]] if r["exch_code"][:2] in ("US", "UN", "UW", "UQ", "UR", "UA")}
bad_ = [(r["ticker"], r["name"]) for r in listed_ if r["ticker"] in us_ and not same_(r["ticker"], r["us_ticker"])]
check(not bad_, f"no stock is shown with another company's US ticker {bad_[:5]}")
two_ = collections.Counter(r["us_ticker"] for r in listed_ if r["us_ticker"])
check(not [t for t, n in two_.items() if n > 1], f"no US ticker belongs to two companies on the list {[t for t, n in two_.items() if n > 1][:5]}")

# the three-team account (Dec 27, 2026): its hand-kept lists, and its calendar
from collector import votes
names_ = {r["name"]: r["tickers"] for r in lab_("company_names.csv")}
check(all(names_.get(n) == t for n, t in {"nvidia": "NVDA", "coca cola": "KO", "medtronic": "MDT", "walt disney": "DIS", "exxon mobil": "XOM"}.items()), "company names point at the right stocks")
check(not names_.get("new york times") and not names_.get("first bancorp"), "a name that means many things counts for nobody")
sec_ = lab_("sec_numbers.csv")
check(len({r["sec_number"] for r in sec_}) == len(sec_) and {"NVDA", "XYZ", "BNY", "BRK/B"} <= {r["ticker"] for r in sec_}, "every SEC stock number is one ticker")
check(len(votes.VERSIONS) == len(votes.BY_KEY) == 72 and len({(v["team"], v["every"], v["first"]) for v in votes.VERSIONS}) == 72, "24 versions of each team, each with its own check days")
v_ = votes.VERSIONS[0]
days_ = health.trading_days("2026-12-24", "2027-04-30")
done_ = [days_[0]]
for d_ in days_[1:]:
    if d_ != days_[v_["first"]] and votes.due(v_, done_, days_[0], d_):          # the first planned day is missed: the next run catches up
        done_.append(d_)
check([days_.index(d_) for d_ in done_] == [0, v_["first"] + 1] + list(range(v_["first"] + 21, len(days_), 21)), "a missed check is caught up once, and the plan stays")

# what the deep audit of Dec 30, 2026 found, so that it can't come back
from collector import k7, reports
said_ = lambda n, x, past, last=float("nan"): round(reports.forecast(n, x, past, last), 4)
check(said_("AMD", "First quarter outlook. GAAP Quarterly Financial Results Revenue ($M) $13,377 $9,246 . For the fourth quarter of 2026, AMD expects revenue to be approximately $17 billion, plus or minus 3%.", [13.377]) == 17, "forecast: this quarter's own sales next to last year's are no forecast (AMD)")
check(said_("NTAP", "raised guidance. GAAP Results Q2 FY27 Q2 FY26 Net revenues $ 2,300 $ 1,705 . The Company provided the following guidance for the third quarter of fiscal year 2027: Net revenues are expected to be in the range of: $2.250 billion - $2.400 billion", [2.3]) == 2.325, "forecast: ... NetApp")
check(said_("NXPI", "Guidance for the Fourth Quarter 2026: ($ millions) GAAP Low Mid High Total Revenue $3,750 $3,850 $3,950", [3.786]) == 3.85, "forecast: low, middle and high (NXP)")
check(said_("ATVI", "Company Outlook: GAAP Outlook Non-GAAP Outlook Q3 2018 Net Revenues $ 1,490 $ 1,490 $ 125", [1.641]) == 1.49, "forecast: the same number twice (Activision)")
check(bool(reports.whole("Third Quarter of Fiscal 2027 " + "x" * 13000)) and not reports.whole("announces preliminary results for the third quarter of fiscal 2027 " + "x" * 13000), "a full report in other words counts, an early hint doesn't")
D_ = health.trading_days("2027-01-04", "2027-06-30")
w_ = {"symbols": ["AAA"], "days": D_}
r_ = {"AAA": [{"filed": D_[2], "first_close": D_[3], "growth": 20.0, "meant": 40.0, "asks": 20.0}]}
x_ = lambda h: {"heat": {"recipe": h}, "tech": np.array([True]), "good": np.array([True])}
check(k7.new_jumps(x_(30), w_, 10, r_, set(), lambda k: True) == [], "forecast jump: none while the recipe is hot")
check([k7.new_jumps(x_(5), w_, 4, r_, set(), lambda k: False)[0]["buy_from"], k7.new_jumps(x_(5), w_, 40, r_, set(), lambda k: k < 40)[0]["buy_from"]] == [D_[8], D_[45]], "forecast jump: bought 5 days after the report, or 5 days after the recipe cooled off")
r_["AAA"].append({"filed": D_[38], "first_close": D_[39], "growth": 20.0, "meant": 21.0, "asks": 1.0})
check(k7.new_jumps(x_(5), w_, 41, r_, set(), lambda k: k < 40) == [], "forecast jump: over when the company reports again")

# Dec 30, 2026: the check before a stock is bought (collector/pickcheck.py, k8.pick)
from collector import coverage, k8, pickcheck      # noqa: E402
rows_ = [{"quarter_end": "2026-09-30", "public": "2026-11-05", "sales": "2.31", "sales_ago": "1.18", "report": "x"}]
check(pickcheck.official("PLTR", "2026-11-02", rows_) == (2.31, 1.18, "x") and pickcheck.official("PLTR", "2026-08-03", rows_) is None, "a press release finds the official report of the same quarter")
x_ = {"score": {"climb": np.array([5., 4, 3, 2]), "research": np.array([1., 1, 1, 1]), "votes": np.array([0., 0, 0, 0])}, "far": np.zeros(4, bool), "lead": np.array([40., 30, 20, 10])}
check(k8.pick(x_)[0] == [0, 1] and k8.pick(x_, {0})[0] == [1], "an odd number only takes that stock out of the double downs")
check(not coverage.buyable("LVMUY", {}) and coverage.buyable("LVS", {}) and not coverage.buyable("ABC", {"ABC": "other: PNK"}), "stocks traded over the counter can't be bought")


print("ALL GOOD" if not BAD else f"{len(BAD)} PROBLEMS")
sys.exit(bool(BAD))
