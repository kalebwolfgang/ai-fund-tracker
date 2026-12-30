exec(open("k8/base.py").read()); climb = [set(x) for x in BEST["Climb"]]; rg = np.random.default_rng(6); out = []
fe = lambda b, n: feature(np.load(F_[(b, n)], mmap_mode="r")); key = {f"{b}: {n}": (b, n) for b, n in F_}
SLOT = [{int(j): i for i, j in enumerate(COL[d]) if j >= 0} for d in range(nD_)]
NUM_ = {"sales growth, quarter": fe("results", "sales growth, quarter"), "sales growth, year": fe("results", "sales growth, year"), "above its 200 days": fe("prices", "above its 200 days"), "last 6 months": fe("prices", "last 6 months"), "insiders sell, year": fe("insiders", "people selling, year"), "wild": 1 - pd.DataFrame(np.where(ON, np.stack([CALM[d][np.maximum(COL[d], 0)] for d in range(nD_)]), np.nan)).rank(axis=1, pct=True).values, "not cheap": 1 - fe("results", "cash against price")}
NUM_["growing + running"] = np.nanmean(np.stack([NUM_["sales growth, quarter"], NUM_["sales growth, year"], NUM_["above its 200 days"]]), 0); NUM_["all five of them"] = np.nanmean(np.stack([NUM_[k] for k in ("sales growth, quarter", "sales growth, year", "above its 200 days", "last 6 months", "insiders sell, year")]), 0)
def val(k, d, j): i = SLOT[d].get(j); v = NUM_[k][d, i] if i is not None else np.nan; return v if v == v else .5
A = {"DD": lambda d: ok_list(d), "DD+Climb": lambda d: [j for j in ok_list(d) if j in climb[d]]}
def T(n, p, base, get=None):
    v = tell(n, p); b = tell_[base]; v["ok"] = v["g1"] > b["g1"] and v["g2"] > b["g2"] and v["s1"] >= b["s1"] and v["s2"] >= b["s2"]; v["base"] = base; out.append(v); LAST[n] = (p, get); return v
