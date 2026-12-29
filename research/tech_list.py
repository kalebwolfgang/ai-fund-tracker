"""Which tech companies to read (Dec 29, 2026): the 100 biggest tech companies on the first trading day of every year, 2011 to 2026, all of them together. Nobody is picked for how it did later, and companies that were bought or failed stay in.   python tech_list.py   -> data/labels/tech.csv"""
from lab import *
src = open(os.path.join(HERE, "own_etf.py")).read(); exec(src[src.index("def sector(s):"):src.index("def finer(")]); SEC = np.array([sector(int(s)) for s in CO.sic.fillna(0)]); U = universe(); V = np.array(value()); TOP_ = 100
last = V.copy() * 0; rows = {}
for y in range(2011, 2027):
    t = max(day(f"{y}-01-03"), 250); v = np.where(U[t] & (SEC == "XLK"), V[t], np.nan)
    for r, j in enumerate(np.argsort(-np.nan_to_num(v, nan=-1))[:TOP_]):
        if np.isfinite(v[j]): rows.setdefault(CIK[j], []).append((y, r + 1, j))
out = []
for c, z in rows.items():
    j = z[-1][2]; s = str(CO.symbol.iloc[j]); alive = CO["last"].iloc[j] >= "2026-06-01"; out.append(dict(ticker=s, name=str(CO.company.iloc[j])[:40].title(), ciks=str(int(c)), years=" ".join(str(q[0]) for q in z), best_place=min(q[1] for q in z), still_here=alive))
d = pd.DataFrame(out).sort_values(["best_place", "ticker"]); d = d[~d.name.str.contains("Collaborative Invt")]; d = d[~d.ticker.isin(["VOCS", "SKIL", "MPAD"])]; dup = d.ticker.duplicated(keep=False)          # three tiny companies whose share count the lab misread as huge (found while reading, Dec 29, 2026)
d["ticker"] = d.ticker; dup = d.ticker.duplicated(keep=False); d.loc[dup, "ticker"] = d.ticker[dup] + "_" + d.ciks[dup]
d.loc[d.ticker == "MRVL", "ciks"] = "1058057 1835632"          # Marvell got a new SEC number in 2021
d.to_csv(os.path.join(HERE, "..", "data", "labels", "tech.csv"), index=False); print(len(d), "companies,", (~d.still_here).sum(), "gone,", d.years.str.split().str.len().sum(), "company-years")
