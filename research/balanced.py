"""Second go at not being a tech bet (Dec 28, 2026). SAVED TO GITHUB BEFORE ANY RUN.      python balanced.py      results: balanced.csv
non_tech.py: nothing outside tech beat SPY in both halves, and even random non-tech stocks trail SPY by 2 to 5 a year, because SPY itself is a third tech. So the fair question is not "no tech" but "no MORE tech than SPY".
 1 IS THE COMBO A TECH BET OR GOOD PICKING? Every pick swapped for a random company of the same industry (13 groups, tech is one) and size (thirds inside the industry), 200 times. The part the swaps earn is the industries; what is left is picking.
 2 BALANCED TEAMS. 30 stocks spread over the 13 industries like the money in the 1,000 biggest is (the k-th best of an industry comes up at (k - 1/2) / its share). The same 28 numbers as in non_tech.py, one direction each, ranked inside the industry, and the climb and research of the combo.
   Choose on 2012-18, judge on 2019-26, and the other way round, against 200 random balanced teams. FIND = beats SPY in both halves and 95 of 100 random ones in both. As third team: lifts the combo's score in both halves by more than 95 of 100 random ones do.
 3 BALANCED COMBO: climb and research both balanced; with the managers rule too."""
import io
import contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from non_tech import *

IA = np.where(ON, np.where(np.isin(SIC[cj], (35, 36, 73)), 12, G2[np.minimum(SIC, 99)][cj]), -1); VV = np.where(ON, np.maximum(np.nan_to_num(np.load(BOX_ + "value.npy", mmap_mode="r")[D[:, None], cj]), 0), 0)
SH = np.stack([np.where(IA == g, VV, 0).sum(1) for g in range(13)], 1); SH = SH / SH.sum(1, keepdims=True); print("tech share of the money", SH[[0, len(D) // 2, -1], 12].round(2))


def balanced(x, ban=None):
    out = np.full(x.shape, np.nan)
    for g in range(13):
        k = pd.DataFrame(np.where((IA == g) & (ban if ban is not None else ON), -x, np.nan)).rank(axis=1, method="first").values; out = np.where(np.isfinite(k), -(k - .5) / np.maximum(SH[:, [g]], 1e-6), out)
    return out


third_ = np.zeros(COL.shape, int)
for g in range(13):
    r = pd.DataFrame(np.where(IA == g, VV, np.nan)).rank(axis=1, pct=True).values; third_ = np.where(IA == g, g * 10 + np.minimum((np.nan_to_num(r) * 3).astype(int), 2), third_)
A14 = (("2012-01-03", "2019-01-01"), ("2019-01-01", "2027-01-01"), ("2012-01-03", "2027-01-01")); g6 = lambda p: [v for a, b in A14 for v in grade(p, a, b)]
sw = []
for sd in range(200):                                                                                          # the same swap all along as long as a company stays in its group
    key = np.random.default_rng(sd).random(M); s2, r2 = np.full(S.shape, np.nan, np.float32), np.full(S.shape, np.nan, np.float32)
    for i in range(len(D)):
        g = np.where(ON[i])[0]; a = g[np.lexsort((COL[i, g], third_[i, g]))]; b = g[np.lexsort((key[COL[i, g]], third_[i, g]))]; s2[i, a], r2[i, a] = S[i, b], RS[i, b]
    a, b = team(s2), team(r2); sw.append(g6(a) + g6(b) + g6(together([a, b])))
sw = np.array(sw); re_ = g6(ST) + g6(RT) + g6(BASE)
for i, n in enumerate(("climb", "research", "TWO TEAMS")):
    print(f"1 {n}: " + " | ".join(f"{y} real {re_[6 * i + 2 * j]:+.1f}, same industry and size {np.median(sw[:, 6 * i + 2 * j]):+.1f} (best 5% {np.quantile(sw[:, 6 * i + 2 * j], .95):+.1f}), beats {np.mean(sw[:, 6 * i + 2 * j] < re_[6 * i + 2 * j]):.0%}" for j, y in enumerate(("2012-18", "2019-26", "all"))))
aw = c(full("managers", "average weight")); X = {"research": RS, **{k: v for k, v in N_.items()}}; B_ = {k: team(balanced(x)) for k, x in X.items()}
RB = [team(balanced(np.where(ON, np.random.default_rng(i).random(M)[cj], np.nan))) for i in range(200)]; rb = np.array([g4(p) for p in RB]); r3 = np.array([g4(together([ST, RT, p])) for p in RB])
print(f"2 random balanced teams: 2012-18 {np.median(rb[:, 0]):+.1f} (best 5% {np.quantile(rb[:, 0], .95):+.1f}) | 2019-26 {np.median(rb[:, 2]):+.1f} ({np.quantile(rb[:, 2], .95):+.1f}) | third team score {np.median(r3[:, 1]):.1f} / {np.median(r3[:, 3]):.1f}; combo {base[1]:.1f} / {base[3]:.1f}"); out = []
for k, p in B_.items():
    g, t = g4(p), g4(together([ST, RT, p])); out.append((k, *g, (rb[:, 0] < g[0]).mean() * 100, (rb[:, 2] < g[2]).mean() * 100, t[1], t[3], (r3[:, 1] < t[1]).mean() * 100, (r3[:, 3] < t[3]).mean() * 100, link(p, ST), link(p, RT)))
o = pd.DataFrame(out, columns=["number", "old", "old_score", "new", "new_score", "old_beats_random", "new_beats_random", "third_old_score", "third_new_score", "third_old_beats", "third_new_beats", "like_climb", "like_research"]).round(2); o.to_csv(os.path.join(HERE_, "balanced.csv"), index=False); print(o.sort_values("old_score", ascending=False).to_string(index=False))
worst = lambda p: (lambda l: (l[252:] - l[:-252]).min() * 100)(np.log(p) - np.log(SP)); k20 = ON & (aw > .2)
for n, p in (("the combo", BASE), ("balanced climb + research", together([B_["the climb (as in the combo)"], B_["research"]])), ("the same with the managers rule", together([team(balanced(z, k20)) for z in (S, RS)])), ("combo with managers rule", together([team(np.where(k20, z, np.nan)) for z in (S, RS)]))):
    print("3", n, [round(float(v), 1) for v in g6(p)], "worst 12 months", round(worst(p)))
