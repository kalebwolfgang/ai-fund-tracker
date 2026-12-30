"""Doubling down like in blackjack: more money on a stock when more of K7's lists agree on it (Kaleb, Dec 30, 2026, 11:06am; his question of 10:50am, all_three.py, showed that stocks on 1, 2, 3 lists beat SPY by 7, 16, 30 points in 12 months).      python double_down.py      after k7_today.py; results: double_down.csv
WRITTEN AND SAVED TO GITHUB BEFORE THE FIRST RUN.
HOW. K7 stays as it is. On top a stock gets an EXTRA stake when enough lists have it among their best (30 of Climb, 30 of Research, 10 of Recipe, 10 of Votes) on a check day (every 21 trading days, seven start days, next close). The money for it is taken evenly out of everything else, nothing is borrowed. A stock on three lists has about 3 to 6% in K7 already, so 5% more is about a double. No extra on a stock that ran too far. 0.15% on every trade of it.
60 VERSIONS: which lists count (Climb, Research, Votes: on 2 or more, on all 3; all four lists: on 2, 3 or 4) x extra stake 2.5, 5 or 10% each, 40% of the money in all at most, most lists first, then best place in Votes x with or without the brake (no extras while the tech tens ran more than 25 ahead of SPY) x
  "standing"  the extra stays as long as enough lists have it
  "new card"  blackjack's way: only when it is on MORE lists than at the check before; the extra then stays for three checks (63 trading days).
IT PASSES ONLY IF it is ahead of K7 in 2012-18 AND 2019-26, its score isn't lower than K7's in either half, its worst 12 months aren't more than 2 points worse, AND it beats 95 of 100 draws of the same number of extras on other stocks K7 has on its lists that day (is it the agreement, or just more money in fewer stocks?). Second luck test: only among the tech lists' stocks (is it just more tech?).
With 60 versions 2 or 3 pass one such luck test by chance, so its neighbors have to work too. And without its best two stocks."""
"""RESULT (Dec 30, 2026, 11:15am). 1 of 60 passes everything (all four lists, on 3 or more, 2.5% extra: 28.9% a year against 28.0%), but the pattern is clear: ALL 15 "standing" versions without the brake lead K7 overall, more the bigger the extra. It is a dial: more return at the same score (5.0 to 5.3), with longer stretches behind SPY.
"New card" (only when a stock just joined another list) does NOT help. The brake takes the gain away again. Looked at closer afterwards: Climb/Research/Votes on 2 or more, 5% extra: 30.9% a year, $10,000 becomes $550,000 against $394,000, worst loss of money -31% (K7 -31%), worst 12 months -25% (K7 -22%), 14 behind SPY at worst (K7 9), t against K7 1.95.
Beats 100 of 100 luck draws, also among tech stocks only: it is the agreement. But NVIDIA and Micron bring most of it: without those two it is +0.7 a year instead of +2.9. NOT A K8 BY THE RULE WRITTEN ABOVE. (Corrected 12:25pm: this text compared with K7 without its rule that winners may grow. Against the real K7, 29.0% a year, the plain version makes 31.6%, and again 1 of 60 passes; double_down.csv has the right numbers.) Best next step: let it run on pretend money next to K7."""
SRCF = open("k7_today.py").read(); exec(SRCF[:SRCF.index("K6_, K7_ = k6h(False)[0]")])
import collections, itertools
r_of = lambda p: np.r_[0, p[1:] / p[:-1] - 1]; K7R = r_of(k6h(True, **K_)[0]); nD_ = len(D); LISTS = {"Climb": (order(C1[0]), 30), "Research": (order(C2[0]), 30), "Recipe": (order(s), 10), "Votes": (order(sv), 10)}
BEST = {k: [[int(j) for j in p[d][:n] if j >= 0] for d in range(nD_)] for k, (p, n) in LISTS.items()}; RV = [{int(j): i for i, j in enumerate(LISTS["Votes"][0][d]) if j >= 0} for d in range(nD_)]
SETS = {"C+R+V": ("Climb", "Research", "Votes"), "all four": tuple(LISTS)}; COUNT = {n: [collections.Counter(j for k in ks for j in BEST[k][d]) for d in range(nD_)] for n, ks in SETS.items()}
CHECK = {f: [t for t in range(A0, N - 1) if ROW[f][t] >= 0] for f in OFF}; HOTD = np.maximum(h_, hv_) > 25