LAST = {}; tell_ = {n: tell(n, pay(plan(lambda d, t, f, b: {j: .05 for j in g(d)[:8]}))) for n, g in A.items()}
half = lambda k, d, js: [j for j in js if val(k, d, j) >= np.median([val(k, d, q) for q in js])]
for bn, g in A.items():
    print("\n== D: extra by another number,", bn)
    for k in NUM_:
        T(f"{bn} | better half: {k}", pay(plan(lambda d, t, f, b: {j: .05 for j in half(k, d, g(d))[:8]})), bn, lambda d, k=k, g=g: half(k, d, g(d))[:8])
        T(f"{bn} | 7.5% better, 2.5% worse half: {k}", pay(plan(lambda d, t, f, b: (lambda js: {j: .075 if j in set(half(k, d, js)) else .025 for j in js})(g(d)[:8]))), bn)
        T(f"{bn} | must be in the best 60% of the 1,000: {k}", pay(plan(lambda d, t, f, b: {j: .05 for j in [j for j in g(d) if val(k, d, j) > .4][:8]})), bn, lambda d, k=k, g=g: [j for j in g(d) if val(k, d, j) > .4][:8])
    print("\n== E: how it is played,", bn)
    def grow(cap):
        def r(d, t, f, b):
            js = g(d)[:8]; t0 = last_.get(f, t); last_[f] = t; m = np.expm1(LS[t] - LS[t0]); return {j: min(b[j] * np.exp(CL[t, j] - CL[t0, j]) / (1 + m), cap) if j in b else .05 for j in js}
        return r
    for cap in (.10, .15): last_ = {}; T(f"{bn} | winners grow, {cap:.0%} at most", pay(plan(grow(cap))), bn)
    for w, L_ in (("200-day", ab[D]), ("50-day", (np.exp(CL[D]) > np.stack([np.exp(CL[q - 49:q + 1]).mean(0) for q in D])))): T(f"{bn} | only while above its {w} line", pay(plan(lambda d, t, f, b: {j: .05 for j in [j for j in g(d) if L_[d, j]][:8]})), bn)
    T(f"{bn} | 2 lists 3%, 3 lists 8%", pay(plan(lambda d, t, f, b: {j: .08 if CRV[d][j] > 2 else .03 for j in g(d)[:8]})), bn)
    def aged(lo, hi):
        def r(d, t, f, b): a = ages.setdefault(f, {}); js = g(d); new = {j: a.get(j, 0) + 1 for j in js}; ages[f] = new; return {j: .05 for j in [j for j in js if lo <= new[j] <= hi][:8]}
        return r
    for lo, hi, n in ((1, 6, "only the first 6 checks"), (2, 99, "only from the second check on"), (2, 12, "check 2 to 12")): ages = {}; T(f"{bn} | {n}", pay(plan(aged(lo, hi))), bn)
    stay_ = [set(int(j) for j in LISTS["Climb"][0][d][:90] if j >= 0) for d in range(nD_)], [set(int(j) for j in LISTS["Research"][0][d][:90] if j >= 0) | set(int(j) for j in LISTS["Votes"][0][d][:25] if j >= 0) for d in range(nD_)]
    def sticky(d, t, f, b): st = [j for j in b if j in stay_[0][d] and j in stay_[1][d]]; return {j: .05 for j in (st + [j for j in g(d) if j not in st])[:8]}
    T(f"{bn} | stays as K7 stays (90 / 90 / 25)", pay(plan(sticky)), bn)
    T(f"{bn} | 10%, four at most", pay(plan(lambda d, t, f, b: {j: .10 for j in g(d)[:4]})), bn)
    for sp in (.15, .25):                                     # sold at the next close after it fell that much from its buying price; back in at the next check if it still agrees
        P_ = {}
        for f in OFF:
            q, en = [], {}
            for i, t in enumerate(CHECK[f]):
                e = CHECK[f][i + 1] if i + 1 < len(CHECK[f]) else N - 1; js = g(ROWD[t])[:8]; en = {j: en.get(j, CL[t, j]) for j in js}; cut = {}
                for j in js: h = np.flatnonzero(CL[t + 1:e + 1, j] < en[j] + np.log(1 - sp)); cut[j] = min(t + 2 + h[0], e) if len(h) else e
                a = t
                for c_ in sorted(set(cut.values())): q.append((a, c_, {j: .05 for j in js if cut[j] >= c_})); a = c_
                if a < e: q.append((a, e, {}))
                en = {j: v for j, v in en.items() if cut[j] >= e}
            P_[f] = q
        T(f"{bn} | sold after falling {sp:.0%}", pay(P_), bn)
    # paid for by the stocks on one list only
    w_, x_, c_ = pay(plan(lambda d, t, f, b: {j: .05 for j in g(d)[:8]}), parts=True)[1:]; one = np.zeros(N)
    for f in OFF:
        for i, t in enumerate(CHECK[f]): e = CHECK[f][i + 1] if i + 1 < len(CHECK[f]) else N - 1; js = [j for j, v in CRV[ROWD[t]].items() if v == 1]; one[t + 1:e + 1] += R[t + 1:e + 1][:, js].mean(1) / 7
    T(f"{bn} | paid for by stocks on one list", np.cumprod(1 + K7R + x_ - w_ * one[A0:] - c_), bn)
o = pd.DataFrame(out); print("\nversions", len(o), "| better than their base in both halves, scores too:", int(o.ok.sum())); print(o[o.ok].sort_values("s", ascending=False).to_string()); o.to_csv("k8/e.csv", index=False)
for v in o[o.ok].itertuples():
    p, get = LAST[v.what]
    if get is None: continue
    L_ = []
    for _ in range(100):
        cache = {}; P_ = plan(lambda d, t, f, b: (lambda js: {js[i]: .05 for i in rg.permutation(len(js))[:len(get(d))]})(A[v.base](d))); q = pay(P_); L_.append((gap(q)[2], row(q)[9]))
    L_ = np.array(L_); print(f"luck, as many of the same agreeing stocks: {v.what}: beats {np.mean(L_[:, 0] < v.g):.0%} by points {np.mean(L_[:, 1] < v.s):.0%} by score", flush=True)
