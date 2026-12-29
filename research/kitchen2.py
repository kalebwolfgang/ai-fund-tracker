"""THE KITCHEN, part 2 (Dec 29, 2026, written AFTER the searches of kitchen.py, before this run): many cooks instead of one.      python kitchen2.py      results: kitchen_cooks.csv
Picking the single best mix was worth little (kitchen.py judge). The worst year can only shrink if things that fail at different times stand side by side. So:
 A COOKS: the best 50 mixes of one half, all held side by side (a fiftieth each), judged on the OTHER half. The same with 50 random mixes, 20 times. For tech, for big, and tech + big half and half.
 B STATIONS: one small team per ingredient that lifted both halves (tech: 7 teams of 10 stocks, big: 8 teams of 30), side by side.
 C CEILING, pure hindsight: the best 50 by the lower half score, side by side. Shows what is possible at all with these ingredients.
 D VALVES of kitchen.py (none, swing 8%, own trend, both) on: third account, Kaleb's recipe, half and half, the cooks (each half run by the cooks chosen on the other half), the stations, and mixes of these: third + cooks, third + Kaleb's + stations tech + stations big, everything.
 E what the dream asks: score, points and worst 12 months hang together; from the real accounts here, how often do +10 and -5 go together?"""
import sys
sys.argv = [sys.argv[0], "none"]; K9 = open("kitchen.py").read(); exec(K9[:K9.index('if STEP_ == "valves":')]); exec("def valve" + K9[K9.index("    def valve(") + 13:K9.index("    T_, K_ = go2()")].replace("\n    ", "\n"))
RD = {k: ready(k) for k in KIT}; O_ = {k: pd.read_csv(f"kitchen_{k}.csv") for k in KIT}; memo = {}
def one(k, m):
    if (k, m) not in memo: memo[k, m] = cook(k, dish(k, m.split(" + "), RD[k]))
    return memo[k, m]
side = lambda k, ms: together([one(k, m) for m in ms]); COOK = {}
for k in KIT:
    o = O_[k]; a, b = o.sort_values("old_score", ascending=False).mix.head(50), o.sort_values("new_score", ascending=False).mix.head(50); COOK[k] = (side(k, a), side(k, b)); r = np.array([g6(side(k, o.mix.sample(50, random_state=s))) for s in range(20)]); print(f"A {k}: cooks chosen on 2012-18, later {g6(COOK[k][0])[2]:+.1f} (score {g6(COOK[k][0])[3]:.1f}) | chosen on 2019-26, before {g6(COOK[k][1])[0]:+.1f} ({g6(COOK[k][1])[1]:.1f}) | 50 random mixes: {np.median(r[:, 0]):+.1f} ({np.median(r[:, 1]):.1f}) and {np.median(r[:, 2]):+.1f} ({np.median(r[:, 3]):.1f})")
def sew(p, q):
    """2012-18 from the cooks chosen on 2019-26, then the cooks chosen on 2012-18: nobody is judged on his own years."""
    i = day("2019-01-01") - 1 - A0; return np.r_[q[:i + 1], q[i] * p[i + 1:] / p[i]]
FAIR = {k: sew(*COOK[k]) for k in KIT}; good = {"tech": "trend climb speeding profit research news talk".split(), "big": "trend climb speeding profit research funds news talk".split()}; STN = {k: side(k, good[k]) for k in KIT}; CEIL = {k: side(k, O_[k].assign(lo=O_[k][["old_score", "new_score"]].min(axis=1)).sort_values("lo", ascending=False).mix.head(50)) for k in KIT}
T_, K_ = go2()["T"], ten(rec()); DI = {"third account": T_, "Kaleb's recipe": K_, "third + Kaleb's": together([T_, K_]), "cooks tech": FAIR["tech"], "cooks big": FAIR["big"], "stations tech": STN["tech"], "stations big": STN["big"], "third + cooks tech": together([T_, FAIR["tech"]]), "third + Kaleb's + cooks tech": together([T_, K_, FAIR["tech"]]), "third + Kaleb's + stations tech": together([T_, K_, STN["tech"]]), "third + Kaleb's + both stations": together([T_, K_, STN["tech"], STN["big"]]), "HINDSIGHT best 50 tech": CEIL["tech"], "HINDSIGHT best 50 big": CEIL["big"], "HINDSIGHT third + best 50 tech": together([T_, CEIL["tech"]])}
for n, p in DI.items(): tell(n[:31], {"none      ": p, "swing 8%  ": valve(p, .08), "own trend ": valve(p, None, True), "both      ": valve(p, .08, True)})
q_ = lambda p: np.diff(np.log(p) - np.log(SP))[:len(p) // 63 * 63 - 63].reshape(-1, 63).sum(1); print("alike by quarter:\n", pd.DataFrame({k: q_(DI[k]) for k in ("third account", "Kaleb's recipe", "cooks tech", "cooks big", "stations tech", "stations big")}).corr().round(2).to_string())
z = pd.concat([O_["tech"], O_["big"]]); u = z[z["all"].between(9, 11)]; print("E mixes with +9 to +11 a year:", len(u), "| their usual worst", round(u.worst12.median()), "best", round(u.worst12.max(), 1), "| usual score", round(u.all_score.median(), 1)); s_ = np.random.default_rng(1)
for sc_ in (3.5, 4.5, 5.5, 7): te_ = 10 / (sc_ / len(SP) ** .5 * 252 ** .5); x = s_.normal(10 / 252, te_ / 252 ** .5, (2000, len(SP))).cumsum(1); print(f"   +10 a year with score {sc_}: a normal worst 12 months would be {np.median((x[:, 252:] - x[:, :-252]).min(1)):+.0f}")
pd.DataFrame(ROWS, columns=["dish", "valve", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv("kitchen_cooks.csv", index=False)
