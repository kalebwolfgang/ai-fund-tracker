"""Round 4, which half of the idea does what, and the older years."""
import pickle
SR4 = open("mood/round4.py").read(); exec(SR4[:SR4.index('\nif __name__ == "__main__":')])
def one(n, p, w=None):
    q = quick(p); r = row(p); x = ""
    if w is not None: fair = money(rK, np.full(NQ_, w.mean())); x = f"| avg in {w.mean():.2f}, against always that share: {((p[-1] / p[0]) ** (252 / NQ_) - (fair[-1] / fair[0]) ** (252 / NQ_)) * 100:+.2f} points, swing {per_swing(p, 0, X7) - per_swing(fair, 0, X7):+.2f} / {per_swing(p, X7) - per_swing(fair, X7):+.2f}"
    print(f"{n:52} points {r[8]:.1f} score {r[9]:.2f} worst {r[10]:.1f} lost {low_(p):.0f} | old {q[0]:.1f} {q[1]:.2f} new {q[3]:.1f} {q[4]:.2f} {x}")
one("K7", K7C)
for f in ("VIX", "VIX / 3-month VIX", "fear/greed turned round"):
    x = FEAR[f]
    for n, v in (("only confidence 125/100/100", (1.25, 1, 1)), ("only caution 100/100/75", (1, 1, .75))): w = share(put(*v, x), "21 days", 1.); one(f"{f}: {n}", money(rK, w), w)
    one(f"{f}: only confidence, tech 75/50/50", curve(TCK, TECHB, share(put(.75, .5, .5, x), "21 days", .5))); one(f"{f}: only caution, tech 50/50/25", curve(TCK, TECHB, share(put(.5, .5, .25, x), "21 days", .5)))
G = pickle.load(open("/tmp/boom/oldpx.pkl", "rb")); od = np.array([str(z)[:10] for z in G["DAYS"]]); print("\nolder prices", od[0], od[-1], [k for k in G if k not in ("R", "has", "DV", "S")]); sp = np.asarray(G["SPY"], float); vp = place3(None, vix_long) if False else vix_long.rolling(756, min_periods=250).rank(pct=True).reindex(od).ffill().values
c = np.cumprod(1 + np.nan_to_num(sp))
def after(a, b, w=63):
    t = np.array([i for i in range(len(od) - w - 1) if a <= od[i] < b]); f = (c[t + 1 + w] / c[t + 1] - 1) * 100; hi, lo = vp[t] > .8, vp[t] < .2; g = lambda m: f"{f[m].mean():+5.1f}% ({np.mean(f[m] < 0):.0%} lost, {m.sum()} days)" if m.sum() > 15 else "too few"; return f"high {g(hi)} | between {g(~hi & ~lo)} | low {g(lo)}"
print("SPY over the next 3 months, by the VIX")
for a, b in (("2000-06", "2003-01"), ("2003-01", "2007-10"), ("2007-10", "2009-03"), ("2009-03", "2012-01")): print(f"  {a} to {b}:", after(a, b))
cs = np.log(CASHR.mean() * 0 + 1)
def rule(a, b, v=(1.25, 1., .75)):
    k = np.array([a <= z < b for z in od]); x = np.where(vp > .8, v[0], np.where(vp < .2, v[2], v[1])); x = np.r_[1, 1, x[:-2]]; r = np.nan_to_num(sp)[k]; x = x[k]; p, f = np.cumprod(1 + x * r), np.cumprod(1 + x.mean() * r); dd = lambda z: (z / np.maximum.accumulate(z) - 1).min() * 100; y = 252 / len(r); return f"rule {(p[-1] ** y - 1) * 100:+.1f}% a year, lost at worst {dd(p):.0f}% | always {x.mean():.2f} in {(f[-1] ** y - 1) * 100:+.1f}%, {dd(f):.0f}%"
print("125/100/75 on SPY by the VIX, without cash or loan costs:"); [print(f"  {a} to {b}:", rule(a, b)) for a, b in (("2000-06", "2012-01"), ("2000-06", "2003-01"), ("2007-10", "2009-03"))]
