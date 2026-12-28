"""The rest of the attack: the full version (news + leave out the fifth with the smallest place in managers' funds) with everyone's news, and part 7's other start days (Dec 28, 2026).      python break_both.py       results: break_both.csv"""
import break_news as B
from break_news import *
F_ = {(b, n): f for b, n, f in names()}; aw = c(feature(np.load(F_[("managers", "average weight")]))); H = news_(); Z = 0 * H; plain = go(Z); keep_ = ON & (aw > .2); mg = lambda h, **k: together([team(np.where(keep_, pct(z) + .25 * h, np.nan), **k) for z in (S, RS)])
tell("news alone", go(H), plain); tell("managers alone", mg(Z), plain); tell("both", mg(H), plain)
te = np.isin(SIC[np.maximum(COL, 0)], (35, 36, 73)); T_ = lambda h, k: together([team(np.where(k & ~te, pct(np.where(te, np.nan, z)) + .25 * h, np.nan)) for z in (S, RS)]); tell("both, no tech", T_(H, keep_), T_(Z, ON))
V_ = np.where(ON, np.load(BOX_ + "value.npy", mmap_mode="r")[D[:, None], np.maximum(COL, 0)], np.nan); sz = c(pct(V_)); tell("size instead of managers (leave out the smallest fifth)", together([team(np.where(ON & (sz > .2), pct(z) + .25 * H, np.nan)) for z in (S, RS)]), plain)
# each start day alone and the halves evened out on other days: gain a year since April 2014
def parts(score):
    global OFF
    out = []
    for f in OFF:
        all_in.OFF = [f]; out.append(all_in.team(score))
    all_in.OFF = OFF; return out
g = []
A = [[parts(x) for x in ((pct(z)), pct(z) + .25 * H, np.where(keep_, pct(z) + .25 * H, np.nan))] for z in (S, RS)]
for f in range(len(OFF)):
    for ph in (0, 21, 42):
        def tog(ps):
            r = np.array([np.r_[0, p[1:] / p[:-1] - 1] for p in ps]); w = np.ones(2) / 2; v = [1.]
            for t in range(1, r.shape[1]):
                w = w * (1 + r[:, t]); v.append(w.sum())
                if t % 63 == ph:
                    w = np.full(2, w.sum() / 2)
            return np.array(v)
        q = [tog([A[0][k][f], A[1][k][f]]) for k in range(3)]; g.append([grade(x, "2014-04-01", "2027-01-01")[0] for x in q])
g = np.array(g); print("21 mixes of start day and evening-out day: plain %.1f to %.1f | gain from news %+.1f to %+.1f, better in %d of 21 | gain from both %+.1f to %+.1f, better in %d of 21" % (g[:, 0].min(), g[:, 0].max(), (g[:, 1] - g[:, 0]).min(), (g[:, 1] - g[:, 0]).max(), (g[:, 1] > g[:, 0]).sum(), (g[:, 2] - g[:, 0]).min(), (g[:, 2] - g[:, 0]).max(), (g[:, 2] > g[:, 0]).sum()))
lr = (np.diff(np.log(mg(H))) - np.diff(np.log(plain)))[day("2014-04-01") - A0:]; q_ = lr[:len(lr) // 63 * 63].reshape(-1, 63).sum(1); bs = np.random.default_rng(1).choice(q_, (10000, len(q_))).mean(1) * 400; print(f"both: gain a year {q_.mean() * 400:+.1f}, 90% between {np.quantile(bs, .05):+.1f} and {np.quantile(bs, .95):+.1f}, above zero {np.mean(bs > 0):.0%}")
pd.DataFrame(B.rows, columns=["name"] + [f"{b}_{a}" for a in ("2014_17", "2018_22", "2023_26", "all") for b in ("points_without", "points_with", "score_without", "score_with")] + ["worst12_without", "worst12_with"]).round(2).to_csv(os.path.join(HERE_, "break_both.csv"), index=False)
# is the calmer ride luck, and do the managers survive the swap? Each company gets the number of another one of the same size tenth and industry, 150 times
w12 = lambda p: (lambda l: (l[252:] - l[:-252]).min() * 100)((np.log(p) - np.log(SP))[day("2014-04-01") - A0:]); cj = np.maximum(COL, 0); grp = SIC[cj] // 10 * 100 + np.minimum((np.nan_to_num(sz) * 10).astype(int), 9); n_, m_ = [], []
for sd in range(150):
    key = np.random.default_rng(sd).random(M); sw = np.zeros_like(COL); a2 = aw.copy()
    for i in range(len(D)):
        g = np.where(ON[i])[0]; a = g[np.lexsort((COL[i, g], grp[i, g]))]; b = g[np.lexsort((key[COL[i, g]], grp[i, g]))]; sw[i, a] = COL[i, b]; a2[i, a] = aw[i, b]
    p = go(news_(swap=sw)); n_.append([*grade(p, *SPANS[3]), w12(p)]); p = together([team(np.where(ON & (a2 > .2), pct(z), np.nan)) for z in (S, RS)]); m_.append([*grade(p, *SPANS[3]), w12(p)])
for n, x, p in (("news", n_, go(H)), ("managers", m_, mg(Z))):
    x = np.array(x); r = [*grade(p, *SPANS[3]), w12(p)]; print(f"swapped {n}: points middle {np.median(x[:, 0]):+.1f}, real {r[0]:+.1f}, beats {np.mean(x[:, 0] < r[0]):.0%} | score {np.median(x[:, 1]):.1f}, real {r[1]:.1f}, beats {np.mean(x[:, 1] < r[1]):.0%} | worst 12 months {np.median(x[:, 2]):.0f}, best 5% {np.quantile(x[:, 2], .95):.0f}, real {r[2]:.0f}, beats {np.mean(x[:, 2] < r[2]):.0%}")
