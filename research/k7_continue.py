"""What the tested K7 owned after its checks up to Nov 11, 2026, the last day the test's data is complete: the start of K7 Continuation, which the live code then carries on with live prices (collector/k7.py; Kaleb, Dec 30, 2026).      python k7_continue.py      after k7_today.py
Saves data/labels/k7_continue.csv: part, account (0 to 6, the seven start days), check (the day of its last check), stock, share of that account at the end of `asof`."""
SRCN_ = open("k7_today.py").read(); exec(SRCN_[:SRCN_.index("K6_, K7_ = k6h(False)[0]")])
END = int([x for i, x in enumerate(D) if ON[i].sum() >= 985][-1]); LATER_ = pd.read_csv("../data/long/companies.csv", dtype=str).dropna(subset=["later"]).drop_duplicates("k").set_index("k").later.to_dict(); CK = [str(LATER_.get(k, c)).split(".")[0].zfill(10) for k, c in zip(list(meta["KS"]), np.array(meta["CIK"]))]; lab_ = "../data/labels/"
name = {**dict(zip(*[pd.read_csv(lab_ + "k7_more.csv", dtype=str)[c] for c in ("cik", "ticker")])), **{c.zfill(10): t for t, c in zip(*[pd.read_csv(lab_ + "company_size.csv", dtype=str)[c] for c in ("ticker", "cik")])}}; rows, lost = [], []
for part, score, n, keep, ban, run, cap in (("climb", C1[0], 30, 90, FAR, 0, 1.), ("research", C2[0], 30, 90, NO, 0, 1.), ("recipe", s, 10, 25, FAR, 1, .25), ("votes", sv, 10, 25, FAR, 1, .25)):
    p = order(score)
    for a, f in enumerate(OFF):
        w, last = {}, None
        for t in range(A0, END + 1):
            if t > A0:
                for j in w: w[j] *= 1 + float(R[t, j])
                for j in [j for j in w if GONE[t, j]]: w.pop(j)
            d = ROW[f][t]
            if d < 0: continue
            last = t; x = [j for j in p[d] if j >= 0]; st = [j for j in x[:keep] if j in w][:n]; nw = [j for j in x if j not in w and not ban[d, j]][:n - len(st)]; T = sum(w.values()) or 1.
            if not run: w = {j: T / n for j in st + nw}
            else:
                z = {j: min(w[j], cap * T) for j in st}; c_ = T - sum(z.values()); low = [j for j in st if z[j] < cap * T * .999]
                for j in (nw or low): z[j] = z.get(j, 0) + c_ / len(nw or low)
                w = z
        T = sum(w.values()); lost += [str(SY[j]) for j in w if CK[j] not in name]
        rows += [(part, a, DATES[last], name[CK[j]], round(v / T, 5), DATES[END]) for j, v in sorted(w.items(), key=lambda q: -q[1]) if CK[j] in name]
o = pd.DataFrame(rows, columns=["part", "account", "check", "stock", "share", "asof"]); o.to_csv(lab_ + "k7_continue.csv", index=False)
i = at_day[END]; print(DATES[END], len(o), "rows | no live ticker:", lost, "| heat", round(float(h_[i]), 1), round(float(hv_[i]), 1)); print(o.groupby(["part", "account"]).agg(check=("check", "first"), n=("stock", "size"), top=("share", "max"), sum=("share", "sum")).round(3).to_string()); print((o.groupby(["part", "stock"]).share.sum() / 7).sort_values(ascending=False).head(24).round(3).to_dict())
