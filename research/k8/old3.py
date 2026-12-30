"""The exam: 5% extra on what is on both Climb's 30 and Votes' 10, in the smaller K7 on 2001-2012 (old) and the same machine on 2012-2026 (new).    python k8/old.py old|new"""
import sys; sys.argv = ["old_years.py", sys.argv[1]]; __file__ = "/home/claude/kalebwolfgang/ai-fund-tracker/research/old_years.py"
S_ = open("old_years.py").read(); exec(S_[:S_.index('if __name__ == "__main__":')])
i_ = S_.index("        c0 = np.nanmean"); j_ = S_.index("\n    c = acc(c0"); exec("\n".join(l[8:] for l in S_[i_:j_].split("\n")))          # c0, s, sv exactly as in machine()
P, X = machine(parts=True); rb = np.r_[0, P[1:] / P[:-1] - 1]; hot = (heat(s) > 25) | (heat(sv) > 25)
pc, pv, ps = order(c0), order(sv), order(s); L = lambda p, d, n: [int(j) for j in p[d][:n] if j >= 0]
def lists(d, a=30, b=10): q = set(L(pc, d, a)); return [j for j in L(pv, d, b) if j in q and not FAR[d, j]][:8]
def pay(get, z=.05, cost=.0015):
    w, x, c = np.zeros(N), np.zeros(N), np.zeros(N); n_ = []
    for f in OFF:
        was = set(); ck = when[f]
        for i, t in enumerate(ck):
            e = ck[i + 1] if i + 1 < len(ck) else N - 1; js = get(atd[t]); n_.append(len(js))
            if js: w[t + 1:e + 1] += z * len(js); x[t + 1:e + 1] += z * R[t + 1:e + 1][:, js].sum(1)
            c[t + 1] += 2 * cost * z * len(was ^ set(js)); was = set(js)
    k = len(OFF); return np.cumprod(1 + (1 - w[A0:] / k) * rb + x[A0:] / k - c[A0:] / k), np.mean(n_)
print(f"\n{'points a year against SPY / score / worst 12 months':52}" + "".join(f"{k:>24}" for k in SP_))
def say_(n, p, m=None): print(f"{n:52}" + "".join("{:+9.1f} {:5.1f} {:6.0f}  ".format(*res(p, *v)[:3]) + " " for v in SP_.values()) + f" money {res(p, *SP_['ALL'])[4]:.0f}%" + (f" | {m:.1f} extras" if m is not None else ""), flush=True)
say_("K7 small", P); q0, m0 = pay(lists); say_("with 5% extra on Climb AND Votes", q0, m0); say_("  10% extra", *pay(lists, .1)); say_("  lists a third shorter", *pay(lambda d: lists(d, 20, 7))); say_("  lists a third longer", *pay(lambda d: lists(d, 40, 13))); say_("  not while tech is hot", *pay(lambda d: [] if hot[d] else lists(d)))
say_("  5% extra on Climb's best, as many", *pay(lambda d: [j for j in L(pc, d, 60) if not FAR[d, j]][:len(lists(d))])); say_("  5% extra on Votes' best, as many", *pay(lambda d: [j for j in L(pv, d, 60) if not FAR[d, j]][:len(lists(d))]))
GRO = np.full((N, M), np.nan, np.float32)                      # newest quarter's sales growth, known like the other report numbers
for t, z in rep.groupby("ticker"):
    if t not in at: continue
    js = np.atleast_1d(at[t]); z = z.sort_values("filed").reset_index(drop=True); fc = z["first_close"].fillna("9999").astype(str).values if "first_close" in z else None; r_ = np.searchsorted(DAYS, fc if fc is not None else z.filed.values.astype(str), side="left") + (0 if fc is not None else 1); g_ = z.growth.where(z.growth.abs() < 300)
    for i, a_ in enumerate(r_ + 1):
        e = min(a_ + 200, r_[i + 1] + 1 if i + 1 < len(r_) else N, N)
        if a_ < N: GRO[a_:e, js] = g_[i]
C_ = {"last 6 months": pct(L6, TT), "above its 200 days": pct(TR, TT), "sales growth": pct(GRO[D], TT)}; C_["6 months + growth"] = np.nanmean(np.stack([C_["last 6 months"], C_["sales growth"]]), 0)
def better(k, d): js = lists(d); v = [np.nan_to_num(C_[k][d, j], nan=.5) for j in js]; return [j for j, x in zip(js, v) if x >= np.median(v)]
def worse(k, d): b = set(better(k, d)); return [j for j in lists(d) if j not in b]

# what drives it, and do the waves hold?      plain extras and the 6-month half against the machine without extras, in states known that day
QQ = etf("QQQ", DAYS) if ERA == "old" else etf("XLK", DAYS); lq = np.cumsum(np.log1p(QQ)); bk = lambda x, k: x - np.r_[np.zeros(k), x[:-k]]; sp_ = np.exp(LS); sma = pd.Series(sp_).rolling(200).mean().values
mom = np.r_[np.zeros(A0), np.log(X["climb"]) - np.log(SP)]; vl = pd.read_csv("/tmp/mood/datasets_vix-daily.csv").set_index("DATE").CLOSE.rolling(756, min_periods=250).rank(pct=True); VP = vl.reindex(sorted(set(vl.index) | set(DAYS))).ffill().reindex(DAYS).values
W = {"tech ahead of SPY, 6 months": bk(lq, 126) > bk(LS, 126), "SPY above its 200-day line": sp_ > sma, "climbing stocks led, last 6 months": bk(mom, 126) > 0, "climbing stocks led, last 12 months": bk(mom, 252) > 0, "VIX low": VP < .2, "SPY up from its 12-month low less than 30%": sp_ / pd.Series(sp_).rolling(252, min_periods=60).min().values < 1.3}
b6 = lambda d: better("last 6 months", d)
for nm, get in (("plain", lists), ("6-month half", b6)):
    p = pay(get)[0]; l = np.diff(np.log(p)) - np.diff(np.log(P)); print(nm, "| extras' worth a year:", round(l.mean() * 25200, 1))
    for k, s0 in W.items():
        on = s0[A0:N - 1]; q = pay(lambda d: get(d) if s0[D[d]] else [])[0]; r = res(q, *SP_["ALL"]); r0 = res(p, *SP_["ALL"]); print(f"   {k:44} {on.mean():4.0%} of days | worth a year on {l[on].mean() * 25200:+5.1f} off {l[~on].mean() * 25200:+5.1f} | extras only then: {r[0]:+5.1f} score {r[1]:.1f} worst {r[2]:.0f} (always {r0[0]:+5.1f} {r0[1]:.1f} {r0[2]:.0f}, none {res(P, *SP_['ALL'])[0]:+.1f} {res(P, *SP_['ALL'])[1]:.1f})")
yy = np.array([d[:4] for d in DAYS[A0 + 1:N]]); l = np.diff(np.log(pay(lists)[0])) - np.diff(np.log(P)); lm, lt = np.diff(np.log(X["climb"])) - np.diff(np.log(SP)), np.diff(np.log(cum(QQ))) - np.diff(np.log(SP)); t_ = pd.DataFrame({"y": yy, "extras": l, "climb": lm, "tech": lt}).groupby("y").sum() * 100; print((t_.round(1).T).to_string()); print("yearly correlation of the extras with climbing stocks' lead", round(t_.extras.corr(t_.climb), 2), "with tech's lead", round(t_.extras.corr(t_.tech), 2)); t_.to_pickle(f"/tmp/k8_years_{ERA}.pkl")
