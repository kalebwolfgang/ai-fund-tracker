"""Does it matter if K7 starts from zero instead of being one that has run for years? (Kaleb, Dec 30, 2026, 12:05am.) Every 63 trading days from 2013 on: the four parts bought new that day against the same parts that kept running, over the next 3, 6 and 12 months.      python k7_fresh.py      after k7_today.py; results: k7_fresh.csv
The forecast jumps are left out (the live account took them over). The brake works in both. A fresh one pays 0.15% for its first buys."""
SRCF = open("k7_today.py").read(); exec(SRCF[:SRCF.index("K6_, K7_ = k6h(False)[0]")])
OLD_ = {"climb": acc(C1[0], 30, 90, FAR), "research": acc(C2[0], 30, 90, NO), "recipe": acch(s, FAR, **K_), "votes": acch(sv, FAR, **K_)}; HT = {"recipe": h_, "votes": hv_}; A00, ROW0, N0 = A0, ROW, N; rows = []
def quarter(P, q): z = [wait(p, BI, HT[k], .5) if k in HT else p for k, p in P.items()]; a = q - A00; return {k: x[a:a + 253] / x[a] for k, x in zip(P, z)}
for q in [int(x) for x in D if x >= day("2013-01-02") and x + 252 < N0]:
    if rows and q < rows[-1][0] + 63: continue
    d = at_day[q]; A0 = q; N = q + 254; ROW = {f: ROW0[f].copy() for f in ROW0}
    for f in ROW: ROW[f][q] = d
    new = {"climb": acc(C1[0], 30, 90, FAR), "research": acc(C2[0], 30, 90, NO), "recipe": acch(s, FAR, **K_), "votes": acch(sv, FAR, **K_)}; A0, ROW, N = A00, ROW0, N0
    P = {k: np.r_[OLD_[k][:q - A0], OLD_[k][q - A0] * new[k] / new[k][0]] for k in OLD_}; P = {k: np.r_[p, np.full(N - A0 - len(p), p[-1])] for k, p in P.items()}
    a, b = quarter(OLD_, q), quarter(P, q); sp = SP[q - A0:q - A0 + 253] / SP[q - A0]; m = lambda x, w: float(np.mean([v[w] for v in x.values()]) - 1) * 100
    rows.append((q, DATES[q], *[round(y, 2) for w in (63, 126, 252) for y in (m(a, w), m(b, w), (sp[w] - 1) * 100)], *[round((b[k][252] - a[k][252]) * 100, 2) for k in OLD_]))
o = pd.DataFrame(rows, columns=["row", "day"] + [f"{n} {w}" for w in ("3 months", "6 months", "12 months") for n in ("kept", "fresh", "SPY")] + [f"fresh less kept, 12 months, {k}" for k in OLD_]).drop(columns="row"); o.to_csv("k7_fresh.csv", index=False)
print(len(o), "starts")
for w in ("3 months", "6 months", "12 months"):
    g = o[f"fresh {w}"] - o[f"kept {w}"]; print(w, "| kept against SPY", round((o[f"kept {w}"] - o[f"SPY {w}"]).mean(), 2), "| fresh against SPY", round((o[f"fresh {w}"] - o[f"SPY {w}"]).mean(), 2), "| fresh less kept", round(g.mean(), 2), "middle", round(g.median(), 2), "fresh better in", int((g > 0).sum()), "| 2013-18", round(g[o.day < "2019"].mean(), 2), "2019-25", round(g[o.day >= "2019"].mean(), 2), "| from", round(g.min(), 1), "to", round(g.max(), 1), "| beat SPY kept", int((o[f"kept {w}"] > o[f"SPY {w}"]).sum()), "fresh", int((o[f"fresh {w}"] > o[f"SPY {w}"]).sum()))
print(o.iloc[:, -4:].mean().round(2).to_dict())
