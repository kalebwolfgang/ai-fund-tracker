"""STEP 3, the older years: the smaller K7 (old_years.py) on 2001 to 2012 and the same machine on 2012 to 2026, with parts left out and the changes that can be tested there.      python k9/old_test.py old | new"""
import sys
S_ = open("old_years.py").read().replace('HERE = os.path.dirname(os.path.abspath(__file__))', 'HERE = os.getcwd()'); exec(S_[:S_.index('if __name__ == "__main__":')])
sd_ = np.stack([np.clip(R[max(q - 251, 0):q + 1].std(0), .004, 1) for q in D]); AHD = np.mean([np.stack([(CL[max(q - 21 * k, 0)] - CL[max(q - 21 * k - 21, 0)] - LS[max(q - 21 * k, 0)] + LS[max(q - 21 * k - 21, 0)]) > 0 for q in D]) for k in range(12)], 0)
def small(parts=("climb", "research", "recipe", "votes"), jumps=True, brake=True, far=True, run=True, climb="now", kinds=False):
    P3 = lambda ok, a, b, t: np.nanmean(np.stack([pct(x, ok) for x in (a, b, t)]), 0)
    c0 = P3(ON, L12, L6, TR)
    if climb == "swings": c0 = P3(ON, L12 / sd_, L6 / sd_, TR)
    if climb == "months": c0 = (pct(c0, ON) + pct(AHD + 1e-6 * L6, ON)) / 2
    t0 = np.where(TT, np.nan_to_num(pct(TR, TT), nan=.5), np.nan); s = places(t0, (t0 + MIX) / 2); clt = np.where(TT, P3(TT, L12, L6, TR), np.nan); LS_ = dict(c=top(c0, 30), t=top(t0, 10), cl=top(clt, 10), s=top(s, 10), sp=top(np.where(TT, RB_[1], np.nan), 10), m=top(np.where(READ, MIX, np.nan), 10))
    v = LS_["c"].astype(float) + LS_["s"] + LS_["t"] + LS_["cl"] + LS_["sp"]
    if kinds: v = (LS_["c"] | LS_["t"] | LS_["cl"]).astype(float) + (LS_["sp"] | LS_["m"])
    sv = np.where(TT & (v > 0), v + .5 * np.nan_to_num(pct(s, TT)), np.nan); k = (1, .25) if run else (0, 1.); h = heat(s); w = (lambda p, z: wait(p, heat(z))) if brake else (lambda p, z: p); X = {}
    if "climb" in parts: X["climb"] = acc(c0, 30, 90, far=far)
    if "research" in parts: X["research"] = RESEARCH
    if "recipe" in parts: X["recipe"] = w(acc(s, 10, 25, *k, far=far), s)
    if "votes" in parts: X["votes"] = w(acc(sv, 10, 25, *k, far=far), sv)
    a, b = [X[q] for q in ("climb", "research") if q in X], [X[q] for q in ("recipe", "votes") if q in X]; base = together([together(a), together(b)]) if len(a) == len(b) == 2 else together(list(X.values()))
    if not jumps: return base
    J = []
    for q, js in EV:
        i = min(int(np.searchsorted(D, q)), nD - 1); ok = [j for j in js if TT[i, j]]
        if q >= A0 and h[i] <= 25 and ok and q + 7 < N: J.append((q + 5, min(q + 131, N - 1), ok[0]))
    return plate(J, base)
A_ = ("climb", "research", "recipe", "votes"); no = lambda *x: tuple(p for p in A_ if p not in x)
V = {"K7 small": {}, "without climb": dict(parts=no("climb")), "without research": dict(parts=no("research")), "without recipe": dict(parts=no("recipe")), "without votes": dict(parts=no("votes")), "recipe + votes": dict(parts=("recipe", "votes")), "climb + research": dict(parts=("climb", "research")), "votes only": dict(parts=("votes",)), "without jumps": dict(jumps=False), "without brakes": dict(brake=False), "without too far": dict(far=False), "set back every month": dict(run=False), "climb for its swings": dict(climb="swings"), "climb and months ahead": dict(climb="months"), "votes by kind": dict(kinds=True)}
b = None; print("\npoints a year ahead of SPY / score / worst 12 months\n" + f"{'':26}" + "".join(f"{k:>22}" for k in SP_))
for n, k in V.items(): p = small(**k); b = p if b is None else b; print(f"{n:26}" + "".join("{:+8.1f} {:5.1f} {:6.0f} ".format(*res(p, *v)[:3]) for v in SP_.values()) + f"  money lost at worst {res(p, *SP_['ALL'])[4]:.0f}%")
assert np.abs(np.log(b) - np.log(machine())).max() < 1e-9
