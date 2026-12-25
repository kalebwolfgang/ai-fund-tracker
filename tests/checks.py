"""Quick checks (a few seconds) for problems found and fixed on Dec 24, 2026, so they can't come back.
Run with:  python tests/checks.py      Nothing here touches the real data folder."""
import csv
import datetime as dt
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collector import archive, common, health, launches, market, paper, papercheck, prices, site_data      # noqa: E402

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

print("ALL GOOD" if not BAD else f"{len(BAD)} PROBLEMS")
sys.exit(bool(BAD))
