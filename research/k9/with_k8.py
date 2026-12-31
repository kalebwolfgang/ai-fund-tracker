"""STEP 3 of k9/PLAN.md: K8 with the right news, how strong its extra is, and the calmest mixes next to its doubling down.      cd research; python k9/with_k8.py"""
S9 = open("k8/f.py").read(); exec(S9[:S9.index('if __name__ == "__main__":')])
EXTRA = lambda d: half("last 6 months", d, g_(d))[:8]; rule8 = lambda d, t, f, b: {j: .05 for j in EXTRA(d)}
tell("K7, right news", K7P); P8 = pay(plan(rule8)); tell("K8, right news", P8)
pd.DataFrame({"day": DATES[A0:N], "K7": K7P.round(5), "K8": P8.round(5)}).to_csv("k9/curves.csv.xz", index=False)
own = {}
for f in OFF:
    for t in CHECK[f]:
        for j in EXTRA(ROWD[t]): own[j] = own.get(j, 0) + 1
print("extras: stocks", len(own), "most often", [(SM[j], n) for j, n in sorted(own.items(), key=lambda q: -q[1])[:12]])
base_gap = gap(P8)[2]; won = sorted(own, key=lambda j: gap(pay(plan(lambda d, t, f, b: {q: .05 for q in EXTRA(d) if q != j})))[2] if own[j] >= 14 else 99)
for n in (1, 3, 5, 10): o = set(won[:n]); tell(f"K8, no extra on its {n} best: {', '.join(SM[j] for j in won[:n])}"[:58], pay(plan(lambda d, t, f, b: {q: .05 for q in EXTRA(d) if q not in o})))
rg_ = np.random.default_rng(5); P_ = []
for z in range(100):
    def r(d, t, f, b): c = g_(d); return {int(j): .05 for j in (rg_.choice(c, min(len(c), len(EXTRA(d))), replace=False) if len(c) else [])}
    P_.append(gap(pay(plan(r))))
print("extra on any of the same agreed stocks, 100 times: middle", np.median(P_, 0).round(1), "| K8", np.round(gap(P8), 1), "beats", (np.array(P_)[:, 2] < base_gap).mean())
