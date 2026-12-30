"""What the live K8 accounts need from the test (Kaleb, Dec 30, 2026, 12:11pm: K7 and K8 side by side for three months, fresh and continued).      python k8_live.py      after k7_today.py
Saves data/labels/k8_continue.csv: what the tested K8's seven small extra accounts owned after their last check up to Nov 11, 2026 (the start of K8 Continuation), k8_fresh.csv: what the past says about K8 started from zero and K8 kept running, on the same 52 days as k7_fresh.csv, and k8_curve.csv.xz: the test day by day.
K8 = K7 + 5% extra on every stock among Climb's best 30 AND among Research's best 30 or Votes' best 10, only the half of them that beat SPY most over the last 6 months, eight at most, not if it ran too far. Rules and limits: k8/PLAN.md."""
S2 = open("k8/f.py").read(); exec(S2[:S2.index('if __name__ == "__main__":')])
EXTRA = lambda d: half("last 6 months", d, g_(d))[:8]; rule8 = lambda d, t, f, b: {j: .05 for j in EXTRA(d)}; P8 = pay(plan(rule8)); tell("K8", P8)
pd.DataFrame({"day": DATES[A0:N], "K8": P8.round(5)}).to_csv("k8_curve.csv.xz", index=False)
END = int([x for i, x in enumerate(D) if ON[i].sum() >= 985][-1]); LATER_ = pd.read_csv("../data/long/companies.csv", dtype=str).dropna(subset=["later"]).drop_duplicates("k").set_index("k").later.to_dict(); CK = [str(LATER_.get(k, c)).split(".")[0].zfill(10) for k, c in zip(list(meta["KS"]), np.array(meta["CIK"]))]; lab_ = "../data/labels/"
name = {**dict(zip(*[pd.read_csv(lab_ + "k7_more.csv", dtype=str)[c] for c in ("cik", "ticker")])), **{c.zfill(10): t for t, c in zip(*[pd.read_csv(lab_ + "company_size.csv", dtype=str)[c] for c in ("ticker", "cik")])}}
rows = []; [rows.append((a, DATES[t], name.get(CK[j], "?" + SM[j]), DATES[END])) for a, f in enumerate(OFF) for t in [[t for t in CHECK[f] if t <= END][-1]] for j in EXTRA(ROW[f][t])]
o = pd.DataFrame(rows, columns=["account", "check", "stock", "asof"]); o.to_csv(lab_ + "k8_continue.csv", index=False); print(o.groupby(["account", "check"]).stock.apply(list).to_string())
z = pd.read_csv("k7_fresh.csv"); out = []
for r in z.itertuples(index=False):
    r = dict(zip(z.columns, r)); q = int(np.searchsorted(DATES, r["day"])); new = pay(plan(rule8, checks={f: [q] + [t for t in CHECK[f] if t > q] for f in OFF})); e = {"day": r["day"]}
    for w, n in (("3 months", 63), ("6 months", 126), ("12 months", 252)):
        a = q - A0; up = lambda p: (p[a + n] / p[a]) / (K7P[a + n] / K7P[a]); e.update({f"kept {w}": round(((1 + r[f"kept {w}"] / 100) * up(P8) - 1) * 100, 2), f"fresh {w}": round(((1 + r[f"fresh {w}"] / 100) * up(new) - 1) * 100, 2), f"SPY {w}": r[f"SPY {w}"]})
    out.append(e)
x = pd.DataFrame(out); x.to_csv("k8_fresh.csv", index=False); print(len(x), {f"{k} {w}": round((x[f"{k} {w}"] - x[f"SPY {w}"]).mean(), 1) for w in ("3 months", "6 months", "12 months") for k in ("fresh", "kept")}); print({w: round(((x[f"kept {w}"] > z[f"kept {w}"]).mean()), 2) for w in ("3 months", "6 months", "12 months")}, "of the starts K8 ahead of K7"); print("spread of K8 less K7 after 3 months", (x["fresh 3 months"] - z["fresh 3 months"]).describe().round(2).to_dict())
