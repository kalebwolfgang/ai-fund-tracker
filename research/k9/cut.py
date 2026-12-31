"""Cutting between the monthly checks (Kaleb, Dec 30, 2026, 10:17pm: "it can touch below 40 but if it is below 40 for 5 trading days it gets cut, if it ever goes below 30 or 35 its an instant cut").      python k9/cut.py      written before the run, all versions told
The score is the one of the website (collector/ranking.py): 40 = the last place any of the four lists keeps, 35 and 30 = 11% and 30% further down (Climb place 101 and 117, Recipe 28 and 33). Buying stays monthly; what a cut brings goes at once into the next best of that list, or waits in SPY until the check.
The past data has a look every third trading day, so "5 trading days" is tried as 2 looks in a row (3 to 6 days) and 3 looks (6 to 9 days). Also: cut at once below 40; and by the place on the stock's OWN list instead of its best list.
PASSES like the rest of k9: a better score in 2012-18 and in 2019-26, more points in one and at most 0.5 less in the other, worst 12 months at most 1 deeper. Then luck: the same number of cuts on random held stocks."""
exec(open("k9/base.py").read())
import ctypes, subprocess
subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", "/tmp/cut.so", "k9/cut.c"], check=True); LC = ctypes.CDLL("/tmp/cut.so")
LISTS_ = {"climb": (C1[0], 30, 90, FAR, 0, 1.), "research": (C2[0], 30, 90, NO, 0, 1.), "recipe": (s, 10, 25, FAR, 1, .25), "votes": (sv, 10, 25, FAR, 1, .25)}; ORD = {k: order(v[0]) for k, v in LISTS_.items()}
LOOK = np.full_like(ROW[OFF[0]], -1); LOOK[D] = np.arange(len(D))
def far_down(which):
    """row x column: place divided by the last place kept, the best of the lists (infinite: on none)."""
    z = np.full((len(D), M), np.inf, np.float32)
    for k in which:
        o, keep = ORD[k], LISTS_[k][2]; i, j = np.nonzero(o >= 0); z[i, o[i, j]] = np.minimum(z[i, o[i, j]], (j + 1) / keep)
    return z
ALLR, OWNR = far_down(LISTS_), {k: far_down([k]) for k in LISTS_}
def mask(z, looks, now):
    """below 40 for so many looks in a row, or below `now` at once (39/ratio = points)."""
    b = z > 1; m = b.copy()
    for a in range(1, looks): q = np.zeros_like(b); q[a:] = b[:-a]; m &= q
    return m | (39 / z < now) if now else m
def play(cuts, again=1, info=None):
    """The money of K7. cuts: {list: mask}"""
    ps, inf = {}, np.zeros(3)
    for k, (sc, n, keep, ban, run, cap) in LISTS_.items():
        t, cu, b = 0, np.ascontiguousarray(cuts[k].astype(np.uint8)), B_(ban)
        for f in OFF: out = np.zeros(N - A0); LC.account_c(ptr(R), ptr(GONE), ptr(SPY), M, A0, N - 1, ptr(ROW[f]), ptr(LOOK), ptr(ORD[k]), ptr(b), ptr(cu), ORD[k].shape[1], n, keep, run, ct_.c_double(cap), again, ct_.c_double(meta["COST"]), ptr(out), ptr(inf)); t = t + out
        ps[k] = t / len(OFF)
    for k, z in (("recipe", s), ("votes", sv)): ps[k] = wait(ps[k], BI, heat(z), .5)
    if info is not None: info[:] = inf
    return plate2(J0, together([together([ps["climb"], ps["research"]]), together([ps["recipe"], ps["votes"]])]), [.05] * len(J0))
Z0 = {k: np.zeros((len(D), M), bool) for k in LISTS_}
if __name__ == "__main__":
    print("without cuts it is K7:", near_(play(Z0), K7P)); base = row(K7P); rows = []; yrs = (N - A0) / 252
    def tell_(n, p, inf):
        r = row(p); ok = r[1] > base[1] and r[5] > base[5] and max(r[0] - base[0], r[4] - base[4]) > 0 and min(r[0] - base[0], r[4] - base[4]) >= -.5 and r[10] >= base[10] - 1
        rows.append((n, *r, inf[2] / 7 / yrs, inf[1] / 28 / yrs)); print(f"{n:62} {r[8]:+5.1f} ({r[0]:+5.1f} {r[4]:+5.1f}) score {r[9]:.2f} ({r[1]:.2f} {r[5]:.2f}) worst {r[10]:5.1f} fall {r[11]:5.1f} | cuts a year {inf[2] / 7 / yrs:4.0f} traded a year {inf[1] / 28 / yrs:.0%} {'PASSES' if ok else ''}", flush=True); return ok
    inf = np.zeros(3); play(Z0, info=inf); tell_("K7 as it is", K7P, inf); good = []
    for who, z in (("best list", {k: ALLR for k in LISTS_}), ("own list", OWNR)):
        for looks, now in ((2, 35), (2, 30), (3, 35), (3, 30), (1, 0), (2, 0)):
            for again in (1, 0):
                m = {k: mask(z[k], looks, now) for k in LISTS_}; inf = np.zeros(3); p = play(m, again, inf)
                n = f"{who}: " + (f"under 40 for {looks} looks" if looks > 1 else "under 40 at once") + (f", under {now} at once" if now else "") + (", next best" if again else ", SPY till the check")
                if tell_(n, p, inf): good.append((n, m, again))
    pd.DataFrame(rows, columns=["what"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall", "cuts_a_year", "traded_a_year"]).round(2).to_csv("k9/cut.csv", index=False)
