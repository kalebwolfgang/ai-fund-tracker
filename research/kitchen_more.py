"""Would reading MORE companies help? (Dec 29, 2026.) Kaleb's recipe with the report numbers of only a quarter, half, three quarters and all of the read companies, 40 random draws each.      python kitchen_more.py"""
import sys
sys.argv = [sys.argv[0], "none"]; K9 = open("kitchen.py").read(); exec(K9[:K9.index('if STEP_ == "reports":')]); s = rec(rep=False); js = np.unique(cj[READ]); BASEREAD = READ.copy()
for f in (0, .25, .5, .75, 1.):
    g = []
    for i in range(1 if f in (0, 1.) else 40):
        k = np.random.default_rng(i).choice(js, int(round(f * len(js))), replace=False); READ = BASEREAD & np.isin(cj, k); g.append(g6(ten(places(s, (s * 3 + HR) / 4))) + [w12(ten(places(s, (s * 3 + HR) / 4)))])
    g = np.array(g); print(f"{f:.0%} of the read companies: middle {line(np.median(g[:, :6], 0))} | worst {np.median(g[:, 6]):+.0f} | score better than with none {np.mean(g[:, 5] > g0_) if f else 0:.0%}" if f else f"none: {line(g[0][:6])} | worst {g[0][6]:+.0f}", flush=True); g0_ = g[0][5] if f == 0 else g0_
