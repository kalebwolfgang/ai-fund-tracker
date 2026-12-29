"""Trying to break the best of new_combos.py (Dec 29, 2026). THIS LIST WAS SAVED TO GITHUB BEFORE ANY OF IT WAS RUN.      python break_combos.py      results: break_combos.csv
Nothing in new_combos.py beat the third account's rules in both halves by points and score. Four are worth attacking, because they are calmer or came close:
 A four teams: climb + research + visas + talk, news and managers helping the first two        C the same without visas
 B one list: visas + contracts, with news, managers and the report mix                      D ten tech stocks out of the hand-read ones: climb + last beat
 next to T the third account's rules and V the same + visas (potential idea A).
 1 SWAPS: in A the visas and the talk, in B the visas and the contracts, go to another company of the same industry and size (third), 100 times.      2 without the 5 and the 10 stocks that made it the most (each loses its own)      3 without tech      4 without the 20 biggest
 5 at 0.4% a trade      6 the worst of the seven start days      7 the added numbers 12 months old      8 three spans: 2014-17, 2018-22, 2023-26      9 B and D with the report numbers of another read company, 100 times"""
import sys
sys.argv = [sys.argv[0], "none"]
exec(open("new_combos.py").read().replace("STEP = sys.argv[1]", "STEP = 'none'"))
V_ = np.where(ON, np.load(BOX_ + "value.npy", mmap_mode="r")[D[:, None], cj], np.nan); big = pd.DataFrame(-V_).rank(axis=1).values; te = np.isin(SIC[cj], (35, 36, 73)); r2 = lambda x: np.where(READ, c(pct(np.where(READ, x, np.nan))), np.nan)


def go2(ban=None, off=None, swap=None, rep=None, late=None, **k):
    """All the accounts under one condition. swap: function that changes the added blocks; ban: stocks that can't be bought."""
    b = dict(BL); R1, H1 = RP, HR
    if swap is not None: b = {q: (swap(x) if q in ("visas", "talk", "contracts") else x) for q, x in b.items()}
    if late is not None: b = {**b, **late}
    if rep is not None: R1 = {q: rep(x) for q, x in RP.items()}; H1 = c(R1["report mix"])
    ok = ON if ban is None else ON & ~ban; m = lambda x: np.where(ok, x, np.nan); tm = lambda x, **z: team(m(x), **{**k, **z}); h = lambda x: np.where(KEEP, pct(m(x)) + .25 * Hn, np.nan)
    if off is not None: all_in.OFF = [off]
    a, r, v, t = tm(h(b["climb"])), tm(h(b["research"])), tm(b["visas"]), tm(b["talk"]); o = {"T": together([a, r]), "V": together([a, r, v]), "A": together([a, r, v, t]), "C": together([a, r, t]), "B": tm(h(np.where(ON, (c(b["visas"]) + c(b["contracts"])) / 2, np.nan)) + .25 * H1), "D": tm(r2(b["climb"]) + r2(R1["beat"]), n=10, keep=25)}
    if off is not None: all_in.OFF = OFF
    return o


ROWS = []
def tell(n, o):
    for k, p in o.items(): g = g6(p); ROWS.append((n, k, *g, won(p), w12(p))); print(f"{n:32} {k} {line(g)} | won {won(p)} | worst {w12(p):+.0f}", flush=True)


base_ = go2(); tell("as found", base_)
IA = SIC[cj] // 10; vr = np.where(ON, np.minimum((np.nan_to_num(pct(V_)) * 3).astype(int), 2), 0); GR = np.where(ON, IA * 10 + vr, -1)
def swapper(sd):
    key = np.random.default_rng(sd).random(M)
    def f(x):
        ok = np.isfinite(x); y = np.full(x.shape, np.nan, np.float32)
        for i in range(len(D)):
            z = np.flatnonzero(ok[i]); y[i, z[np.lexsort((COL[i, z], GR[i, z]))]] = x[i, z[np.lexsort((key[COL[i, z]], GR[i, z]))]]
        return y
    return f
q = {k: [] for k in "VACB"}
for sd in range(100):
    o = go2(swap=swapper(sd)); [q[k].append(g6(o[k])) for k in q]
for k, z in q.items(): z = np.array(z); g = np.array(g6(base_[k])); print(f"1 swapped inside industry and size  {k}: middle {line(np.median(z, 0))} | best 5% {line(np.quantile(z, .95, 0))} | the real one beats: points {np.mean(z[:, 4] < g[4]):.0%}, score {np.mean(z[:, 5] < g[5]):.0%}, score in both halves {np.mean(z[:, 1] < g[1]):.0%} {np.mean(z[:, 3] < g[3]):.0%}", flush=True)


