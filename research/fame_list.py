"""Makes data/labels/company_fame.csv for the third pretend account (collector/trio.py): how often big outlets' stories named each company (last 5, 21, 63 and 250 trading days) and how much place it takes in the funds of managers who pick (13F, sum of its share in each).   python research/fame_list.py
By hand about every three months, best a few days after new 13F reports are in (Feb 17, May 18, Aug 17, Nov 17), after: Actions > News history, gather/news_names.py, and Research data > long_history holders. News may be old: in the test it made no difference if it was 1 to 24 months old. Manager reports 3 to 6 months late lost most of their use."""
import os

import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", ""); L = ROOT + "long/"
size = pd.read_csv(ROOT + "labels/company_size.csv", dtype={"cik": str}); co = pd.read_csv(L + "companies.csv", dtype=str); num = pd.read_csv(ROOT + "labels/sec_numbers.csv"); cusip = dict(zip(num.ticker, num.sec_number))
d = pd.read_csv(L + "news_named.csv.xz", dtype={"day": str, "cik": str}); days = sorted(d.day.unique()); known = set(pd.read_csv(L + "news_names.csv", dtype=str).cik); d = d[d.cik != "all"]; out = size[["ticker", "cik"]].copy()
for name, k in (("news_week", 7), ("news_month", 30), ("news_3_months", 91), ("news_year", 365)):
    out[name] = out.cik.map(d[d.day.isin(days[-k:])].groupby("cik").stories.sum()).fillna(0).astype(int).where(out.cik.isin(known))
h = pd.read_csv(L + "holders.csv.xz", dtype={"k": str}); q = h.quarter.max(); h = h[h.quarter == q].set_index("k")
dead = set(co[co["last"] < "2026-06-01"].k)          # numbers a company no longer uses since it moved its legal home (Atlassian, Aptiv, Labcorp, Rocket Lab, TE Connectivity)
ks = co[co["last"] >= "2026-06-01"].groupby("cik").k.apply(list)


def place(r):
    mine = cusip.get(r.ticker)
    if mine in h.index and mine not in dead:
        return h.weight[mine]
    ok = [k for k in ks.get(r.cik, []) if k in h.index]
    return h.weight[max(ok, key=lambda k: h.pickers[k])] if ok else None


out["managers_place"] = [place(r) for r in out.itertuples()]; out["managers_place"] = out.managers_place.astype(float).round(5); out["news_to"] = f"{days[-1][:4]}-{days[-1][4:6]}-{days[-1][6:]}"; out["managers_to"] = q
for c in ("news_week", "news_month", "news_3_months", "news_year"):
    out[c] = out[c].astype("Int64")
out.sort_values("ticker").to_csv(ROOT + "labels/company_fame.csv", index=False); print(len(out), "stocks,", int(out.news_year.notna().sum()), "with a name to look for,", int(out.managers_place.notna().sum()), "with managers;", out.news_to.iloc[0], q)
