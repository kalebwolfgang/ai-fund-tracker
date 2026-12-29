"""BREAK THE HOT BRAKE (Dec 29, 2026, 4:20pm). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python shock_break.py daily | mixes | old
THE RULE: when the account is more than 10 points ahead of SPY over the last 126 trading days, 50% (or 75%) of the money waits in the bank and industry rules until it no longer is. Looked at every 21 days. It was found among 756 versions in shock.py, so it has to prove itself:
 1 daily   the mix (third account + Kaleb's recipe), 50%: (a) each year left out in turn, and everything from June 2026 on left out: still better than without the brake, in points and in score? (b) how many times did it brake, and what did each time bring? (c) neighbours: 6 to 20 points ahead, 63 to 252 days back, 25 to 100% moved, looked at every 5, 10, 21, 63 days, acting 1, 5, 10 days late; each against no brake: what share is better in points AND score in both halves? (d) SPY instead of banks and industry
 2 mixes   300 other tech mixes (random ones of the kitchen's 4,095, 10 stocks) that never had a say in finding it, and the parts (third account, recipe, small teams): brake on each by its own heat. Better score in how many, in each half, with and without 2026?
 3 old     1928 to 2011, never looked at for this: the climbing tenth of all US stocks (Mom12m, Mom6m, High52; Open Source Asset Pricing), and from 1976 climb + research, by the month against the S&P 500, before costs. The money waits in the S&P 500 | in the tenth buying back most stock (NetPayoutYield, from its first year). Heat = last 6 months more than 10 ahead. By 4 periods: 1928-62, 1963-89, 1990-99, 2000-11.
 HOLDS = (1a) better in score every time, also without June 2026 on; (1c) at least two thirds of the neighbours; (2) a higher score in at least two thirds of the 300 in both halves without 2026; (3) a higher score in at least 3 of the 4 old periods. All told, good or bad."""
from shock import *
STEP = sys.argv[1]; BI = ABS["banks + industry"]; ld = lambda p, k=126: (np.log(p) - np.log(SP)) * 100 - back((np.log(p) - np.log(SP)) * 100, k)


