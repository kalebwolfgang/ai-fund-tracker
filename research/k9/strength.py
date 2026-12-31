"""STEP 1 of k9/PLAN.md: how strong is K7 really? Only looking.      python k9/strength.py      results: k9/strength.csv"""
exec(open("k9/base.py").read()); B0 = build7(); b0 = row(B0); say("K7, right news", b0); out = [("K7", *b0)]
def tell_(n, p): r = row(p); say(n[:44], r); out.append((n, *r)); return r
yrs = (len(B0) - 1) / 252; ann = lambda p: (p[-1] / p[0]) ** (1 / yrs) - 1; print(f"K7 {ann(B0):.1%} a year, SPY {ann(SP):.1%}")
qi_ = np.arange(0, len(B0), 63); lk, ls_ = np.diff(np.log(B0[qi_])), np.diff(np.log(SP[qi_])); d_ = lk - ls_; g = np.random.default_rng(1); n = len(d_); L4 = []
for z in range(5000): i = np.concatenate([np.arange(a, a + 4) % n for a in g.integers(0, n, n // 4 + 1)])[:n]; L4.append((np.exp(lk[i].mean() * 4) - np.exp(ls_[i].mean() * 4)) * 100)
L4 = np.array(L4); print(f"1 DRAWN AGAIN: lead middle {np.median(L4):+.1f}, 5 to 95 of 100: {np.quantile(L4, .05):+.1f} to {np.quantile(L4, .95):+.1f} | above 0: {(L4 > 0).mean():.1%}, above 5: {(L4 > 5).mean():.0%}, above 10: {(L4 > 10).mean():.0%}")
# who made the lead: every stay of every part, equal stakes
con = np.zeros(M)
for sc, n_, kp, w in ((C1[0], 30, 90, .25), (C2[0], 30, 90, .25), (s, 10, 25, .25), (sv, 10, 25, .25)): z = stays(sc, n_, kp); np.add.at(con, z.j.values, w / n_ / 7 * ((CL[z.e, z.j] - CL[z.a, z.j]) - (LS[z.e] - LS[z.a])))
for q, e, j, i in J0: con[j] += .05 * ((CL[e, j] - CL[q, j]) - (LS[e] - LS[q]))
best = np.argsort(-con); print("2 the 20 stocks that gave the most:", [f"{SY[j]} {con[j] / con.sum():.0%}" for j in best[:20]], "| the best 10 together", f"{con[best[:10]].sum() / con.sum():.0%}")
def ban_(js): m = np.zeros(M, bool); m[js] = True; b = NO.copy().astype(bool); b[:, m] = True; return build7(far=np.asarray(FAR, bool) | b, rsfar=b, J=[x for x in J0 if not m[x[2]]])
for k in (5, 10, 20): tell_(f"2 without its {k} best stocks", ban_(best[:k]))
# the luckless too: 10 best AND 10 worst out
tell_("2 without its 10 best and 10 worst", ban_(np.r_[best[:10], best[-10:]]))
R5 = np.array([row(ban_(np.flatnonzero(np.random.default_rng(z).random(M) < .2))) for z in range(50)]); print(f"3 ONE IN FIVE COMPANIES OUT, 50 times: points {R5[:, 8].min():+.1f} to {R5[:, 8].max():+.1f}, middle {np.median(R5[:, 8]):+.1f} | score {R5[:, 9].min():.1f} to {R5[:, 9].max():.1f}, middle {np.median(R5[:, 9]):.1f} | ahead in both halves {np.mean((R5[:, 0] > 0) & (R5[:, 4] > 0)):.0%}")
Y_ = np.array([x[:4] for x in DATES[A0:]]); yl = {}
for y in sorted(set(Y_)): i = np.flatnonzero(Y_ == y); a = max(i[0] - 1, 0); yl[y] = (B0[i[-1]] / B0[a] - SP[i[-1]] / SP[a]) * 100
print("4 year by year, points ahead:", {k: round(float(v)) for k, v in yl.items()}); lo = []
for y in yl: m = Y_ != y; x = np.exp(np.r_[0, np.cumsum(np.diff(np.log(B0))[m[1:]])]); z = np.exp(np.r_[0, np.cumsum(np.diff(np.log(SP))[m[1:]])]); t = m.sum() / 252; lo.append((y, (x[-1] ** (1 / t) - z[-1] ** (1 / t)) * 100))
print("4 one year left out:", f"{min(v for _, v in lo):+.1f} ({min(lo, key=lambda q: q[1])[0]} out) to {max(v for _, v in lo):+.1f}")
c0 = meta["COST"]
for k in (.003, .005): meta["COST"] = k; tell_(f"5 trades cost {k:.2%}", build7())
meta["COST"] = c0; R0 = {f: ROW[f].copy() for f in OFF}
for k in (1, 5, 10):
    for f in OFF: ROW[f] = np.r_[np.full(k, -1, R0[f].dtype), R0[f][:-k]]; ROW[f] = np.ascontiguousarray(ROW[f])
    tell_(f"5 everything {k} days later", build7(J=[(min(q + k, N - 2), min(e + k, N - 1), j, i) for q, e, j, i in J0]))
for f in OFF: ROW[f] = R0[f]
# random picks inside the same lists, changed every 84 deciding days (a year)
def rnd(ok, z): g = np.random.default_rng(z); u = np.stack([g.random(M) for _ in range(len(D) // 84 + 1)]); return np.where(ok, np.stack([u[i // 84] for i in range(len(D))])[np.arange(len(D))[:, None], cj], np.nan)
a, b = [], []
for z in range(100):
    JR9 = [(q, e, int(np.random.default_rng(z * 999 + k).choice(COL[i][TT[i]])), i) for k, (q, e, j, i) in enumerate(J0)]; x = build7(rnd(np.isfinite(C1[0]), z), rnd(np.isfinite(C2[0]), z + 500), rnd(TT, z + 1000), rnd(TT, z + 1500), J=JR9); a.append(row(x)); b.append(row(build7(rnd(ON, z), rnd(ON, z + 500), rnd(TT, z + 1000), rnd(TT, z + 1500), J=JR9)))
a, b = np.array(a), np.array(b); print(f"6 RANDOM PICKS from the same lists, 100 times: middle {np.median(a[:, 8]):+.1f} points, score {np.median(a[:, 9]):.1f}, best of 100 {a[:, 8].max():+.1f} and {a[:, 9].max():.1f} | from all big stocks and all big tech: {np.median(b[:, 8]):+.1f}, {np.median(b[:, 9]):.1f}, best {b[:, 8].max():+.1f} and {b[:, 9].max():.1f}")
# 7 taxes, rough: every stay is a lot of 1 / n of its part; gains taxed in the year they are sold
tax = {y: 0. for y in yl}; un = 0.
for sc, n_, kp, w in ((C1[0], 30, 90, .25), (C2[0], 30, 90, .25), (s, 10, 25, .25), (sv, 10, 25, .25)):
    z = stays(sc, n_, kp); gain = np.expm1(CL[z.e, z.j] - CL[z.a, z.j]); short = (z.e - z.a).values <= 252; open_ = z.e.values >= N - 1
    for g_, sh, op, e in zip(gain, short, open_, z.e.values):
        v = w / n_ / 7 * g_ * (.24 if sh else .15)
        if op: un += v
        else: tax[DATES[e][:4]] += v
for q, e, j, i in J0: tax[DATES[min(e, N - 1)][:4]] += .05 * np.expm1(CL[e, j] - CL[q, j]) * .24
w_, carry = 1., 0.
for y in yl:
    i = np.flatnonzero(Y_ == y); a_ = max(i[0] - 1, 0); t = tax[y] + carry; carry = min(t, 0.); w_ *= B0[i[-1]] / B0[a_] - max(t, 0.)
w_ *= 1 - max(un, 0) / 1.5; sp_ = 1 + (SP[-1] / SP[0] - 1) * .85; print(f"7 AFTER TAXES (rough): $10,000 becomes ${w_ * 1e4:,.0f} ({w_ ** (1 / yrs) - 1:.1%} a year), before taxes ${B0[-1] / B0[0] * 1e4:,.0f} ({ann(B0):.1%}); SPY held and sold at the end ${sp_ * 1e4:,.0f} ({sp_ ** (1 / yrs) - 1:.1%}) | taxed a year, middle {np.median(list(tax.values())):.1%} of the money")
import math; print("8 LUCK OF THE SEARCH: score", round(b0[9], 2), "| the best of N independent worthless tries would show about", {k: round(math.sqrt(2 * math.log(k)) - (math.log(math.log(k)) + math.log(4 * math.pi)) / (2 * math.sqrt(2 * math.log(k))), 1) for k in (100, 1000, 10000, 800000)})
pd.DataFrame(out).round(2).to_csv("k9/strength.csv", index=False)
