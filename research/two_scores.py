"""TWO SCORES: a good company that is getting better, and a world that is turning its way (Kaleb's idea, Dec 29, 2026, 4:21pm). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python neighbors.py   first;   python two_scores.py       results: two_scores.csv, two_scores_booms.csv
SMALL AREAS = the 8 neighbors of neighbors.py. No labels by hand, so nothing can be drawn around the winners.
COMPANY = average of  GOOD (operating profit on assets, gross margin, cash on assets, few new shares) and  BETTER (operating profit up against assets, margin up in a year, sales speeding up, how the stock took its newest report). Unknown = middle, half must be known.
TAILWIND = the neighbors' averages (at least 4 known): their BETTER, their climb (last year and half year against SPY), their news this month against usual (from 2013 on). The company itself doesn't count.
BOTH = the lower of the two (rank of COMPANY, rank of TAILWIND): both have to be high.
TEST 1, as teams: GOOD | BETTER | COMPANY | TAILWIND | BOTH | BOTH with BETTER in place of COMPANY, in "tech" (100 biggest tech, 10 stocks) and "big" (1,000 biggest, 30 stocks) = 12 versions, no tuning. Against SPY, both halves; "tech" also against 200 random tens.
TEST 2, is it the NEIGHBORS or just a climbing stock? The same TAILWIND with 8 random companies of the same big area in place of the neighbors, 40 times.
TEST 3, EVERY BOOM, also the ones that fizzled. A signal = BOTH in the top 3% of the 1,000 for the first time in 126 days. What did all of them do against SPY in the next 3, 6, 12 months: middle, average, ahead, doubled, halved; by year; also against every other company of the same days. And the other way round: of all companies that later did 2.5 times SPY within 12 months, how many had BOTH in the top 10% at the start or in the first 3 months, against 10% by chance? The same for each part.
TEST 4, on the plate: a team counts as useful if a quarter of the money in it (with the hot stocks brake), next to K5, gives a better score in both halves and no worse worst year.
PASS of the idea = BOTH beats COMPANY alone and TAILWIND alone in score in both halves in at least one kitchen, real neighbors beat 95% of random ones, and the signals' middle 12 months are above 0 in both halves."""
import sys
sys.argv = [sys.argv[0], "none"]; SRC7 = open("fresh_combos.py").read(); exec(SRC7[:SRC7.index('say("alone: cheap tech"')]); Z8 = np.load("/tmp/neighbors.npz"); NB, CR = Z8["NB"], Z8["CR"]; o9 = open("own_etf.py").read(); av = lambda xs: np.where(np.isfinite(np.stack(xs)).mean(0) >= .5, c(np.stack(xs)).mean(0), np.nan)
GOOD = pct(av([rel("operating profit on assets"), rel("gross margin"), rel("cash on assets"), 1 - rel("more shares than a year ago")])); BETTER = pct(av([rel("operating profit up, against assets"), rel("margin up in a year"), rel("sales speeding up"), rel("how the stock took its newest report")])); COMP = pct(av([GOOD, BETTER])); NEWS = full("news", "named in the story, month against its usual")


def near(x, nb=None):
    nb = NB if nb is None else nb; v = np.where(nb >= 0, np.take_along_axis(x, np.maximum(nb, 0).reshape(len(D), -1), 1).reshape(nb.shape), np.nan); return np.where(np.isfinite(v).sum(2) >= 4, np.nanmean(v, 2), np.nan)


def tail(nb=None): p = [pct(near(x, nb)) for x in (BETTER, S, NEWS)]; kn = [np.isfinite(x).any(1)[:, None] for x in p]; n = sum(k.astype(int) for k in kn); return pct(np.where(ON, sum(np.where(k, c(x), 0) for x, k in zip(p, kn)) / np.maximum(n, 1), np.nan))


