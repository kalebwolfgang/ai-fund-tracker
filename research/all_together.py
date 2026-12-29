"""All the ideas in ONE strategy: which ones add up? (Kaleb, Dec 28, 2026, 9:40pm). SAVED TO GITHUB BEFORE ANY RUN.      python all_together.py       results: all_together.csv, all_together_parts.csv
EVERY MIX of these blocks, 208 in all. The heart is always the two-team combo (climb + research, half each, 1,000 biggest).
  helpers      none | news | managers | both
  winner       what the combo itself does about the industry that led over the last 12 months: nothing | a push (its stocks count 0.1 higher in the ranking) while it has led 1 to 3 quarters | the pull-back (from the 4th quarter in a row at most 10 of a team's 30 stocks from it) | push and pull-back
  split        how much of the money follows SPY's split: 0 | a quarter | half | all. The rest is the combo, free to own what it likes
  split picks  inside each industry: the combo's two teams | "what works where" (tech: climb + research, elsewhere: research + buybacks)
  split bet    on the split part: none | 2x on the 12-month winner, back to 1x after 4 quarters in a row
WHAT COUNTS. (1) WHAT EACH BLOCK ADDS: average change in points and in score when it is switched on, everything else equal, in 2012-18 and in 2019-26 apart. A block is kept only if it lifts the score in both. (2) The best mix of 2012-18 judged on 2019-26 and the other way round, next to the plain combo and the third account's rules.
(3) THE RECIPE = all kept blocks together. Then: the same recipe with a random industry as "winner", 100 times, and with 0.4% a trade.
The winner is worked out every 63 trading days, average of three start months. Money split again every 63 days."""
import contextlib
import io
import os
import sys
import itertools
HERE0 = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
with contextlib.redirect_stdout(io.StringIO()):
    src = open(os.path.join(HERE0, "winner_bet_etfs.py")).read(); exec(src[:src.index('for nm, H in (("ETFs"')])
bb = X["buybacks against price"]; HELP = {"none": lambda x: x, "news": lambda x: pct(x) + .25 * Hn, "managers": lambda x: np.where(k20, x, np.nan), "both": lambda x: np.where(k20, pct(x) + .25 * Hn, np.nan)}
SECN = np.array([E_.index(e) for e in SEC])[cj]; Di = np.clip(D - A0, 0, N - A0 - 2)


def flags(off, rnd=None):
    """For every deciding day: the leading industry and how many quarters in a row it has led."""
    _, log = bets(252, 2., None, 1., 0, off); w, s = np.full(N - A0 - 1, -1), np.zeros(N - A0 - 1, int); last, k = None, 0
    for q, i in enumerate(range(off, N - A0 - 1, 63)):
        e, n = E_.index(log[q][1]), log[q][2]
        if rnd is not None:
            e = int(rnd.integers(0, len(E_)));  k = k + 1 if e == last else 1; last = e; n = log[q][2]
        w[i:i + 63], s[i:i + 63] = e, n
    return w[Di], s[Di]


def free(helper, winner, fl, **k):
    """The combo, free to own what it likes."""
    w, s = fl; mine = SECN == w[:, None]; ps = []
    for z in (S, RS):
        x = pct(HELP[helper](z))
        if winner in ("push", "both"):
            x = np.where(mine & ((s >= 1) & (s < 4))[:, None], x + .1, x)
        if winner in ("pull", "both"):
            r = pd.DataFrame(np.where(mine, -x, np.nan)).rank(axis=1, method="first").values; x = np.where((s >= 4)[:, None] & mine & (r > 10), np.nan, x)
        ps.append(team(x, **k))
    return together(ps)


def split_part(helper, picks, bet, fl=None, **k):
    f = HELP[helper]; H = []
    for e in E_:
        a, b = ((30, 90) if e == "XLK" else (10, 30)); two = (S, RS) if e == "XLK" or picks == "combo" else (RS, bb); H.append(together([in_sector(f(z), e, a, b, **k) for z in two]))
    if bet == "none":
        return mean(H, W_)
    out_ = []
    for o in (0, 21, 42):
        g = bets(252, 2., 4, 1., 0, o)[0]
        if fl is not None:
            g = fl[o]
        out_.append(mean(H, g))
    return together(out_)


