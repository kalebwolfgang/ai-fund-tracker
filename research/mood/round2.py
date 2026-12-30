"""Round 2 of PLAN.md: how each stock moves with the VIX and with fear/greed, as a rule for what can be bought."""
SR1 = open("mood/round1.py").read(); exec(SR1[:SR1.index('if __name__ == "__main__":')])
def link(x, w=126):
    """How each stock moves against 3-day changes of x, over w days: stock move for a usual move of x, on every deciding day (deciding days x stocks)."""
    dx = x - np.r_[np.full(3, np.nan), x[:-3]]; dx = np.nan_to_num(dx).astype(np.float32); out = np.full((len(D), M), np.nan, np.float32); c3 = (CL - np.r_[np.zeros((3, M)), CL[:-3]]).astype(np.float32)
    for i, q in enumerate(D): z = dx[q - w + 1:q + 1]; z = (z - z.mean()) / z.std(); y = c3[q - w + 1:q + 1]; out[i] = (y - y.mean(0)).T @ z / w
    return out
LV, LF = link(np.log(VIX)), -link(FG)          # both: low = falls most when fear rises
at = lambda L: np.where(ON, np.take_along_axis(L, cj, 1), np.nan)
def make(L, who, what):
    r = pct(at(L)); worst = np.zeros((len(D), M), bool); i_, k_ = np.nonzero(np.nan_to_num(r, nan=.5) < .2); worst[i_, cj[i_, k_]] = True; worst[~ON.any(1)] = False
    if what == "j": worst &= (VP[D] > .8)[:, None]
    rt = np.where(TT, pd.DataFrame(np.where(TT, at(L), np.nan)).rank(axis=1, pct=True).values, np.nan); wt = np.zeros((len(D), M), bool); i_, k_ = np.nonzero(TT & (np.nan_to_num(rt, nan=.5) < .2)); wt[i_, cj[i_, k_]] = True
    if what == "j": wt &= (VP[D] > .8)[:, None]
    e = {"h": .25, "i": -.25}.get(what, 0); a, b, u, v = C1[0], C2[0], s, sv; f1, f2, f3 = FAR, NO, FAR; third, tech = who in ("climb + research", "both"), who in ("tech", "both")
    if third: a, b = (a + e * np.nan_to_num(r, nan=.5), b + e * np.nan_to_num(r, nan=.5)) if e else (a, b); f1, f2 = (FAR | worst, worst) if what in "gj" else (f1, f2)
    if tech: u, v = (pct(u) + e * np.nan_to_num(rt, nan=.5), pct(v) + e * np.nan_to_num(rt, nan=.5)) if e else (u, v); f3 = FAR | wt if what in "gj" else f3
    t3 = together([acc(a, 30, 90, f1), acc(b, 30, 90, f2)]) if third else TCK; tc = together([wait(acch(u, f3, **K_), BI, heat(u), .5), wait(acch(v, f3, **K_), BI, heat(v), .5)]) if tech else TECHB
    return curve(t3, tc)
WHAT = {"g": "most fearful fifth not bought", "h": "calm ones preferred", "i": "fearful ones preferred", "j": "most fearful fifth not bought while VIX is high"}; G2 = [(n, w, k) for n in ("VIX", "fear/greed") for w in ("climb + research", "tech", "both") for k in WHAT]
if __name__ == "__main__":
    import time; t0 = time.time(); out = []
    for n, w, k in G2: p = make(LV if n == "VIX" else LF, w, k); q = quick(p); r = row(p); out.append((n, w, WHAT[k], *[round(z, 2) for z in q], round(r[8], 1), round(r[9], 2), round(r[10], 1), round(low_(p), 1), ok(q), round(gain(q), 2)))
    o = pd.DataFrame(out, columns=["number", "where", "rule", "old points", "old score", "old worst", "new points", "new score", "new worst", "points", "score", "worst", "money lost at worst", "passes 1", "gain"]); o.to_csv("mood/round2.csv", index=False); print("seconds", round(time.time() - t0)); print("K7", np.round(B0, 2), "money lost", round(low_(K7C), 1), "| pass", int(o["passes 1"].sum())); print(o.sort_values("gain", ascending=False).to_string())
    b = [np.corrcoef(np.nan_to_num(pct(at(LV))[i][ON[i]], nan=.5), np.nan_to_num(pct(at(LF))[i][ON[i]], nan=.5))[0, 1] for i in range(0, len(D), 50)]; print("the two numbers alike:", round(float(np.mean(b)), 2))
