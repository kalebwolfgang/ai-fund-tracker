"""WHEN and WHY does our tech mix fall behind SPY? (Dec 29, 2026, before any new combo.) Also saves the money curves of all building blocks (/tmp/sleeves.npz).      python when_behind.py"""
import sys
sys.argv = [sys.argv[0], "none"]; K9 = open("kitchen.py").read(); exec(K9[:K9.index('if STEP_ == "valves":')])
T_, K_ = go2()["T"], ten(rec()); RD = {k: ready(k) for k in KIT}; LIB_ = {"third account": T_, "recipe": K_, "climb 30": team(S), "research 30": team(RS)}
for i in ("trend", "climb", "speeding", "profit", "research", "news", "talk", "funds", "shares", "insiders", "calm", "reaction"):
    for k in KIT: LIB_[f"{k}: {i}"] = cook(k, dish(k, (i,), RD[k]))
import importlib.util, swarm_bench as sb
for a in sb.AREAS:
    sp = importlib.util.spec_from_file_location(a, "swarm/" + a + ".py"); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r); P = sb.Pack(a, full=True); LIB_["area " + a] = P.team(r.score(P)); LIB_["ETFs " + a] = P.curve(P.bench)
    if a == "finance": ER = {k: P.curve(v) for k, v in P.etf_r.items()}
LIB_["XLK"] = ER["XLK"]; LIB_["SPY"] = SP; np.savez_compressed("/tmp/sleeves.npz", **{k: np.asarray(v, np.float64) for k, v in LIB_.items()}); np.savez_compressed("/tmp/etf_curves.npz", **ER)
mix = together([T_, K_]); l = np.log(mix) - np.log(SP); d12 = np.r_[np.full(252, np.nan), l[252:] - l[:-252]]; dd = l - np.maximum.accumulate(l); DT = DATES[A0:]
print("days with the last 12 months more than 5 behind:", f"{np.mean(d12 < -.05):.0%}", "| more than 0 behind:", f"{np.mean(d12 < 0):.0%}")
bad = d12 < -.05; e = np.flatnonzero(np.diff(np.r_[0, bad.astype(int), 0])); print("stretches:", [(DT[a], DT[b - 1], round(np.nanmin(d12[a:b]) * 100)) for a, b in zip(e[::2], e[1::2]) if b - a > 5])
# the falls themselves: from a high against SPY to the low
f, i = [], 0
while i < len(l):
    if dd[i] < 0:
        a = i - 1; b = i
        while b < len(l) and dd[b] < 0: b += 1
        lo = a + int(np.argmin(l[a:b])); f.append((l[lo] - l[a], a, lo, b)); i = b
    else: i += 1
f = sorted(f)[:7]; go_ = lambda p, a, b: (np.log(p[b] / p[a]) - np.log(SP[b] / SP[a])) * 100
for v, a, lo, b in sorted(f, key=lambda q: q[1]):
    print(f"\nFALL {DT[a]} to {DT[lo]} ({lo - a} days), back at the high {DT[b] if b < len(l) else 'not yet'}: {v * 100:+.0f} against SPY | SPY itself {(SP[lo] / SP[a] - 1) * 100:+.0f}%, tech ETF against SPY {go_(ER['XLK'], a, lo):+.0f} | third {go_(T_, a, lo):+.0f}, recipe {go_(K_, a, lo):+.0f} | before: 6 months up to the high {go_(mix, max(a - 126, 0), a):+.0f}")
    q = sorted(((go_(p, a, lo), k) for k, p in LIB_.items() if k != "SPY"), reverse=True); print("   best then:", ", ".join(f"{k} {x:+.0f}" for x, k in q[:9])); q = sorted(((go_(p, a, lo), k) for k, p in ER.items()), reverse=True); print("   ETFs best then:", ", ".join(f"{k} {x:+.0f}" for x, k in q[:7]))
