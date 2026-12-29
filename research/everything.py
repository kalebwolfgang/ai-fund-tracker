"""EVERYTHING IN ONE POT (Kaleb, Dec 29, 2026, 5:36pm: "any other combo of all the ideas we've tried?"). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python everything.py       results: everything_best.csv
PIECES (23 teams, each a whole account by itself, reports read by script, tech teams with the hot stocks brake by their own ten stocks): third account | third account again (so it can weigh double) | recipe | recipe without brake | votes | votes without brake | climb 30 | research 30 | small teams: trend, climb, sales speeding up, profit up, research, news, developers | getting better | tailwind | cheap tech | sales growing company + tailwind (both high) | banks rule | industry rule | health, energy, consumer rules | calmest 30
MIXES: every set of 1 to 6 pieces, equal money, evened out every 63 days.
ON TOP (4): nothing | forecast jumps at good companies, none while hot (K6) | the same, winners run | sales jumps with a third of the industry
  all together about 145,000 x 4 = 580,000 mixes, no weights tuned.
 1 how many beat K6 in points, score and worst 12 months in BOTH halves?  2 FAIR: the 20 best by score of one half (with at least 8 points a year), their average result in the other half; and how much does a mix's score in one half say about the other (correlation)?
 3 WALKING FORWARD: every January from 2016 on the 20 best mixes by the score of all years BEFORE (at least 8 points a year), a twentieth of the money each, for that year. Against K6 in the same years, against the average of all mixes. This is what "search for the best combo" is really worth.
 4 the best by the weaker half, with all years known: what it is made of, which pieces come back in the best 200, and how it does without June 2026 on.
Pieces themselves were found with all years known, so even 3 is a little flattered; K6 even more."""
SRCF = open("five_fixes.py").read(); exec(SRCF[:SRCF.index('qi = np.arange(0, NQ, 63)')]); import itertools
def note(n, p): r = row(p); say(n[:44], r); return r
GOOD = pct(av([rel("operating profit on assets"), rel("gross margin"), rel("cash on assets"), 1 - rel("more shares than a year ago")])); tn = lambda x: br(pct(np.where(TT, x, np.nan))); raw10 = lambda x: stakes(np.where(TT, x, np.nan)); SM = {"small " + k: br(v) for k, v in SMALL.items()}
PC = {"third": T_, "third again": T_, "recipe": RB, "recipe no brake": stakes(s), "votes": VO[0], "votes no brake": stakes(sv), "climb 30": Z9["climb 30"], "research 30": Z9["research 30"], **SM, "getting better": tn(BETTER), "tailwind": tn(TW), "cheap tech": CHEAP, "better + tailwind": tn(low(BETTER, TW)), "banks": Z9["area finance"], "industry": Z9["area industry"], "health": Z9["area health"], "energy": Z9["area energy"], "consumer": Z9["area consumer"], "calm": Z9["big: calm"]}; NM = list(PC); print(len(NM), "pieces")
def over(L, z=.05, cap=.3):
    w, x, act, cost = np.zeros(N), np.zeros(N), {}, np.zeros(N)
    for q, e, j, i in sorted(L):
        act = {a: b for a, b in act.items() if b > q}
        if j in act or (len(act) + 1) * z > cap + 1e-9: continue
        act[j] = e; w[q + 1:e + 1] += z; x[q + 1:e + 1] += z * np.nan_to_num(R[q + 1:e + 1, j]); cost[q + 1] += .003 * z; cost[min(e, N - 1)] += .003 * z
    return w[A0:].astype(np.float32), (x - cost)[A0:].astype(np.float32)
