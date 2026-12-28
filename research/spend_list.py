"""Makes data/labels/company_size.csv for the second pretend account (collector/pair.py): each US stock's number of shares and its research spending over the newest four quarters, from SEC reports.    LAB= python research/spend_list.py
Run by hand about every three months, after data/long is gathered again (Research data: long_history numbers). Research spending changes slowly: in the test it made no difference if it was known three months late."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *
LAB_ = os.path.join(HERE, "..", "data", "labels", "")
own = pd.read_csv(LAB_ + "trend_stocks.csv"); own = own[own.us_ticker.notna()].drop_duplicates("us_ticker")
co = pd.read_csv(LONG + "companies.csv", dtype={"cik": str}); num = pd.read_csv(LAB_ + "sec_numbers.csv")
cusip = dict(zip(num.ticker, num.sec_number)); cik = dict(zip(co.k, co.cik)); plain = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper())
late = co[co["last"] >= "2026-09-01"]; sym = {plain(s): c for s, c in zip(late.symbol, late.cik)}
n = NUM.sort_values("public"); rows = []
new = {c: g for c, g in n[n.public >= "2025-10-01"].groupby("cik")}
for t in own.us_ticker:
    c = cik.get(cusip.get(t)) or sym.get(plain(t))
    g = new.get(c)
    if g is None:
        continue
    r = g[g.end == g.end.max()].iloc[-1]; sh = r.shares_out if r.shares_out == r.shares_out else r.shares
    rd = r.research_and_development
    if sh != sh:                                # the newest report gives no count (Bristol-Myers): the last one that did, at most 2 years old, in today's shares
        o = n[(n.cik == c) & (n.shares_out.notna() | n.shares.notna()) & (n.public >= "2024-09-01")]
        if len(o):
            o = o[o.shares.notna()] if o.shares.notna().any() else o      # rather the average that was in investors' hands: the other can include shares the company bought back
            o = o.iloc[-1]; sh = o.shares if o.shares == o.shares else o.shares_out
    if sh == sh and sh > 0:
        rows.append((t, c, int(sh), int(rd) if rd == rd and rd > 0 else "", r.public[:10], (E0 + pd.Timedelta(days=int(r.end))).strftime("%Y-%m-%d")))
d = pd.DataFrame(rows, columns=["ticker", "cik", "shares", "research", "public", "quarter"]).sort_values("ticker")
d.to_csv(LAB_ + "company_size.csv", index=False)
print(len(own), "stocks owned,", len(d), "with shares,", (d.research != "").sum(), "with research spending; newest report", d.public.max())
