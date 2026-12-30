S1 = open("k8/e.py").read(); exec(S1[:S1.index("LAST = {}; tell_ =")])
k0 = tell("K7", K7P); LAST = {}; tell_ = {"DD+Climb": tell("DD+Climb", pay(plan(lambda d, t, f, b: {j: .05 for j in A["DD+Climb"](d)[:8]})))}; g_ = A["DD+Climb"]
NUM_["both"] = np.nanmean(np.stack([NUM_["sales growth, quarter"], NUM_["last 6 months"]]), 0); half = lambda k, d, js: [j for j in js if val(k, d, j) >= np.median([val(k, d, q) for q in js])] if js else []
def ver(k, z, grow, pick=None, late=0, checks=None, ban=()):
    last_ = {}
    def r(d, t, f, b):
        js = [j for j in (pick or (lambda d: half(k, d, g_(d))))(d) if j not in ban][:int(.4 / z + 1e-9)]
        if not grow: return {j: z for j in js}
        t0 = last_.get(f, t); last_[f] = t; m = np.expm1(LS[t] - LS[t0]); return {j: min(b[j] * np.exp(CL[t, j] - CL[t0, j]) / (1 + m), 3 * z) if j in b else z for j in js}
    return plan(r, checks, late)
if __name__ == "__main__":
    for k in ("sales growth, quarter", "last 6 months", "both"):
        for z in (.05, .075, .10):
            for gr in (False, True):
                v = T(f"F | {k}, {z:.1%}{', winners grow' if gr else ''}", pay(ver(k, z, gr)), "DD+Climb"); v.update(k=k, z=z, gr=gr, k8=v["g1"] > 0 and v["g2"] > 0 and v["s1"] >= k0["s1"] and v["s2"] >= k0["s2"] and v["w12"] >= k0["w12"] - 2)
    o = pd.DataFrame(out); print("\npass the K8 rule against K7:"); print(o[o.k8][["what", "a_year", "g1", "g2", "g", "s1", "s2", "s", "w12", "fall"]].to_string()); o.to_csv("k8/f.csv", index=False)
    al = pd.concat([pd.read_csv("k8/e.csv"), o], ignore_index=True)
    for a, b, n in (("s1", "s2", "chosen on 2012-18, judged on 2019-26"), ("s2", "s1", "chosen on 2019-26, judged on 2012-18")):
        x = al.sort_values(a, ascending=False).head(5); print(n); print("   ", [(r_.what[:52], r_._asdict()[a], "->", r_._asdict()[b], "ahead of K7 there", r_._asdict()["g2" if b == "s2" else "g1"]) for r_ in x.itertuples()], "| K7's score there", k0[b], "| rank of the first", int((al[b] > x.iloc[0][b]).sum() + 1), "of", len(al)); print("    how alike are the two halves' orders:", round(al[a].corr(al[b], method="spearman"), 2))
    ok = o[o.k8]; fin = ok.loc[(ok[["s1", "s2"]].min(axis=1)).idxmax()] if len(ok) else None; print("FINALIST", None if fin is None else fin.what); pickle.dump(None if fin is None else (fin.k, fin.z, fin.gr), open("/tmp/k8_fin.pkl", "wb"))
