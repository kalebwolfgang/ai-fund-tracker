"""Round 4 of PLAN.md (Kaleb, Dec 30, 2026): a high VIX as confidence, a low one as caution."""
SR2 = open("mood/round2.py").read(); exec(SR2[:SR2.index('\nif __name__ == "__main__":')])
FP = place3(FG); BP = place3(V3M * 0 + VIX / V3M); MIX = (VP + 1 - FP) / 2; MP = place3(MIX)
FEAR = {"VIX": (VP > .8, VP < .2, VP), "VIX / 3-month VIX": (BP > .8, BP < .2, BP), "fear/greed turned round": (FG < 25, FG > 75, 1 - FP), "VIX and fear/greed": (MP > .8, MP < .2, MP)}
A15 = CASHR + np.where(CASHR >= 0, .015 / 252, 0)
def put(hi, mid, lo, x): return np.where(x[0], hi, np.where(x[1], lo, mid)).astype(float)
def share(v, speed, first, lag=1):          # like held(), but starts at the usual share
    x = np.nan_to_num(np.asarray(v, float), nan=first)[A0:]; x = np.r_[np.full(1 + lag, first), x[:-1 - lag]]
    if speed == "daily": return x
    out = 0
    for z in (0, 7, 14): t = np.arange(NQ_); l = ((t - z) // 21) * 21 + z; out = out + np.where(l >= 0, x[np.maximum(l, 0)], first)
    return out / 3
def money(r, w): return c1_(w * r + np.where(w <= 1, (1 - w) * CASHR, (1 - w) * A15) - .0015 * np.abs(np.diff(np.r_[w[0], w])))
hR0, hV0 = wait(RECN, BI, h_, .5), None
allR, allV = wait(RECN, BI, h_, 1.), wait(VOTN, BI, hv_, 1.); rAR, rAV = r_1(allR), r_1(allV)
def braked(v, speed):                        # 1 = brake off, 0 = as it is, -1 = all of it waits
    w = share(v, speed, 0); up, dn = np.clip(w, 0, 1), np.clip(-w, 0, 1); f = lambda no, half, al: c1_((1 - up - dn) * half + up * no + dn * al - .0015 * .5 * np.abs(np.diff(np.r_[w[0], w])))
    return even(f(rRN, rRB, rAR), f(rVN, rVB, rAV))
RV_ = pct(at(LV)); RTV = np.where(TT, pd.DataFrame(np.where(TT, at(LV), np.nan)).rank(axis=1, pct=True).values, np.nan)
def nervous(x):
    k = put(-.25, 0, .25, x)[D][:, None]; a, b, u, v = C1[0] + k * np.nan_to_num(RV_, nan=.5), C2[0] + k * np.nan_to_num(RV_, nan=.5), pct(s) + k * np.nan_to_num(RTV, nan=.5), pct(sv) + k * np.nan_to_num(RTV, nan=.5)
    return curve(together([acc(a, 30, 90, FAR), acc(b, 30, 90)]), together([wait(acch(u, FAR, **K_), BI, heat(u), .5), wait(acch(v, FAR, **K_), BI, heat(v), .5)]))
USUAL = {"m": 1., "n": .8, "o": 1.}; LEV = {"m": (1., 1., .5), "n": (1., .8, .6), "o": (1.25, 1., .75)}
def v4(x, a, sp_=None):
    if a == "k": return curve(TCK, TECHB, share(put(.75, .5, .25, x), sp_, .5))
    if a == "l": return curve(TCK, TECHB, share(.25 + .5 * x[2], sp_, .5))
    if a in LEV: return money(rK, share(put(*LEV[a], x), sp_, USUAL[a]))
    if a == "p": return curve(TCK, braked(put(1, 0, -1, x), sp_))
    if a == "q": z = put(.075, .05, .025, x); return plate2(J0, together([TCK, TECHB]), [z[j[0]] for j in J0], .45)
    if a == "r": return nervous(x)
NAME = {"k": "tech share 75/50/25", "l": "tech share sliding", "m": "half in cash when low", "n": "100/80/60% in", "o": "125/100/75% in", "p": "brake off / as is / all waits", "q": "jumps 7.5/5/2.5%", "r": "nervous / as is / calm stocks"}
G4 = [(f, a, z) for f in FEAR for a in "klmnop" for z in ("daily", "21 days")] + [(f, a, None) for f in FEAR for a in "qr"]
def per_swing(p, a=0, b=None): r = r_1(p)[a:b] - CASHR[a:b]; return r.mean() * 252 / (r.std() * 252 ** .5)
if __name__ == "__main__":
    out = []; pd.set_option("display.width", 260)
    for f, a, z in G4:
        p = v4(FEAR[f], a, z); q = quick(p); r = row(p); e = [np.nan] * 5
        if a in LEV: w = share(put(*LEV[a], FEAR[f]), z, USUAL[a]); fair = money(rK, np.full(NQ_, w.mean())); e = [w.mean(), per_swing(p, 0, X7) - per_swing(fair, 0, X7), per_swing(p, X7) - per_swing(fair, X7), ((p[-1] / p[0]) ** (252 / NQ_) - (fair[-1] / fair[0]) ** (252 / NQ_)) * 100, low_(p) - low_(fair)]
        out.append((f, NAME[a], z or "", *[round(y, 2) for y in q], round(r[8], 1), round(r[9], 2), round(r[10], 1), round(low_(p), 1), ok(q), round(gain(q), 2), *[round(y, 2) for y in e]))
    o = pd.DataFrame(out, columns=["fear by", "does", "speed", "old points", "old score", "old worst", "new points", "new score", "new worst", "points", "score", "worst", "money lost", "passes 1", "gain", "avg in", "swing old", "swing new", "points vs same avg", "loss vs same avg"]); o.to_csv("mood/round4.csv", index=False)
    print("K7", np.round(B0, 2), "all", round(row(K7C)[8], 1), "score", round(row(K7C)[9], 2), "money lost", round(low_(K7C), 1), "per swing", round(per_swing(K7C, 0, X7), 2), round(per_swing(K7C, X7), 2)); print("pass", int(o["passes 1"].sum()), "of", len(o)); print(o.sort_values("gain", ascending=False).iloc[:, :15].head(14).to_string()); print("\nmoney rules against always the same share:"); print(o[o["avg in"].notna()].sort_values("points vs same avg", ascending=False)[["fear by", "does", "speed", "points", "money lost", "avg in", "swing old", "swing new", "points vs same avg", "loss vs same avg"]].to_string()); print(o.groupby("does")[["points", "score", "worst", "money lost"]].mean().round(2).to_string())
    rng = np.random.default_rng(5); g_, w_, n_ = [], [], []; best_w = max(min(a, b) for a, b in zip(o["swing old"], o["swing new"]) if a == a); fp = {(a, round(m, 3)): None for a in LEV for m in ()}
    for u in range(300):
        m = int(rng.integers(252, NQ_ - 252)); mvd = {k: tuple(np.r_[np.zeros(A0), np.roll(np.nan_to_num(y[A0:].astype(float)), m)].astype(y.dtype) for y in x) for k, x in FEAR.items()}; gs, ws = [], []
        for f, a, z in G4:
            if a == "r" and u >= 60: continue
            p = v4(mvd[f], a, z); q = quick(p); gs.append(gain(q))
            if a in LEV: w = share(put(*LEV[a], mvd[f]), z, USUAL[a]); fair = money(rK, np.full(NQ_, w.mean())); ws.append(min(per_swing(p, 0, X7) - per_swing(fair, 0, X7), per_swing(p, X7) - per_swing(fair, X7)))
        g_.append(max(gs)); w_.append(max(ws))
    print("\nLUCK best of all | score: real", o.gain.max(), "beats", f"{np.mean(np.array(g_) < o.gain.max()):.0%}", "luck middle", round(np.median(g_), 2), "95:", round(np.quantile(g_, .95), 2), "| money rules, return for the swing: real", best_w, "beats", f"{np.mean(np.array(w_) < best_w):.0%}", "luck middle", round(np.median(w_), 3), "95:", round(np.quantile(w_, .95), 3))
