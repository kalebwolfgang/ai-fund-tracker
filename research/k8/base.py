"""What all parts of the K8 test share (PLAN.md).   exec'd from research/ """
import sys; sys.path.insert(0, ".")
S0 = open("double_down.py").read(); exec(S0[:S0.index("if __name__")])
import pickle
B1 = int(np.searchsorted(DATES[A0:N], "2019-01-01")); K7P = k6h(True, **K_)[0]; TC_ = {f: CHECK[f] for f in OFF}
CRV = COUNT["C+R+V"]; SM = np.array([str(x) for x in SY]); o9_ = open("own_etf.py").read(); exec(o9_[o9_.index("def sector(s):"):o9_.index("def finer(")]); IND = np.array([sector(int(q)) for q in np.array(meta["SIC"])])
def ok_list(d, k=2, cnt=None): c = (cnt or CRV)[d]; return sorted((j for j, v in c.items() if v >= k and not FAR[d, j]), key=lambda j: (-c[j], RV[d].get(j, 999)))
def plan(rule, checks=None, late=0):
    """rule(d, t, f, before) -> {stock: weight}. before = what it had."""
    out = {}
    for f in OFF:
        ck, p, b = (checks or CHECK)[f], [], {}
        for i, t in enumerate(ck):
            b = rule(ROWD[t], t, f, b); a, e = min(t + late, N - 1), min((ck[i + 1] if i + 1 < len(ck) else N - 1) + late, N - 1); p.append((a, e, b))
        out[f] = p
    return out
ROWD = np.clip(np.searchsorted(D, np.arange(N), side="right") - 1, 0, None)          # the newest looked-at day
def pay(pl, cost=.0015, base=None, parts=False):
    w, x, c = np.zeros(N), np.zeros(N), np.zeros(N)
    for p in pl.values():
        was = {}
        for t, e, b in p:
            if b: js = list(b); ws = np.array([b[j] for j in js]); w[t + 1:e + 1] += ws.sum(); x[t + 1:e + 1] += R[t + 1:e + 1][:, js] @ ws
            if t + 1 < N: c[t + 1] += 2 * cost * sum(abs(b.get(j, 0) - was.get(j, 0)) for j in set(b) | set(was))
            was = b
    k = len(pl); w, x, c = w[A0:] / k, x[A0:] / k, c[A0:] / k; r = (1 - w) * (K7R if base is None else base) + x - c; p = np.cumprod(1 + r); return (p, w, x, c) if parts else p
def dd(d, t, f, b, k=2, z=.05): return {j: z for j in ok_list(d, k)[:int(.4 / z + 1e-9)]}
DDP = pay(plan(dd)); ddown = lambda p: (p / np.maximum.accumulate(p) - 1).min() * 100; yr_ = lambda p: (p[-1] ** (252 / (len(p) - 1)) - 1) * 100
def gap(p, q=None): """Points a year ahead of q (K7), 2012-18, 2019-26, all"""; q = K7P if q is None else q; a = lambda x, i, j: (x[j] / x[i]) ** (252 / (j - i)) - 1; n = len(p) - 1; return [100 * (a(p, i, j) - a(q, i, j)) for i, j in ((0, B1 - 1), (B1 - 1, n), (0, n))]
def tell(n, p, extra=""): r = row(p); g = gap(p); print(f"{n[:58]:58} {yr_(p):5.1f}% | ahead of K7 {g[0]:+5.1f} {g[1]:+5.1f} {g[2]:+5.1f} | score {r[1]:4.2f} {r[5]:4.2f} {r[9]:4.2f} | worst 12m vs SPY {r[10]:5.1f} | money {ddown(p):5.1f} {extra}", flush=True); return dict(what=n, a_year=round(yr_(p), 2), g1=round(g[0], 2), g2=round(g[1], 2), g=round(g[2], 2), s1=round(float(r[1]), 2), s2=round(float(r[5]), 2), s=round(float(r[9]), 2), w12=round(float(r[10]), 1), fall=round(ddown(p), 1))
