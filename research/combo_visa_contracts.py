"""After the attacks (Dec 29, 2026): the visa + contract list (B of break_combos.py) next to the third account (T), looked at after seeing the results, so not a planned test.      python combo_visa_contracts.py
The report mix as a helper has a flaw: only 96 tech companies were read, the biggest of 16 years, all good in hindsight. A push lets more of THEM in. The clean way here: the places the read companies have in the list stay the same, the reports only decide WHICH of them gets which place."""
src = open("break_combos.py").read(); exec(src[:src.index('q = {k: [] for k in "VACB"}')])
two = np.where(ON, (c(BL["visas"]) + c(BL["contracts"])) / 2, np.nan); h = lambda x: np.where(KEEP, pct(x) + .25 * Hn, np.nan)


def clean(s, rep):
    """Swap places among the read companies only, by score with the reports in it."""
    out = s.copy()
    for i in range(len(D)):
        z = np.flatnonzero(READ[i] & np.isfinite(s[i])); w = s[i, z] + .25 * rep[i, z]; out[i, z[np.argsort(-w, kind="stable")]] = np.sort(s[i, z])[::-1]
    return out


B0 = h(two); BC = clean(B0, HR); T_, V__ = base_["T"], base_["V"]; run = lambda x, **k: team(x, **k)
tell("clean", {"visas+contracts, no reports": run(B0), "visas+contracts, clean reports": run(BC), "third + it, no reports": together([T_, run(B0)]), "third + it, clean reports": together([T_, run(BC)]), "third + it, as found": together([T_, base_["B"]]), "climb+research, clean reports": together([team(clean(h(S), HR)), team(clean(h(RS), HR))])})
rn = []
for s in range(100):
    js = np.flatnonzero(np.isin(np.arange(M), cj[READ])); to = np.arange(M); to[js] = np.random.default_rng(s).permutation(js); z = np.full((len(D), M), np.nan, np.float32); ii, kk = np.nonzero(READ); z[ii, cj[ii, kk]] = HR[ii, kk]; rn.append(g6(run(clean(B0, c(np.take_along_axis(z[:, to], cj, 1))))))
rn = np.array(rn); g = g6(run(BC)); print("reports of another read company, clean way: middle", line(np.median(rn, 0)), "| the real ones beat", [f"{np.mean(rn[:, k] < g[k]):.0%}" for k in range(6)])
sm = [together([T_, team(h(np.where(ON, np.mean([np.where(np.isfinite(BL[b]), np.random.default_rng(100 * i + k).random(M)[cj], .5) for k, b in enumerate(("visas", "contracts"))], 0), np.nan)))]) for i in range(200)]; sm = np.array([g6(p) for p in sm]); g = g6(together([T_, run(B0)])); print("third + made-up numbers for the same companies, no reports: middle", line(np.median(sm, 0)), "| the real one beats", [f"{np.mean(sm[:, k] < g[k]):.0%}" for k in range(6)])


def half(ban=None, **k):
    m = lambda x: np.where(ban, np.nan, x) if ban is not None else x; a = [team(h(m(S)), **k), team(h(m(RS)), **k)]; b = team(clean(h(m(two)), HR), **k); return together([together(a), b])


g_ = np.zeros(M)
for s, w in ((h(S), .5), (h(RS), .5), (BC, 1.)):
    o = np.argsort(-np.where(np.isfinite(s), s, -9), 1)[:, :30]
    for i in range(0, len(D) - 7, 7): j = COL[i, o[i]]; e = D[min(i + 7, len(D) - 1)]; g_[j] += w * np.log(np.prod(1 + R[D[i] + 1:e + 1, j], 0) / np.prod(1 + SPY[D[i] + 1:e + 1]))
st = np.argsort(-g_); print("best stocks of the half and half:", [meta["SYM"][j] for j in st[:10]])
tell("half and half, clean", {"as is": half(), "without best 5": half(np.isin(COL, st[:5])), "without best 10": half(np.isin(COL, st[:10])), "without tech": half(te), "0.4% a trade": half(cost=.004), "without the 20 biggest": half(big <= 20)})
p = half(); yr = {y: round(((p[min(day(f"{y + 1}-01-01") - 1 - A0, len(p) - 1)] / p[max(day(f"{y}-01-01") - 1 - A0, 0)]) - (SP[min(day(f"{y + 1}-01-01") - 1 - A0, len(p) - 1)] / SP[max(day(f"{y}-01-01") - 1 - A0, 0)])) * 100, 1) for y in range(2012, 2027)}; print({k: float(v) for k, v in yr.items()}); pd.DataFrame(ROWS, columns=["test", "account", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv("combo_visa_contracts.csv", index=False)
