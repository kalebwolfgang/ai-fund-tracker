"""BREAK THE VOTES (after fresh_combos.py; plan saved before the run).      python votes_break.py       results: votes_break.csv
VOTES = ten stocks of the 100 biggest tech companies that most of our ten lists hold at once (climb 30, research 30, recipe 10, seven small teams of 10), ties by the recipe's rank, kept while in the best 25, brake by their own heat (25).
 1 the team alone, with and without brake; which stocks, how many votes, how much is the same as the recipe
 2 neighbours: 5... no fewer than 10 (the account needs 10): 15, 20 stocks; each of the ten lists left out in turn; brake at 20 and 30; votes counted by rank instead of yes or no; without its best 5 and 10 stocks; 0.4% a trade
 3 DOES VOTING ITSELF WORK? 60 times ten random lists of the kitchen's 4,095 tech mixes, which had no say: the ten stocks with the most votes against the average of the ten lists. Better score in how many, in each half? HOLDS if in two thirds in both.
 4 random votes: the seven small lists handed to other tech companies, 60 times
 5 each year left out, on the plate
 STACKS: D (votes), D + I (every brake sliding from 15 to 45), and the fair one: what was better in 2012-18 alone goes in (sliding brake, votes, equal risk, small teams with brake)."""
SRC7 = open("fresh_combos.py").read(); i7 = SRC7.index('say("alone: cheap tech"'); exec(SRC7[:i7]); SMB = {k: top(v, 10).astype(float) for k, v in SMALL.items()}; slide = lambda h: np.clip((h - 15) / 30, 0, 1); rows = []; F9 = pickle.load(open("/tmp/fresh.pkl", "rb"))
s = Q9["recipe by script"][0][0]; base = wait(stakes(s), BI, heat(s), .5); LISTS = {"climb": top(Q9["third account"][0][0], 30).astype(float), "research": top(Q9["third account"][1][0], 30).astype(float), "recipe": top(s, 10).astype(float), **{"small " + k: v for k, v in SMB.items()}}
def vs(L, tie=s): v = sum(L); return np.where(TT & (v > 0), v + .5 * c(pct(tie)), np.nan)
def note(n, p): r = row(p); say(n, r); rows.append((n, *r)); return r
plate = lambda v, b=base: together([T_, T_, b, v]); V = vs(LISTS.values()); br = lambda q, lim=25, n=10, keep=25: wait(stakes(q, n, keep), BI, heat(q, n), .5, lim)
print("1"); note("base plate K4", half_ := together([T_, base])); note("votes alone, no brake", stakes(V)); note("votes alone, brake", br(V)); note("recipe alone, brake", base); note("PLATE with votes", plate(br(V))); note("plate, votes in place of the recipe", together([T_, br(V)]))
o = np.argsort(-np.where(np.isfinite(V), V, -9), 1)[:, :10]; rcp = np.argsort(-np.where(np.isfinite(s), s, -9), 1)[:, :10]; print("votes of the ten: usual", np.median(np.floor(np.take_along_axis(V, o, 1)).mean(1)).round(1), "| same as the recipe's ten", np.mean([len(set(a) & set(b)) / 10 for a, b in zip(o, rcp)]).round(2)); g = np.zeros(M)
for i in range(0, len(D) - 7, 7): j = COL[i, o[i]]; g[j] += CL[D[i + 7], j] - CL[D[i], j] - LS[D[i + 7]] + LS[D[i]]
b_ = np.argsort(-g); print("best:", [(meta["SYM"][j], round(float(g[j]) * 10)) for j in b_[:10]], "| worst:", [(meta["SYM"][j], round(float(g[j]) * 10)) for j in b_[-6:]], "| today:", [meta["SYM"][j] for j in COL[-1, o[-1]]])
print("2 on the plate"); [note(f"votes, {n} stocks", plate(br(V, 25, n, int(2.5 * n)))) for n in (15, 20)]; [note("without the list: " + k, plate(br(vs([v for q, v in LISTS.items() if q != k])))) for k in LISTS]; [note(f"brake at {l}", plate(br(V, l))) for l in (20, 30)]; note("votes counted by rank", plate(br(np.where(TT, sum(c(pct(np.where(TT, x, np.nan))) for x in [Q9["third account"][0][0], Q9["third account"][1][0], s, *SMALL.values()]), np.nan)))); [note(f"votes without its best {k} stocks", plate(br(np.where(np.isin(COL, b_[:k]), np.nan, V)))) for k in (5, 10)]
print("3"); ok = pd.read_csv("kitchen_tech.csv"); ok = ok[ok.parts >= 2].reset_index(drop=True); a = []; mem = {}
for q in range(60):
    ms = ok.mix.sample(10, random_state=100 + q).tolist()
    for m in ms:
        if m not in mem: z = dish("tech", m.split(" + "), RD); mem[m] = (top(z, 10), stakes(z), pct(z).astype(np.float32))
    v = vs([mem[m][0].astype(float) for m in ms], np.mean([c(mem[m][2]) for m in ms], 0)); p, e = stakes(v), together([mem[m][1] for m in ms]); a.append(g6(p) + [w12(p)] + g6(e) + [w12(e)] + [grade(p, "2019-01-01", "2026-06-01")[1], grade(e, "2019-01-01", "2026-06-01")[1]])
