"""Makes data/labels/company_size.csv for the second pretend account (collector/pair.py): each US stock's number of shares and its research spending over the newest four quarters, from SEC reports.    LAB= python research/spend_list.py
Run by hand about every three months, after data/long is gathered again (Research data: long_history numbers). Research spending changes slowly: in the test it made no difference if it was known three months late."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lab import *
from lab import _col
LAB_ = os.path.join(HERE, "..", "data", "labels", "")
own = pd.read_csv(LAB_ + "trend_stocks.csv"); own = own[own.us_ticker.notna()].drop_duplicates("us_ticker")
co = pd.read_csv(LONG + "companies.csv", dtype={"cik": str}); num = pd.read_csv(LAB_ + "sec_numbers.csv")
cusip = dict(zip(num.ticker, num.sec_number)); cik = dict(zip(co.k, co.cik)); plain = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper())
late = co[co["last"] >= "2026-09-01"]; sym = {plain(s): c for s, c in zip(late.symbol, late.cik)}
n = NUM[NUM.public >= "2025-10-01"].sort_values("public"); new = {c: g for c, g in n.groupby("cik")}; rows = []
RATIO = [1, 1.25, 4 / 3, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50] + [1 / z for z in (2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 20, 25, 30, 40, 50)]
from collector import votes
YAHOO = votes._raw(set(own.us_ticker))


def split_since(t, js, row):
    """How many of today's shares one share of the report's day is: the price as it was that day (SEC) / the same day's price in today's shares (Yahoo). A crash moves both, a split only one."""
    q = [float(PRICE[a, i]) / YAHOO[t][DATES[a]][0] for i in js for a in range(row, min(row + 25, N)) if LR[a, i] != 0 and DATES[a] in YAHOO.get(t, {})]
    if len(q) < 3:
        return 1.
    m = float(np.median(q)); b = min(RATIO, key=lambda z: abs(np.log(m / z)))
    if b != 1:
        print("  split:", t, "x", round(b, 3), "measured", round(m, 3))
    return b if abs(np.log(m / b)) < .06 else 1.


for t in own.us_ticker:
    c = next((z for z in (cik.get(cusip.get(t)), sym.get(plain(t))) if z in new), None)
    if c is None:
        continue
    r = new[c][new[c].end == new[c].end.max()].iloc[-1]; sh, rd = r.shares_out, r.research_and_development
    j = [i for i in _col.get(c, []) if np.isfinite(PRICE[N - 40:, i]).any()]
    j = [i for i in j if KS[i] == cusip.get(t)] or [i for i in j if plain(CO.symbol.iloc[i]) == plain(t)]      # not its preferred shares, which cost something else
    x = split_since(t, j, min(int(r.row), N - 1))
    if sh == sh and sh > 0:
        rows.append((t, c, int(sh * x), int(rd) if rd == rd and rd > 0 else "", r.public[:10], max(max(v) for v in YAHOO.values())))
d = pd.DataFrame(rows, columns=["ticker", "cik", "shares", "research", "public", "counted"]).sort_values("ticker")      # counted: the share count is as of this day; later splits are added by collector/pair.py
d.to_csv(LAB_ + "company_size.csv", index=False)
print(len(own), "stocks owned,", len(d), "with shares,", (d.research != "").sum(), "with research spending; newest report", d.public.max())