def extras(which, k, z, brake, how, skip=()):
    """For each start day: [(check day, last day, [stocks])]"""
    out = {}
    for f in OFF:
        plan, old, live = [], {}, []
        for i, t in enumerate(CHECK[f]):
            d = ROW[f][t]; c = COUNT[which][d]; ok = sorted((j for j, v in c.items() if v >= k and not FAR[d, j] and j not in skip), key=lambda j: (-c[j], RV[d].get(j, 999)))
            if how == "new card":
                live = [(j, n - 1) for j, n in live if n > 1]; has = {j for j, _ in live}; live += [(j, 3) for j in ok if j not in has and c[j] > old.get(j, 0) and i > 0]; ok = [j for j, _ in live]
            old = c; ok = [] if brake and HOTD[d] else ok[:int(.4 / z + 1e-9)]
            plan.append((t, CHECK[f][i + 1] if i + 1 < len(CHECK[f]) else N - 1, ok))
        out[f] = plan
    return out


def money(plans, z):
    w, x, c = np.zeros(N), np.zeros(N), np.zeros(N)
    for f, plan in plans.items():
        was = set()
        for t, e, js in plan:
            if js: w[t + 1:e + 1] += z * len(js); x[t + 1:e + 1] += z * R[t + 1:e + 1][:, js].sum(1)
            c[t + 1] += .003 * z * len(was ^ set(js)); was = set(js)          # bought here and sold there
    k = len(plans); return np.cumprod(1 + ((1 - w[A0:] / k) * K7R + (x - c)[A0:] / k)), w[A0:].mean() / k


def chance(plans, z, pool, n=100, seed=5):
    rg, L = np.random.default_rng(seed), []
    for _ in range(n):
        q = {}
        for f, plan in plans.items():
            new = []
            for t, e, js in plan:
                P = [j for j in dict.fromkeys(j for k in pool for j in BEST[k][ROW[f][t]]) if not FAR[ROW[f][t], j]]; new.append((t, e, [P[i] for i in rg.permutation(len(P))[:len(js)]]))
            q[f] = new
        L.append(row(money(q, z)[0])[8])
    return np.array(L)


if __name__ == "__main__":
    b = row(k6h(True, **K_)[0])[:12]; print("K7", np.round(b, 2)); rows = []
    for (which, k), z, brake, how in itertools.product((("C+R+V", 2), ("C+R+V", 3), ("all four", 2), ("all four", 3), ("all four", 4)), (.025, .05, .1), (False, True), ("standing", "new card")):
        P = extras(which, k, z, brake, how); p, w = money(P, z); r = row(p)[:12]; n = f"{which} {k}+, {z:.1%}, {how}{', brake' if brake else ''}"
        good = r[0] > b[0] and r[4] > b[4] and r[1] >= b[1] and r[5] >= b[5] and r[10] > b[10] - 2
        rows.append(dict(what=n, lists=which, k=k, z=z, brake=brake, how=how, extra_money=round(w * 100, 1), **{f"{a} {h}": round(float(v), 2) for (h, a), v in zip(itertools.product(("2012-18", "2019-26", "all"), ("lead", "score", "worst year", "fall")), r)}, first_test=good))
    o = pd.DataFrame(rows); print(o.drop(columns=["lists", "k", "z", "brake", "how"]).to_string()); print("better in both halves:", int(((o["lead 2012-18"] > b[0]) & (o["lead 2019-26"] > b[4])).sum()), "of", len(o), "| pass the first test:", int(o.first_test.sum()))
    ask = o[o.first_test].index.tolist() or o.sort_values("lead all").index[-3:].tolist(); o["beats_chance"], o["beats_chance_tech"] = np.nan, np.nan
    for i in ask:
        v = o.loc[i]; P = extras(v.lists, v.k, v.z, v.brake, v.how); a, t = chance(P, v.z, tuple(LISTS)), chance(P, v.z, ("Recipe", "Votes")); o.loc[i, ["beats_chance", "beats_chance_tech"]] = (a < v["lead all"]).mean() * 100, (t < v["lead all"]).mean() * 100
        who = collections.Counter(); [who.update({j: float(R[t0 + 1:e + 1, j].sum())}) for pl in P.values() for t0, e, js in pl for j in js]; top = [j for j, _ in who.most_common(2)]; r = row(money(extras(v.lists, v.k, v.z, v.brake, v.how, skip=set(top)), v.z)[0])
        print(v.what, "| lead", v["lead all"], "| beats chance", o.loc[i, "beats_chance"], "tech only", o.loc[i, "beats_chance_tech"], "| without", [str(SY[j]) for j in top], "lead", round(float(r[0]), 1), round(float(r[4]), 1), round(float(r[8]), 1), "score", round(float(r[9]), 2), flush=True)
    o.to_csv("double_down.csv", index=False)
