"""TWO SCORES, follow-up written after two_scores.py (Dec 29, 2026), five looks and no more; saved before the run.      python two_scores_more.py       results: two_scores_more.csv
 1 CLUSTER: a signal of two_scores.py counts as a cluster when at least 2 of the company's 8 neighbors had their own signal in the last 63 days. Clusters against lonely signals, tech and the rest apart, both halves; and every boom by year. (Why: Western Digital, Micron and Seagate lit up within a month.)
 2 the tailwind as an eleventh list in the votes   3 the tailwind as a fifth ingredient of Kaleb's recipe   4 both   5 "getting better" as an eleventh list, next to the tailwind as a twelfth
 KEPT = better score than K5 in both halves, worst 12 months and deepest fall not more than 1 deeper; then 40 random-neighbor versions of it."""
SRCX = open("two_scores.py").read(); exec(SRCX[:SRCX.index('if __name__ == "__main__":')].replace("sys.argv = [sys.argv[0], \"none\"]", "sys.argv = ['x', 'none']")); SY = np.array([str(q) for q in meta["SYM"]]); FW = {}
for h in (126, 252): FW[h] = np.where(ON, np.stack([np.where(q + h < N, np.exp(CL[min(q + h, N - 1)] - CL[q] - LS[min(q + h, N - 1)] + LS[q]) - 1, np.nan) for q in D])[np.arange(len(D))[:, None], cj] * 100, np.nan)
ev, last, when_ = [], {}, {}
for i, q in enumerate(D):
    if np.isfinite(BOTH[i]).sum() < 200: continue
    hit = np.flatnonzero(BOTH[i] >= np.nanquantile(BOTH[i], .97)); new_ = [m for m in hit if q - last.get(COL[i, m], -999) > 126]
    for m in hit:
        if m in new_: when_[COL[i, m]] = q
        last[COL[i, m]] = q
    for m in new_: k = [b for b in NB[i, m] if b >= 0 and q - when_.get(COL[i, b], -999) <= 63]; ev.append((DATES[q], SY[COL[i, m]], i, m, len(k), " ".join(SY[COL[i, b]] for b in k), bool(TT[i, m])))
ev = pd.DataFrame(ev, columns=["day", "who", "i", "m", "n", "with", "tech"]); ev["half"] = FW[126][ev.i, ev.m]; ev["year"] = FW[252][ev.i, ev.m]; ev["late"] = ev.day >= "2019"; ev["cluster"] = ev.n >= 2
print("1 middle and average against SPY after 12 months, ahead, doubled"); [print(f"   {'tech' if t else 'rest'} {'2019-26' if l else '2012-18'} {'CLUSTER' if k else 'lonely '} {len(z):4}: 6 months {z.half.median():+5.1f} {z.half.mean():+5.1f} | 12 months {z.year.median():+5.1f} {z.year.mean():+5.1f}, ahead {np.mean(z.year.dropna() > 0):.0%}, doubled {np.mean(z.year.dropna() > 100):.0%}, halved {np.mean(z.year.dropna() < -50):.0%}") for (t, l, k), z in ev.groupby(["tech", "late", "cluster"])]
z = ev[ev.cluster & ev.tech]; print("   tech clusters by year:", {y: (len(a), round(a.year.median(), 0), round(a.year.mean(), 0)) for y, a in z.groupby(z.day.str[:4])}); base = {l: (np.nanmedian(np.where(TT & (DATES[D] >= "2019-01-01")[:, None] == (TT & l), FW[252], np.nan)[TT & ((DATES[D] >= "2019-01-01") == l)[:, None]]), np.nanmean(FW[252][TT & ((DATES[D] >= "2019-01-01") == l)[:, None]])) for l in (False, True)}; print("   every tech company, middle and average:", {("2019-26" if l else "2012-18"): tuple(round(float(v), 1) for v in b) for l, b in base.items()}); print("   latest tech clusters:", z.tail(30)[["day", "who", "with", "year"]].round(0).values.tolist()); ev.drop(columns=["i", "m"]).round(1).to_csv("two_scores_clusters.csv", index=False)
s = Q9["recipe by script"][0][0]; br = lambda q, n=10, kp=25: wait(stakes(q, n, kp), BI, heat(q, n), .5); L10 = [top(q[0], q[1]).astype(float) for q in Q9["third account"]] + [top(v, 10).astype(float) for v in SMALL.values()]; tk = lambda x: pct(np.where(TT, x, np.nan)); vt = lambda more, s: (lambda v: np.where(TT & (v > 0), v + .5 * c(pct(s)), np.nan))(sum(L10) + top(s, 10) + sum(top(tk(x), 10).astype(float) for x in more)); ing = lambda tw: pct(np.where(TT, 4 * pct(s) + c(tk(tw)), np.nan)); rows = []; plate = lambda v, r_: together([T_, T_, br(r_), br(v)])
def five(tw): return {"2 tailwind in the votes": lambda: plate(vt([tw], s), s), "3 tailwind in the recipe": lambda: plate(vt([], s), ing(tw)), "4 both": lambda: plate(vt([tw], ing(tw)), ing(tw)), "5 votes + tailwind + better": lambda: plate(vt([tw, BETTER], s), s)}
b = note("K5", plate(vt([], s), s)); keep = []
for k, f in five(TW).items():
    r = note(k, f()); ok = r[1] > b[1] and r[5] > b[5] and r[10] > b[10] - 1 and r[11] > b[11] - 1; print("      KEPT" if ok else "      no"); keep += [(k, r)] if ok else []
note("recipe alone, brake", br(s)); note("recipe with tailwind alone, brake", br(ing(TW)))
pd.DataFrame(rows, columns=["what"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall"]).round(2).to_csv("two_scores_more.csv", index=False); m9 = np.array([sector(int(q)) for q in np.array(meta['SIC'])])[cj]
if keep:
    a = {k: [] for k, _ in keep}
    for q in range(40):
        g = np.random.default_rng(q); nb = np.full_like(NB, -1)
        for i in range(len(D)):
            for e in np.unique(m9[i][ON[i]]): y = np.flatnonzero(ON[i] & (m9[i] == e)); nb[i, y] = g.choice(y, (len(y), 8)) if len(y) > 8 else -1
        F = five(tail(nb)); [a[k].append(row(F[k]())) for k, _ in keep]
    for k, r in keep: x = np.array(a[k]); print(k, "| random neighbors: middle", np.median(x[:, [1, 5, 8, 9, 10]], 0).round(1), "ours beats", [f"{np.mean(x[:, j] < r[j]):.0%}" for j in (1, 5, 8, 9, 10)])
