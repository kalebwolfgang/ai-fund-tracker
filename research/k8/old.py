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
g = np.log(q0) - np.log(P); y = np.array([d[:4] for d in DAYS[A0:N]]); print("by year, the extras' part:", {str(a): round((np.exp(g[y == a][-1] - g[max(np.flatnonzero(y == a)[0] - 1, 0)]) - 1) * 100, 1) for a in sorted(set(y))})
rg = np.random.default_rng(1); a_ = [res(pay(lambda d: (lambda Q: [Q[i] for i in rg.permutation(len(Q))[:len(lists(d))]])([j for j in dict.fromkeys(L(pc, d, 30) + L(pv, d, 10) + L(ps, d, 10)) if not FAR[d, j]]))[0], *SP_["ALL"])[0] for _ in range(100)]; b_ = res(q0, *SP_["ALL"])[0]; print("luck, other stocks from its lists: middle", round(np.median(a_), 2), "best 5%", round(np.quantile(a_, .95), 2), "| this one", round(b_, 2), "beats", f"{np.mean(np.array(a_) < b_):.0%}")
who = {}
for f in OFF:
    for i, t in enumerate(when[f]):
        e = when[f][i + 1] if i + 1 < len(when[f]) else N - 1
        for j in lists(atd[t]): who[j] = who.get(j, 0) + (R[t + 1:e + 1, j] - rb[t + 1 - A0:e + 1 - A0]).sum() * 5 / 7
z = pd.Series({str(SYM[j]): v for j, v in who.items()}).sort_values(); print("most won", z.tail(6).round(1).to_dict(), "most lost", z.head(6).round(1).to_dict(), "stocks", len(z)); top3 = set(z.tail(5).index); say_("no extras on its best 5", *pay(lambda d: [j for j in lists(d) if str(SYM[j]) not in top3]))
