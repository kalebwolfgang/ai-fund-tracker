"""Round 1 of PLAN.md: 10 signals x 5 things to do x 2 speeds, then all moved to other dates 300 times."""
exec(open("mood/base.py").read())
rK, rS, rBI, rT = r_1(K7C), SPR, r_1(BI), r_1(TCK); rRB, rVB, rRN, rVN = (r_1(p) for p in (RECB, VOTB, RECN, VOTN)); c1_ = lambda r: np.cumprod(1 + r)
hotR, hotV = (np.repeat(0., N) for _ in range(2))
for z, h in ((hotR, h_), (hotV, hv_)): x = pd.Series(np.nan, range(N)); x[D] = (h > 25).astype(float); z[:] = x.ffill().fillna(0).values
even = lambda *ps: together(list(ps))
def version(on, act, speed, lag=1, cost=1.):
    if act == "e":            # hot AND the signal: each part apart, instead of its own brake
        ps = [c1_(move(rn, rBI, .5 * held(hz * np.nan_to_num(on), speed, lag), .003 * cost)) for rn, hz in ((rRN, hotR), (rVN, hotV))]; return curve(TCK, even(*ps))
    w = held(on, speed, lag)
    if act == "a": return c1_(move(rK, CASHR, .5 * w, .003 * cost))
    if act == "b": return c1_(move(rK, rS, .5 * w, .003 * cost))
    if act == "c": return curve(TCK, c1_(move(r_1(TECHB), rBI, .5 * w, .003 * cost)))
    if act == "d": return curve(TCK, TECHB, .5 + .25 * w)
ACTS = {"a": "half to cash", "b": "half to SPY", "c": "tech half waits", "d": "tech three quarters", "e": "brake only while on"}
P2 = np.log(SP); GRID = [(k, a, sp_) for k in signals() for a in ACTS for sp_ in ("daily", "21 days")]
def quick(p):
    """points a year, score, worst 12 months: 2012-18, 2019-26."""
    o = []
    for a, b in ((0, X7), (X7, NQ_ - 1)):
        l = (np.log(p) - P2)[a:b + 1]; q = 252 / (b - a); k = (len(l) - 1) // 63; z = np.diff(l[:k * 63 + 1:63]); o += [((p[b] / p[a]) ** q - (SP[b] / SP[a]) ** q) * 100, z.mean() * 4 / (z.std() * 2) * ((b - a) / 252) ** .5, (l[252:] - l[:-252]).min() * 100]
    return o
B0 = quick(K7C)
ok = lambda q: q[1] > B0[1] and q[4] > B0[4] and q[0] > B0[0] - .3 and q[3] > B0[3] - .3 and q[2] >= B0[2] - .05 and q[5] >= B0[5] - .05
gain = lambda q: min(q[1] - B0[1], q[4] - B0[4])          # the smaller of the two gains in score
if __name__ == "__main__":
    print("K7", np.round(B0, 2)); say("K7", row(K7C)); sg = signals(); out = []
    for k, a, sp_ in GRID:
        p = version(sg[k], a, sp_); q = quick(p); r = row(p); out.append((k, ACTS[a], sp_, *[round(z, 2) for z in q], round(r[8], 1), round(r[9], 2), round(r[10], 1), round(low_(p), 1), ok(q), round(gain(q), 2)))
    o = pd.DataFrame(out, columns=["signal", "does", "speed", "old points", "old score", "old worst", "new points", "new score", "new worst", "points", "score", "worst", "money lost at worst", "passes 1", "gain"]); o.to_csv("mood/round1.csv", index=False)
    print("K7 money lost at worst", round(low_(K7C), 1)); print("pass bar 1:", int(o["passes 1"].sum()), "of", len(o)); print(o.sort_values("gain", ascending=False).head(16).to_string()); print("\nby what it does, average gain in score and points:"); print(o.groupby("does")[["points", "score", "worst", "money lost at worst"]].mean().round(2).to_string()); print(o.groupby("signal")[["points", "score", "worst", "money lost at worst"]].mean().round(2).to_string())
    print("\nleast money lost:"); print(o.sort_values("money lost at worst", ascending=False).head(6).to_string())
    import time; t0 = time.time(); g_, n_, best_pts = [], [], []; rng = np.random.default_rng(5)
    for u in range(300):
        m = int(rng.integers(252, NQ_ - 252)); mv = {k: np.r_[np.zeros(A0), np.roll(np.nan_to_num(v[A0:]).astype(float), m)] for k, v in sg.items()}; qs = [quick(version(mv[k], a, sp_)) for k, a, sp_ in GRID]; g_.append(max(gain(q) for q in qs)); n_.append(sum(ok(q) for q in qs)); best_pts.append(max(min(q[0] - B0[0], q[3] - B0[3]) for q in qs))
        if u == 4: print("seconds for 5", round(time.time() - t0), flush=True)
    real = o.gain.max(); rp = max(min(a - B0[0], b - B0[3]) for a, b in zip(o["old points"], o["new points"])); print("LUCK, best of all versions, signals moved to other dates 300 times | gain in score: real", real, "beats", f"{np.mean(np.array(g_) < real):.0%}", "usual luck", round(float(np.median(g_)), 2), "95 of 100", round(float(np.quantile(g_, .95)), 2), "| points: real", round(rp, 2), "beats", f"{np.mean(np.array(best_pts) < rp):.0%}", "| how many pass bar 1: real", int(o["passes 1"].sum()), "luck", int(np.median(n_)), "beats", f"{np.mean(np.array(n_) < o['passes 1'].sum()):.0%}")