OV = {"nothing": (np.zeros(NQ, np.float32), np.zeros(NQ, np.float32)), "jumps": over(J0), "jumps run": over(run_out(J0, 999)), "group sales jumps": over(cases(TT & SS & (SH >= 1 / 3)))}; RP = np.stack([r_(PC[k]) for k in NM]).astype(np.float32); rs = r_(SP).astype(np.float32); K6 = build(()); k6 = note("K6", K6)
# growth of each piece inside every 63-day block, so that mixes are evened out like the real ones
GR = np.zeros_like(RP); ST9 = np.arange(1, NQ, 63)
for a in ST9: GR[:, a:a + 63] = np.cumprod(1 + RP[:, a:a + 63], 1)
SETS_ = [c_ for n in range(1, 7) for c_ in itertools.combinations(range(len(NM)), n) if not (1 in c_ and 0 not in c_)]; MX = np.zeros((len(SETS_), len(NM)), np.float32)
for i, c_ in enumerate(SETS_): MX[i, list(c_)] = 1 / len(c_)
print(len(SETS_), "sets"); Hx = X_ ; lsp = np.log1p(rs); YB = [int(np.searchsorted(DATES[A0:], f"{y}-01-01")) for y in range(2012, 2028)]; YB[-1] = NQ; YB[0] = 1; may = int(np.searchsorted(DATES[A0:], "2026-06-01")); ql = [(a, a + 63) for a in range(1, NQ - 62, 63)]; qh = np.array([b_ <= Hx for a, b_ in ql]); QE = np.r_[0, [b_ - 1 for a, b_ in ql]]; YR = np.array([int(DATES[A0 + b_ - 1][:4]) for a, b_ in ql]); SP_ = np.cumsum(lsp, dtype=np.float64); OUT = {}
def score_(z, n_): return z.mean(1) * 4 / (z.std(1) * 2) * (z.shape[1] / 4) ** .5
for on, (w, x) in OV.items():
    res = []; 
    for a in range(0, len(SETS_), 3000):
        g = MX[a:a + 3000] @ GR; prev = np.ones_like(g); prev[:, 1:] = g[:, :-1]; prev[:, ST9] = 1; d = g / prev - 1; d[:, 0] = 0; d = (1 - w) * d + x; l = np.cumsum(np.log1p(d), 1, dtype=np.float64); lead = l - SP_; Qz = np.diff(lead[:, QE], axis=1); yrs = np.stack([lead[:, YB[i + 1] - 1] - lead[:, YB[i] - 1] for i in range(15)], 1); pt = lambda i, j: (np.exp((l[:, j] - l[:, i]) * 252 / (j - i)) - np.exp((SP_[j] - SP_[i]) * 252 / (j - i))) * 100; s21 = lead[:, ::21]; wo = (s21[:, 12:] - s21[:, :-12]); wh = np.arange(wo.shape[1]) * 21 + 252 < Hx; wl = np.arange(wo.shape[1]) * 21 >= Hx
        res.append(np.c_[pt(0, Hx - 1), score_(Qz[:, qh], 0), wo[:, wh].min(1) * 100, pt(Hx - 1, NQ - 1), score_(Qz[:, ~qh], 0), wo[:, wl].min(1) * 100, pt(0, NQ - 1), score_(Qz, 0), wo.min(1) * 100, score_(Qz[:, [b_ <= may for u, b_ in ql]], 0), Qz * 100, yrs * 100])
    OUT[on] = np.concatenate(res).astype(np.float32); print(on, "done", flush=True)