FL = {o: flags(o) for o in (0, 21, 42)}; three = lambda h, w: free(h, w, FL[0]) if w == "nothing" else together([free(h, w, FL[o]) for o in (0, 21, 42)])
FREE = {(h, w): three(h, w) for h in HELP for w in ("nothing", "push", "pull", "both")}; SPL = {(h, p, b): split_part(h, p, b) for h in HELP for p in ("combo", "what works where") for b in ("none", "winner")}


def blend(a, b, x):
    return a if x == 0 else b if x == 1 else together([a, b], share=lambda t: np.array([1 - x, x]))


rows = []
for (h, w), a in FREE.items():
    for x in (0, .25, .5, 1.):
        for p, b in (((None, None),) if x == 0 else itertools.product(("combo", "what works where"), ("none", "winner"))):
            if x == 1 and w != "nothing":
                continue
            q = blend(a, SPL.get((h, p, b)), x); g = g6(q, SP); rows.append((h, w, x, p or "-", b or "-", *g, won(q), worst(q)))
o = pd.DataFrame(rows, columns=["helpers", "winner", "split", "split_picks", "split_bet", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]); o.round(2).to_csv(os.path.join(HERE_, "all_together.csv"), index=False); print(len(o), "mixes")
# 1 what each block adds
def adds(col, on, off, d):
    keys = [c for c in ("helpers", "winner", "split", "split_picks", "split_bet") if c != col]; m = d[d[col] == on].merge(d[d[col] == off], on=keys, suffixes=("", "_0")); return len(m), *[(m[k] - m[k + "_0"]).mean() for k in ("old", "old_score", "new", "new_score", "worst12")]
parts = [(c, a, b, *adds(c, a, b, o if c != "split_bet" and c != "split_picks" else o[o.split > 0])) for c, a, b in (("helpers", "news", "none"), ("helpers", "managers", "none"), ("helpers", "both", "none"), ("winner", "push", "nothing"), ("winner", "pull", "nothing"), ("winner", "both", "nothing"), ("split_picks", "what works where", "combo"), ("split_bet", "winner", "none"))]
for x in (.25, .5, 1.):                                                          # the split has no "everything else equal" for its own picks: against no split, best picks on
    d = o[(o.split == x) & (o.split_picks == "what works where") & (o.split_bet == "winner")].merge(o[o.split == 0], on=["helpers", "winner"], suffixes=("", "_0")); parts.append(("split", x, 0, len(d), *[(d[k] - d[k + "_0"]).mean() for k in ("old", "old_score", "new", "new_score", "worst12")]))
P_ = pd.DataFrame(parts, columns=["block", "on", "against", "pairs", "points_old", "score_old", "points_new", "score_new", "worst12"]).round(2); P_.to_csv(os.path.join(HERE_, "all_together_parts.csv"), index=False); print(P_.to_string(index=False))
# 2
sh_ = lambda r: f"{r.helpers}, {r.winner}, split {r.split}, {r.split_picks}, {r.split_bet}: 2012-18 {r.old:+.1f} ({r.old_score:.1f}) | 2019-26 {r.new:+.1f} ({r.new_score:.1f}) | all {r['all']:+.1f} ({r.all_score:.1f}) | won {r.won} | worst {r.worst12:+.0f}"
print("best of 2012-18 :", sh_(o.loc[o.old_score.idxmax()]), "| rank of 208 in 2019-26:", int((o.new_score > o.loc[o.old_score.idxmax()].new_score).sum()) + 1); print("best of 2019-26 :", sh_(o.loc[o.new_score.idxmax()]), "| rank in 2012-18:", int((o.old_score > o.loc[o.new_score.idxmax()].old_score).sum()) + 1); print("both halves agree on the order of the mixes:", round(o.old_score.corr(o.new_score, method="spearman"), 2))
print("the plain combo :", sh_(o.iloc[0])); print("third account   :", sh_(o[(o.helpers == "both") & (o.winner == "nothing") & (o.split == 0)].iloc[0])); print("top 12 over all years:")
for _, r in o.sort_values("all_score", ascending=False).head(12).iterrows():
    print("  ", sh_(r))
print("calmest with +5 or more:"); [print("  ", sh_(r)) for _, r in o[o["all"] >= 5].sort_values("worst12", ascending=False).head(5).iterrows()]