TW = tail(); low = lambda a, b: np.where(ON & np.isfinite(a) & np.isfinite(b), np.minimum(pct(a), pct(b)), np.nan); BOTH = low(COMP, TW); SC9 = {"GOOD": GOOD, "BETTER": BETTER, "COMPANY": COMP, "TAILWIND": TW, "BOTH": BOTH, "BOTH, better only": low(BETTER, TW)}; KT = {"tech": (TT, 10, 25), "big": (ON, 30, 90)}; rows = []; P9 = {}
def note(n, p): r = row(p); say(n, r); rows.append((n, *r)); return r
if __name__ == "__main__":
    print("TEST 1")
    for k, (ok, n, kp) in KT.items():
        for m, x in SC9.items(): x = np.where(ok, x, np.nan); P9[k, m] = stakes(pct(x), n, kp); note(f"{k}: {m}", P9[k, m])
    rn = np.array([g6(stakes(np.where(TT, np.random.default_rng(i).random(M)[cj], np.nan))) for i in range(200)]); print("random tech tens, best 5%:", line(np.quantile(rn, .95, 0)))
    print("TEST 2"); a = []; m9 = [np.array([sector(int(s)) for s in np.array(meta['SIC'])])[cj]][0]
    for q in range(40):
        g = np.random.default_rng(q); nb = np.full_like(NB, -1)
        for i in range(len(D)):
            for e in np.unique(m9[i][ON[i]]): z = np.flatnonzero(ON[i] & (m9[i] == e)); nb[i, z] = g.choice(z, (len(z), 8)) if len(z) > 8 else -1
        t = tail(nb); b = low(COMP, t); a.append([v for k, (ok, n, kp) in KT.items() for x in (t, b) for v in g6(stakes(pct(np.where(ok, x, np.nan)), n, kp))])
    a = np.array(a).reshape(40, 4, 6)
    for i, (k, m) in enumerate((("tech", "TAILWIND"), ("tech", "BOTH"), ("big", "TAILWIND"), ("big", "BOTH"))): r = g6(P9[k, m]); print(f"  {k} {m:9} ours {line(r)} | random neighbors, middle {line(np.median(a[:, i], 0))} | ours beats", [f"{np.mean(a[:, i, j] < r[j]):.0%}" for j in range(6)])
    print("TEST 3"); SY = np.array([str(q) for q in meta["SYM"]]); FW = {}
    for h in (63, 126, 252): FW[h] = np.stack([np.where(q + h < N, np.exp(CL[min(q + h, N - 1)] - CL[q] - LS[min(q + h, N - 1)] + LS[q]) - 1, np.nan) for q in D])[np.arange(len(D))[:, None], cj] * 100; FW[h] = np.where(ON, FW[h], np.nan)
    late = DATES[D] >= "2019-01-01"; ev = []; last = {}
    for i, q in enumerate(D):
        for m in np.flatnonzero(BOTH[i] >= np.nanquantile(BOTH[i], .97)) if np.isfinite(BOTH[i]).sum() > 200 else []:
            j = COL[i, m]
            if q - last.get(j, -999) > 126: ev.append((DATES[q], SY[j], i, m))
            last[j] = q
    ev = pd.DataFrame(ev, columns=["day", "who", "i", "m"])
    for h in FW: ev[str(h)] = FW[h][ev.i, ev.m]; ev["all" + str(h)] = np.nanmedian(FW[h], 1)[ev.i]
    for nm, z in (("2012-18", ev[ev.day < "2019"]), ("2019-26", ev[ev.day >= "2019"])): print(f"  signals {nm}: {len(z)} |", " | ".join(f"{h} days: middle {z[str(h)].median():+.1f} (all companies {z['all' + str(h)].mean():+.1f}), average {z[str(h)].mean():+.1f}, ahead {np.mean(z[str(h)].dropna() > 0):.0%}" for h in FW), f"| after 12 months doubled {np.mean(z['252'].dropna() > 100):.1%}, halved {np.mean(z['252'].dropna() < -50):.1%}; all companies doubled {np.nanmean(FW[252][late if nm[:4] == '2019' else ~late] > 100):.1%}, halved {np.nanmean(FW[252][late if nm[:4] == '2019' else ~late] < -50):.1%}")
    print("  by year, 12 months:", {y: (len(z), round(z["252"].median(), 0), round(z["252"].mean(), 0)) for y, z in ev.groupby(ev.day.str[:4])}); print("  best:", [(r.who, r.day[:7], round(r._7 if False else getattr(r, "_9", 0))) for r in []], ev.dropna().sort_values("252", ascending=False).head(18)[["day", "who", "252"]].round(0).values.tolist()); print("  worst:", ev.dropna().sort_values("252").head(12)[["day", "who", "252"]].round(0).values.tolist()); ev.drop(columns=["i", "m"]).round(1).to_csv("two_scores_booms.csv", index=False)
    TOP = {k: pct(x) for k, x in SC9.items()}; TOP["its own climb"] = S; big_ = []; seen = {}
    for i, q in enumerate(D):
        for m in np.flatnonzero(FW[252][i] > 150):
            j = COL[i, m]
            if q - seen.get(j, -999) > 252: seen[j] = q; big_.append((i, m, j))
    print(f"  the other way round: {len(big_)} runs of 2.5 times SPY within a year; share in the top 10% at the start | at some look of the first 63 days:"); 
    for k, x in TOP.items():
        s0_ = [x[i, m] > .9 for i, m, j in big_]; s1 = []; base = []
        for i, m, j in big_: r = [w for w in range(i, min(i + 21, len(D)))]; s1.append(any((x[w][COL[w] == j] > .9).any() for w in r))
        print(f"     {k:18} {np.mean(s0_):.0%} | {np.mean(s1):.0%} (2012-18 {np.mean([v for v, b in zip(s0_, big_) if not late[b[0]]]):.0%}, 2019-26 {np.mean([v for v, b in zip(s0_, big_) if late[b[0]]]):.0%})")
    for w in ("MU", "WDC", "STX", "NVDA", "VRT", "LITE"):
        out = []
        for d in ("2023-05-01", "2024-01-02", "2024-09-03", "2025-03-03", "2025-06-02", "2025-08-01", "2025-10-01", "2025-12-01", "2026-03-02", "2026-06-01"):
            i = int(np.searchsorted(DATES[D], d)); k = [b for b in np.flatnonzero(ON[i]) if SY[COL[i, b]] == w]; out.append(f"{d[2:7]} " + ("-" if not k else f"{TOP['COMPANY'][i, k[0]] * 100:.0f}/{TOP['TAILWIND'][i, k[0]] * 100:.0f}"))
        print(f"  {w:5} company/tailwind:", "  ".join(out))
    print("TEST 4"); s = Q9["recipe by script"][0][0]; vt = sum(top(q[0], q[1]).astype(float) for q in Q9["third account"]) + top(s, 10) + sum(top(v, 10) for v in SMALL.values()); sv = np.where(TT & (vt > 0), vt + .5 * c(pct(s)), np.nan); br = lambda q, n=10, kp=25: wait(stakes(q, n, kp), BI, heat(q, n), .5); K5 = together([T_, T_, br(s), br(sv)]); b = note("K5", K5)
    for k, (ok, n, kp) in KT.items():
        for m in ("COMPANY", "TAILWIND", "BOTH"): r = note(f"3/4 K5 + 1/4 {k} {m}", together([K5, br(np.where(ok, SC9[m], np.nan), n, kp)], share=lambda t: np.array([.75, .25]))); print("      useful" if r[1] > b[1] and r[5] > b[5] and r[10] >= b[10] - .1 else "      no")
    pd.DataFrame(rows, columns=["what"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall"]).round(2).to_csv("two_scores.csv", index=False)
