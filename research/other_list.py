"""THE LIST FOR FORECASTS OUTSIDE TECH (Dec 29, 2026, 5:40pm). RULE FIXED BEFORE ANY READING.      python other_list.py      saves ../data/labels/other.csv
Every company outside tech, finance, real estate and utilities that was among the 100 biggest of these on ANY deciding day since 2012, gone ones included. No choosing by what happened later. A case will count only on days on which the company was among the 100."""
import numpy as np, pandas as pd
SRC = open("own_etf.py").read(); exec(SRC[SRC.index("def sector(s):"):SRC.index("def finer(")]); m = pd.read_pickle("/tmp/allin/meta.pkl"); U, V = np.load("/tmp/allin/U.npy"), np.load("/tmp/allin/value.npy", mmap_mode="r"); DT = np.array(m["DATES"]); S = np.array([sector(int(q)) for q in m["SIC"]]); ok = np.isin(S, ["XLV", "XLI", "XLE", "XLP", "XLY", "XLB", "VOX"]); A = int(np.searchsorted(DT, "2012-01-03")); seen = {}
for t in range(A, len(DT), 3):
    v = np.where(U[t] & ok, V[t], -1); j = np.argsort(-v)[:100]
    for a in j[v[j] > 0]: seen.setdefault(str(m["CIK"][a]), []).append((t, a))
r = [(str(m["SYM"][x[-1][1]]), c, S[x[-1][1]], len(x), DT[x[0][0]], DT[x[-1][0]]) for c, x in seen.items()]; d = pd.DataFrame(r, columns=["ticker", "ciks", "area", "looks", "first", "last"]).sort_values("looks", ascending=False); dup = d.ticker.duplicated(keep=False) | d.ticker.isin(["nan", ""]); d.loc[dup, "ticker"] = d.ticker[dup] + "_" + d.ciks[dup].str.lstrip("0"); d.to_csv("../data/labels/other.csv", index=False); print(len(d), d.area.value_counts().to_dict()); print(d.ticker.tolist()[:60], d.ticker.tolist()[-25:])
