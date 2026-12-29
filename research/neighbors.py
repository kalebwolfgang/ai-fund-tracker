"""NEIGHBORS: small business areas found by the stocks themselves, without labels (Dec 29, 2026).      python neighbors.py       saves /tmp/neighbors.npz
For every deciding day and each of the 1,000 biggest companies: the 8 others whose moves over 10 days, during the last 252 days, went most alike (10 days because the free long prices are not fresh every day), after taking out the average move of all 1,000. (Taking out the average of its big area as well was planned; by a mistake, cut SIC codes, it never happened. Tried right on Dec 29, 5:30pm, before any new test: worse by eye, Exxon lost Chevron. So it stays out.) Only days before the deciding day."""
import sys
sys.argv = [sys.argv[0], "none"]; SRC8 = open("repair.py").read(); exec(SRC8[:SRC8.index('tt = lambda size=ONE')])
o9 = open("own_etf.py").read(); exec(o9[o9.index("def sector(s):"):o9.index("def finer(")]); SECJ = np.array([sector(int(s)) for s in np.array(meta['SIC'])]); K8 = 8; NB = np.full((len(D), W, K8), -1, np.int32); CR = np.zeros((len(D), W, K8), np.float32)
for i, q in enumerate(D):
    m = np.flatnonzero(ON[i]); js = COL[i, m]; L_ = np.cumsum(np.log1p(np.nan_to_num(R[q - 251:q + 1][:, js])), 0); x = (L_[10:] - L_[:-10]).astype(np.float32); x = x - x.mean(1, keepdims=True);
    x = np.clip(x, -.3, .3); x -= x.mean(0); x /= np.maximum(np.sqrt((x ** 2).sum(0)), 1e-6); C_ = x.T @ x; np.fill_diagonal(C_, -9)
    ck_ = np.array(CIK_)[js]; C_[ck_[:, None] == ck_[None, :]] = -9; top_ = np.argpartition(-C_, K8, axis=1)[:, :K8]; v = np.take_along_axis(C_, top_, 1); o = np.argsort(-v, 1); NB[i, m] = m[np.take_along_axis(top_, o, 1)]; CR[i, m] = np.take_along_axis(v, o, 1)
np.savez_compressed("/tmp/neighbors.npz", NB=NB, CR=CR); SY = np.array([str(q) for q in meta["SYM"]])
for d in ("2013-06-03", "2016-06-01", "2020-06-01", "2023-05-01", "2025-06-02", "2025-10-01"):
    i = int(np.searchsorted(DATES[D], d)); print(d)
    for w in ("MU", "WDC", "NVDA", "LITE", "VRT", "FSLR", "MRNA", "DAL", "JPM", "XOM", "LLY", "CCJ", "GEV"):
        k = [a for a in np.flatnonzero(ON[i]) if SY[COL[i, a]] == w]
        if k: print(f"   {w:5}", ", ".join(f"{SY[COL[i, b]]} {c_:.2f}" for b, c_ in zip(NB[i, k[0]], CR[i, k[0]])))