def stars(scores, k, n=30):
    g = np.zeros(M)
    for s in scores:
        o = np.argsort(-np.where(np.isfinite(s), s, -9), 1)[:, :n]
        for i in range(0, len(D) - 7, 7):
            z = o[i][np.isfinite(s[i, o[i]])]; j = COL[i, z]; e = D[min(i + 7, len(D) - 1)]; g[j] += np.log(np.prod(1 + R[D[i] + 1:e + 1, j], 0) / np.prod(1 + SPY[D[i] + 1:e + 1]))
    return np.argsort(-g)[:k]
h = lambda x: np.where(KEEP, pct(x) + .25 * Hn, np.nan); SC = {"T": [h(S), h(RS)], "V": [h(S), h(RS), BL["visas"]], "A": [h(S), h(RS), BL["visas"], BL["talk"]], "C": [h(S), h(RS), BL["talk"]], "B": [h(np.where(ON, (c(BL["visas"]) + c(BL["contracts"])) / 2, np.nan)) + .25 * HR], "D": [r2(S) + r2(RP["beat"])]}
for k in (5, 10):
    o = {}
    for a, s in SC.items():
        z = stars(s, k, 10 if a == "D" else 30); o[a] = go2(ban=np.isin(COL, z))[a]
        if k == 10: print("   best stocks of", a, [meta["SYM"][j] for j in z])
    tell(f"2 without its {k} best stocks", o)
tell("3 without tech", {k: p for k, p in go2(ban=te).items() if k != "D"}); tell("4 without the 20 biggest", go2(ban=big <= 20)); tell("5 at 0.4% a trade", go2(cost=.004))
fl = [go2(off=z) for z in OFF]; print("6 start days one by one, all years:", {k: f"{min(g6(o[k])[4] for o in fl):+.1f} to {max(g6(o[k])[4] for o in fl):+.1f}, score {min(g6(o[k])[5] for o in fl):.1f} to {max(g6(o[k])[5] for o in fl):.1f}" for k in "TVABCD"})
def year_old(x):
    """Every company's number as it was 12 months before."""
    z = np.full((len(D), M), np.nan, np.float32); ii, kk = np.nonzero(ON); z[ii, cj[ii, kk]] = x[ii, kk]; b = np.searchsorted(D, D - 252, side="right") - 1; return pct(np.where((b >= 0)[:, None], z[np.maximum(b, 0)[:, None], cj], np.nan))
tell("7 added numbers a year old", {k: p for k, p in go2(late={k: year_old(BL[k]) for k in ("visas", "talk", "contracts")}).items() if k in "VABC"})
print("8 spans:"); [print("  ", k, " | ".join(f"{n} {grade(p, a, b)[0]:+.1f} ({grade(p, a, b)[1]:.1f})" for n, (a, b) in zip(("2014-17", "2018-22", "2023-26"), SPANS))) for k, p in base_.items()]
z9 = {"B": [], "D": []}
for s in range(100):
    js = np.flatnonzero(np.isin(np.arange(M), cj[READ])); to = np.arange(M); to[js] = np.random.default_rng(s).permutation(js)
    def rep(v):
        z = np.full((len(D), M), np.nan, np.float32); ii, kk = np.nonzero(READ); z[ii, cj[ii, kk]] = v[ii, kk]; return np.where(READ, np.take_along_axis(z[:, to], cj, 1), np.nan)
    o = go2(rep=rep); [z9[k].append(g6(o[k])) for k in z9]
for k, z in z9.items(): z = np.array(z); g = g6(base_[k]); print(f"9 reports of another company  {k}: middle {line(np.median(z, 0))}, the real one beats {np.mean(z[:, 4] < g[4]):.0%} by points, {np.mean(z[:, 5] < g[5]):.0%} by score")
print("alike by quarter:"); l_ = {k: np.diff(np.log(p))[:len(p) // 63 * 63 - 63].reshape(-1, 63).sum(1) - np.diff(np.log(SP))[:len(p) // 63 * 63 - 63].reshape(-1, 63).sum(1) for k, p in {**base_, "climb": ST, "research": RT, "visas": team(BL["visas"]), "talk": team(BL["talk"])}.items()}; print(pd.DataFrame(l_).corr().round(2).to_string())
i = len(D) - 1; print("today, A's talk team:", [meta["SYM"][j] for j in COL[i][np.argsort(-np.nan_to_num(BL["talk"][i], nan=-1))[:15]]], "| visas:", [meta["SYM"][j] for j in COL[i][np.argsort(-np.nan_to_num(BL["visas"][i], nan=-1))[:15]]], "| D:", [meta["SYM"][j] for j in COL[i][np.argsort(-np.nan_to_num(SC["D"][0][i], nan=-1))[:10]]])
pd.DataFrame(ROWS, columns=["test", "account", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv("break_combos.csv", index=False)
