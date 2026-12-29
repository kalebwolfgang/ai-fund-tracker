"""Is 25 points a lucky number? (after repair.py, for information)      python repair_near.py       results: repair_near.csv
The hot stocks brake on the recipe read by script: 15 to 40 points, looking back 63, 126, 189 days, half waits, in banks and industry or in SPY; looked at a day or two weeks late."""
SRC8 = open("repair.py").read(); exec(SRC8[:SRC8.index('tt = lambda size=ONE')]); T_ = together([stakes(*q) for q in Q9["third account"]]); out = []
for nm in ("recipe by script", "recipe"):
    s = Q9[nm][0][0]; p0 = stakes(s); b = row(p0); mb = row(together([T_, p0])); UP0 = UP
    for k in (63, 126, 189):
        UP = np.stack([(CL[q] - CL[max(q - k, 0)] - LS[q] + LS[max(q - k, 0)]) * 100 for q in D]); h = heat(s)
        for lim in (15, 20, 25, 30, 35, 40):
            for wn, w in (("banks+industry", BI), ("SPY", SP)):
                for late in (0, 10): x = wait(p0, w, h, .5, lim * (k / 126) ** .5, late); r = row(x); m = row(together([T_, x])); out.append((nm, k, lim, wn, late, np.mean(h > lim * (k / 126) ** .5), *r, *m[8:12], r[1] > b[1] and r[5] > b[5], r[13] > b[13], r[11] > b[11]))
    print(nm, "without:", np.round(b, 1), "| mix", np.round(mb[8:12], 1))
o = pd.DataFrame(out, columns=["recipe", "days", "limit", "waits in", "late", "on"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall", "mix_points", "mix_score", "mix_worst", "mix_fall", "score_both", "score_may", "fall_less"]); o.round(2).to_csv("repair_near.csv", index=False)
for nm in o.recipe.unique():
    z = o[o.recipe == nm]; print(nm, len(z), "neighbours: score better in both halves", f"{z.score_both.mean():.0%}", "| to May 2026", f"{z.score_may.mean():.0%}", "| shallower deepest fall", f"{z.fall_less.mean():.0%}")
    for k in ("limit", "days", "waits in", "late"): print(z.groupby(k)[["on", "old_score", "new_score", "all_points", "all_score", "all_worst", "all_fall", "may_score", "mix_points", "mix_score", "mix_worst", "score_both"]].mean().round(2).to_string())
s = Q9["recipe by script"][0][0]; h = heat(s) if False else None; UP = UP0; h = heat(s); print("today:", DATES[D[-1]], "ten stocks", round(float(h[-1]), 1), "ahead of SPY over 126 days; on at the last looks:", [(DATES[D[i]], round(float(h[i]))) for i in range(len(D) - 1, len(D) - 80, -14)]); a = pd.read_csv("repair.csv"); z = a[(a.repair == "3 hot stocks: half waits") & (a.plate == "alone")]; z0 = a[(a.repair == "0 as it is") & (a.plate == "alone")]; print(pd.concat([z0, z])[["recipe", "repair", "old_worst", "old_fall", "new_worst", "new_fall", "kept"]].to_string())