a = np.array(a); print("voting beats holding all ten lists: score 2012-18", f"{np.mean(a[:, 1] > a[:, 8]):.0%}", "2019-26", f"{np.mean(a[:, 3] > a[:, 10]):.0%}", "to May 2026", f"{np.mean(a[:, 14] > a[:, 15]):.0%}", "| points", f"{np.mean(a[:, 0] > a[:, 7]):.0%}", f"{np.mean(a[:, 2] > a[:, 9]):.0%}", "| middle voting", np.median(a[:, :7], 0).round(1), "ten lists", np.median(a[:, 7:14], 0).round(1))
print("4"); a = []; js = np.unique(cj[TT])
for q in range(60):
    g_ = np.random.default_rng(q); L = [LISTS["climb"], LISTS["research"], LISTS["recipe"]]
    for k in SMB: z = np.full((len(D), M), np.nan, np.float32); ii, kk = np.nonzero(ON); z[ii, cj[ii, kk]] = SMALL[k][ii, kk]; to = np.arange(M); to[js] = g_.permutation(js); L.append(top(np.where(TT, np.take_along_axis(z[:, to], cj, 1), np.nan), 10).astype(float))
    a.append(row(plate(br(vs(L)))))
a = np.array(a); r = row(plate(br(V))); print("small lists of other companies, plate: middle", np.median(a[:, [0, 1, 4, 5, 8, 9, 10]], 0).round(1), "| ours beats", [f"{np.mean(a[:, i] < r[i]):.0%}" for i in (0, 1, 4, 5, 8, 9, 10)])
print("5 one year left out, score with and without votes:"); DT = DATES[A0:]; Y_ = np.array([d[:4] for d in DT]); P1 = plate(br(V)); lq = lambda p: np.diff(np.log(p) - np.log(SP)); sc = lambda p, k: (lambda d: (lambda z: z.mean() * 4 / (z.std() * 2) * (len(d) / 252) ** .5)(d[:len(d) // 63 * 63].reshape(-1, 63).sum(1)))(lq(p)[k[1:]]); print({y: (round(float(sc(P1, Y_ != y)), 1), round(float(sc(half_, Y_ != y)), 1)) for y in sorted(set(Y_))}); print("each year against SPY:", {y: round(float((P1[j] / P1[i] - SP[j] / SP[i]) * 100)) for y in sorted(set(Y_)) for i, j in [(max(np.flatnonzero(Y_ == y)[0] - 1, 0), np.flatnonzero(Y_ == y)[-1])]})
print("STACKS")
for nm in ("recipe by script", "recipe"):
    s = Q9[nm][0][0]; LISTS["recipe"] = top(s, 10).astype(float); V = vs(LISTS.values(), s); b1 = wait(stakes(s), BI, heat(s), .5); bI = wait2(stakes(s), BI, slide(heat(s))); vI = wait2(stakes(V), BI, slide(heat(V))); note(nm + ": D votes", plate(br(V), b1)); note(nm + ": D + I", plate(vI, bI)); note(nm + ": D + I + 15% always banks, industry", together([plate(vI, bI), BI], share=lambda t: np.array([.85, .15]))); jI = together([wait2(stakes(v), BI, slide(heat(v))) for v in SMALL.values()]); note(nm + ": FAIR stack (D, I, E, J)", risk([T_, bI, vI, jI, Z9["area finance"], Z9["area industry"]])); note(nm + ": D + I + J", together([T_, T_, T_, bI, vI, jI]))
pd.DataFrame(rows, columns=["what"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall"]).round(2).to_csv("votes_break.csv", index=False)