def braked2(p, q, w, look=21, late=1, cost=.0015):
    a, b = ret(p), ret(q); tot = 0; st = sorted({0, look // 3, 2 * look // 3})
    for s in st:
        t = np.arange(n); last = ((t - late - s) // look) * look + s; h = np.where(last >= 0, w[np.maximum(last, 0)], 0); mv = np.abs(np.diff(np.r_[h[0], h])); tot = tot + curve((1 - h) * a + h * b - 2 * cost * mv)
    return tot / len(st)


def part(p, keep):
    """Points a year and score on the kept days only."""
    r, s = np.diff(np.log(p))[keep[1:]], np.diff(np.log(SP))[keep[1:]]; k = len(r) // 63; z = (r - s)[:k * 63].reshape(k, 63).sum(1); q = 252 / len(r); return (np.exp(r.sum() * q) - np.exp(s.sum() * q)) * 100, z.mean() * 4 / (z.std() * 2) * (len(r) / 252) ** .5


hb = lambda p, q=None, sh=.5, x=10, k=126, **z: braked2(p, BI if q is None else q, sh * np.nan_to_num(ld(p, k) > x), **z); Y_ = np.array([d[:4] for d in DT]); no26 = DT < "2026-06-01"; full = np.ones(n, bool); H1, H2 = np.arange(n) < SPLIT_, np.arange(n) >= SPLIT_
if STEP == "daily":
    p = ENG["mix"]; b, bs, b75 = hb(p), hb(p, SP), hb(p, sh=.75)
    for nm, x in (("no brake", p), ("brake 50%, banks and industry", b), ("brake 75%", b75), ("brake 50%, SPY", bs), ("brake 75%, SPY", hb(p, SP, .75))): print(f"{nm:32}", " | ".join("%+.1f (%.1f)" % part(x, k) for k in (H1, H2, full, no26, H2 & no26)), "| worst %.0f fall %.0f" % grade(x)[2:], "(old, new, all, all to May 2026, new to May 2026)")
    print("(a) without one year, points and score better by:", {y: tuple(round(float(u - v), 1) for u, v in zip(part(b, Y_ != y), part(p, Y_ != y))) for y in sorted(set(Y_))}, "| to May 2026", tuple(round(float(u - v), 2) for u, v in zip(part(b, no26), part(p, no26))))
    on = np.nan_to_num(ld(p) > 10) > 0; on = np.repeat(on[::21], 21)[:n]; e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); lb, lp = np.log(b), np.log(p); print("(b) times:", [(DT[i], int(j - i), round(float((lb[min(j + 21, n - 1)] - lb[i]) - (lp[min(j + 21, n - 1)] - lp[i])) * 100, 1)) for i, j in zip(e[::2], e[1::2])])
    P0 = part(p, H1) + part(p, H2); c = []
    for x in (6, 8, 10, 12, 15, 20):
        for k in (63, 84, 126, 168, 252):
            for sh in (.25, .5, .75, 1.):
                for lo in (5, 10, 21, 63):
                    for la in (1, 5, 10):
                        z = hb(p, None, sh, x, k, look=lo, late=la); c.append((x, k, sh, lo, la, *part(z, H1), *part(z, H2), *part(z, H2 & no26), grade(z)[2]))
    c = pd.DataFrame(c, columns=["ahead", "days", "share", "look", "late", "old", "old_score", "new", "new_score", "new_to_may", "new_to_may_score", "worst"]); c["better"] = (c.old > P0[0]) & (c.old_score > P0[1]) & (c.new > P0[2]) & (c.new_score > P0[3]); q = part(p, H2 & no26); c["better_to_may"] = (c.old_score > P0[1]) & (c.new_to_may_score > q[1]); c.round(2).to_csv("shock_neighbours.csv", index=False); print("(c) neighbours", len(c), "better in points and score in both halves:", f"{c.better.mean():.0%}", "| score better in both, to May 2026:", f"{c.better_to_may.mean():.0%}", "| shallower worst 12 months:", f"{(c.worst > grade(p)[2]).mean():.0%}")
    for k in ("ahead", "days", "share", "look", "late"): print(c.groupby(k)[["old", "old_score", "new", "new_score", "new_to_may", "new_to_may_score", "worst", "better", "better_to_may"]].mean().round(2).to_string())
if STEP == "mixes":
    f = "/tmp/mix300.npz"
    if not os.path.exists(f):
        sys.argv = [sys.argv[0], "none"]; G = {"__name__": "k", "__file__": os.path.abspath("kitchen.py")}; K9 = open("kitchen.py").read(); exec(K9[:K9.index('if STEP_ == "valves":')], G); rd = G["ready"]("tech"); o = pd.read_csv("kitchen_tech.csv"); o = o[(o.parts >= 2)].sample(300, random_state=7); np.savez(f, **{m: G["cook"]("tech", G["dish"]("tech", m.split(" + "), rd)) for m in o.mix})
    M = np.load(f); parts = {"third account": T_, "recipe": K_, "small teams": STN, "K2": ENG["K2"], "climb 30": Z["climb 30"], "research 30": Z["research 30"]}; show = lambda k: "%+.1f (%.1f)" % k
    for nm, p in parts.items(): b = hb(p); print(f"{nm:14}", " | ".join(show(part(p, k)) + " -> " + show(part(b, k)) for k in (H1, H2, full, no26)), "| worst %.0f -> %.0f" % (grade(p)[2], grade(b)[2]))
    for q, nq in ((None, "banks and industry"), (SP, "SPY")):
        a = np.array([[v for x in (p, hb(p, q)) for k in (H1, H2, H2 & no26) for v in part(x, k)] + [grade(p)[2], grade(hb(p, q))[2]] for p in (M[m] for m in M.files)]); print(f"300 mixes, waiting in {nq}: score better in 2012-18 {np.mean(a[:, 7] > a[:, 1]):.0%}, 2019-26 {np.mean(a[:, 9] > a[:, 3]):.0%}, 2019 to May 2026 {np.mean(a[:, 11] > a[:, 5]):.0%} | points better {np.mean(a[:, 6] > a[:, 0]):.0%}, {np.mean(a[:, 8] > a[:, 2]):.0%}, {np.mean(a[:, 10] > a[:, 4]):.0%} | worst 12 months shallower {np.mean(a[:, 13] > a[:, 12]):.0%}\n     middle:", " ".join(f"{v:.1f}" for v in np.median(a, 0)))
if STEP == "old":
    L = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "long", ""); Y = pd.read_csv(L + "osap_vw.csv.xz", index_col=0) / 100; S = pd.read_csv(L + "sp500_month.csv", index_col=0).ret / 100; T = Y[[c for c in Y if c.endswith("|10")]].rename(columns=lambda c: c[:-3])["1928-01":"2011-12"]; S = S.reindex(T.index).fillna(0); cl = T[["Mom12m", "Mom6m", "High52"]].mean(axis=1); pay = T["NetPayoutYield"].where(T["NetPayoutYield"].notna(), S)
    def g(r, a, b): x, s = r[a:b], S[a:b]; q = 12 / len(x); d = np.log1p(x) - np.log1p(s); k = len(d) // 3; z = d.values[:k * 3].reshape(k, 3).sum(1); l = np.r_[0, d.cumsum()]; return ((1 + x).prod() ** q - (1 + s).prod() ** q) * 100, z.mean() * 4 / (z.std() * 2) * (len(x) / 12) ** .5, (l[12:] - l[:-12]).min() * 100
    for nm, r, PE in (("climb", cl, (("1928-01", "1962-12"), ("1963-01", "1989-12"), ("1990-01", "1999-12"), ("2000-01", "2011-12"), ("1928-01", "2011-12"))), ("climb + research", (cl + T["RD"])["1976-01":] / 2, (("1976-01", "1989-12"), ("1990-01", "1999-12"), ("2000-01", "2011-12"), ("1976-01", "2011-12")))):
        s_ = S.reindex(r.index); d = np.log1p(r) - np.log1p(s_); h = (d.rolling(6).sum() * 100).shift(1); on = (h > 10).astype(float); nx = d.rolling(6).sum().shift(-5) * 100; print(nm, "| next 6 months after a last half year of:", {k: (round(float(nx[(h > u) & (h <= v)].mean()), 1), f"{((h > u) & (h <= v)).mean():.0%}") for k, u, v in (("under 0", -99, 0), ("0 to 5", 0, 5), ("5 to 10", 5, 10), ("10 to 15", 10, 15), ("over 15", 15, 99))})
        for a, b in PE: print(f"   {a[:4]}-{b[:4]} braking {on[a:b].mean():.0%} of the time:", " | ".join(f"{k} %+.1f (%.1f) worst %.0f" % g(x, a, b) for k, x in (("no brake", r), ("50% S&P", r * (1 - on / 2) + s_ * on / 2), ("50% buybacks", r * (1 - on / 2) + pay.reindex(r.index) * on / 2), ("buybacks alone", pay.reindex(r.index)))))
