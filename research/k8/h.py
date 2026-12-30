"""One more, seen only after the old years: full extras while climbing stocks led SPY over the last 6 months, half or none when they didn't."""
S2 = open("k8/f.py").read(); exec(S2[:S2.index('if __name__ == "__main__":')]); CLP = acc(C1[0], 30, 90, FAR); m = np.r_[np.zeros(A0), np.log(CLP) - np.log(SP)]; led = (m - np.r_[np.zeros(126), m[:-126]]) > 0; print("climbing stocks led", f"{led[A0:].mean():.0%}")
for k, z in (("last 6 months", .05), ("last 6 months", .075), ("both", .05), ("both", .075)):
    b = tell(f"{k} {z:.1%}, always", pay(ver(k, z, False)))
    for off in (.5, 0):
        def r(d, t, f, b): c = 1 if led[t] else off; return {j: z * c for j in half(k, d, g_(d))[:int(.4 / z + 1e-9)]} if c else {}
        p = pay(plan(r)); v = tell(f"   {off:.0%} of it when they lag", p); print("      money", yr_(p).round(1))
    l = np.diff(np.log(pay(ver(k, z, False)))) - np.diff(np.log(K7P)); on = led[A0:N - 1]; h = np.arange(len(l)) < B1; print("   worth a year: led / lagged, 2012-18:", [round(l[q & h].mean() * 25200, 1) for q in (on, ~on)], "2019-26:", [round(l[q & ~h].mean() * 25200, 1) for q in (on, ~on)])