nQ = len(ql); A = np.concatenate([OUT[k] for k in OV]); who = lambda i: (list(OV)[i // len(SETS_)], [NM[j] for j in SETS_[i % len(SETS_)]]); C9 = ["old", "old_score", "old_worst", "new", "new_score", "new_worst", "all", "all_score", "all_worst", "may_score"]; kq = np.diff((np.log(K6) - np.log(SP))[QE]) * 100; ks = lambda m: kq[m].mean() * 4 / (kq[m].std() * 2) * (m.sum() / 4) ** .5; ky = np.array([(np.log(K6[YB[i + 1] - 1] / K6[YB[i] - 1]) - np.log(SP[YB[i + 1] - 1] / SP[YB[i] - 1])) * 100 for i in range(15)]); print(f"K6 on the same yardstick: score {ks(qh):.2f} / {ks(~qh):.2f}, all {ks(np.ones(nQ, bool)):.2f}"); print("mixes", len(A), "| middle of all:", dict(zip(C9, np.median(A[:, :10], 0).round(1))))
b_ = (A[:, 0] > k6[0]) & (A[:, 1] > ks(qh)) & (A[:, 3] > k6[4]) & (A[:, 4] > ks(~qh)); w_ = A[:, 8] >= w12(K6); print("1 better than K6 in points and score in both halves:", int(b_.sum()), f"({b_.mean():.2%}), and no deeper worst year:", int((b_ & w_).sum())); g8 = A[:, 6] >= 8
print("2 one half says about the other: score", round(float(np.corrcoef(A[::7, 1], A[::7, 4])[0, 1]), 2), "points", round(float(np.corrcoef(A[::7, 0], A[::7, 3])[0, 1]), 2))
for x_, y_, n_ in ((1, 3, "chosen on 2012-18, then 2019-26"), (4, 0, "chosen on 2019-26, then 2012-18")): i = np.flatnonzero(A[:, x_ - 1] >= 8); i = i[np.argsort(-A[i, x_])[:20]]; print("  FAIR", n_, "average", A[i][:, y_:y_ + 3].mean(0).round(2), "| K6", np.round(k6[4:7] if y_ == 3 else k6[0:3], 2), "| all mixes", A[:, y_:y_ + 3].mean(0).round(2), "| first:", who(i[0]))
print("3 walking forward"); Y = A[:, 10 + nQ:]; Qa = A[:, 10:10 + nQ]; wf, av9 = [], []
for y in range(4, 15):
    m = YR < 2012 + y; z = Qa[:, m]; sc = z.mean(1) / z.std(1); i = np.flatnonzero(Y[:, :y].mean(1) >= 8); i = i[np.argsort(-sc[i])[:20]]; wf.append(Y[i, y].mean()); av9.append(Y[:, y].mean()); print(f"   {2012 + y}: chosen {Y[i, y].mean():+.1f}, K6 {ky[y]:+.1f}, average mix {Y[:, y].mean():+.1f} | first: {who(i[0])}")
wf = np.array(wf); print("   average a year: chosen", wf.mean().round(1), "K6", ky[4:].mean().round(1), "average mix", np.mean(av9).round(1), "| chosen better than K6 in", int((wf > ky[4:]).sum()), "of 11 years | swings", wf.std().round(1), ky[4:].std().round(1))
L_ = np.minimum(A[:, 1] - ks(qh), A[:, 4] - ks(~qh)); ok = np.flatnonzero((A[:, 6] >= 10)); o = ok[np.argsort(-L_[ok])]; print("4 best by the weaker half (10 points or more):"); rw = []
for i in o[:15]: print("   ", dict(zip(C9, A[i, :10].round(1))), who(i))
import collections; ct = collections.Counter(k for i in o[:200] for k in who(i)[1]); base = MX.astype(bool).mean(0); print("   in the best 200:", [(k, f"{v / 200:.0%}", f"usual {base[NM.index(k)]:.0%}") for k, v in ct.most_common(14)], collections.Counter(who(i)[0] for i in o[:200]))
for i in list(o[:3]):
    on, ps = who(i); b = together([PC[k] for k in ps]); w, x = OV[on]; p = np.cumprod(1 + (1 - w) * r_(b) + x); note("+".join(ps)[:44], p); print("       ", on, ps)
pd.DataFrame([(who(i)[0], " + ".join(who(i)[1]), *A[i, :10]) for i in o[:500]], columns=["on top", "pieces"] + C9).round(2).to_csv("everything_best.csv", index=False); np.savez_compressed("/tmp/everything.npz", best=A[o[:500]])
