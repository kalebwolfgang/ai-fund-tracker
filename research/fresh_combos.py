"""ELEVEN NEW COMBOS from what we learned (Kaleb, Dec 29, 2026, 4:16pm). One version each, no tuning. PLAN SAVED TO GITHUB BEFORE ANY RUN.      python autopsy.py   first;   python fresh_combos.py       results: fresh_combos.csv
BASE (K4) = half third account's rules, half Kaleb's recipe by script with the hot stocks brake (half of the recipe's money waits in banks + industry while its ten stocks are 25+ ahead of SPY over 126 days). +9.5, 4.4, 12 behind, deepest fall 16.
LEARNED: picking works in tech; a hot list is dangerous, one hot stock is not; wild stocks aren't worth cutting; outside tech good + cheap + fewer shares held; fresh reports did better than old ones among the recipe's stocks (autopsy2).
 WHERE THE MONEY WAITS
  A cool tech      the best ten of the recipe's own list that are NOT 25+ ahead: from hot winners to the next in line, still tech
  B cheap tech     the ten best of the 100 biggest tech companies by cash earned on assets, free cash for the price, buybacks, fewer shares: what worked outside tech, inside tech. Cheap and hot usually fail at different times
  F outside rule   one rule for all ten industries outside tech instead of two: the same four numbers, ranked inside each industry, 30 stocks
 WHEN IT WAITS
  G hot, then turning   only once the ten stocks were 25+ ahead at some look of the last 63 days AND have trailed SPY over the last 21 days: ride until it turns
  H narrow market       hot OR fewer than 40 of the 100 tech companies are ahead of SPY over 126 days: a few names carry everything
  I the hotter the more nothing at 15 ahead, all of it at 45
 WHAT ELSE WE HOLD
  C fresh reports  the recipe with a fifth ingredient: how new the last report is
  D votes          ten stocks that most of our ten lists hold at once (climb, research, recipe, seven small teams), own brake; a quarter of the plate, next to the recipe's quarter
  E equal risk     third account, recipe with brake, banks, industry: each gets money by 1 / its swings against SPY over 126 days, evened out every 63 days: no team can sink the plate alone
  J everything braked   K2: a third each of third account, recipe, seven small tech teams, every tech team with a brake by its own ten stocks
  K cheap tech always   a third each of third account, recipe with brake, cheap tech
KEPT = better score than the base in 2012-18 AND 2019-26, worst 12 months and deepest fall over all years no more than 1 point deeper, for the recipe by script; and a better score over all years for the recipe by hand too.
STACK: (1) everything kept, together (rooms share the waiting money, teams share the recipe's half). (2) Fair: only what is better in 2012-18 goes in, judged on 2019-26. With eleven tries about one or two look good by luck."""
import pickle, sys
SRC8 = open("repair.py").read(); exec(SRC8[:SRC8.index('tt = lambda size=ONE')]); T_ = together([stakes(*q) for q in Q9["third account"]]); up = np.where(ON, np.take_along_axis(UP, cj, 1), np.nan); UP21 = np.stack([(CL[q] - CL[q - 21] - LS[q] + LS[q - 21]) * 100 for q in D]); av4 = lambda xs: np.where(np.isfinite(np.stack(xs)).mean(0) >= .5, c(np.stack(xs)).mean(0), np.nan)
o9 = open("own_etf.py").read(); exec(o9[o9.index("def sector(s):"):o9.index("def finer(")]); SECN = np.array([sector(int(s)) for s in np.array(meta['SIC'])])[cj]; FOUR = (rel("cash on assets"), rel("free cash against price"), rel("buybacks against price"), 1 - rel("more shares than a year ago"))
CHEAP = stakes(av4([pct(np.where(TT, x, np.nan)) for x in FOUR])); out_ = np.full(ON.shape, np.nan)
for e in set(SECN[ON]) - {"XLK"}: m = ON & (SECN == e); out_ = np.where(m, av4([pct(np.where(m, x, np.nan)) for x in FOUR]), out_)
OUTS = stakes(out_, 30, 90); RD = ready("tech"); SMALL = {k: dish("tech", (k,), RD) for k in "trend climb speeding profit research news talk".split()}


def top(s, n): x = np.where(np.isfinite(s), s, -np.inf); return (pd.DataFrame(-x).rank(axis=1, method="first").values <= n) & np.isfinite(s)


def wait2(p, q, w):
    """w on the deciding days = share of p's money that waits in q."""
    z = np.full(N - A0, np.nan); z[D - A0] = w; z = pd.Series(z).ffill().fillna(0).values; a, b, tot = r_(p), r_(q), 0
    for s in (0, 7, 14): t = np.arange(N - A0); last = ((t - 1 - s) // 21) * 21 + s; g = np.where(last >= 0, z[np.maximum(last, 0)], 0); mv = np.abs(np.diff(np.r_[g[0], g])); tot = tot + np.cumprod(1 + (1 - g) * a + g * b - .003 * mv)
    return tot / 3


def risk(ps):
    l = [np.r_[0, np.diff(np.log(p) - np.log(SP))] for p in ps]
    def sh(t): v = np.array([1 / max(x[t - 125:t + 1].std(), 1e-6) if t >= 126 else 1. for x in l]); return v / v.sum()
    return together(ps, share=sh)


say("alone: cheap tech", row(CHEAP)); say("alone: outside rule", row(OUTS)); say("alone: banks + industry", row(BI)); rows, KEEP_ = [], {}; half = lambda x: together([T_, x]); BR = {k: wait(stakes(s), BI, heat(s), .5) for k, s in SMALL.items()}; J7 = together(list(BR.values())); RES = {}
for nm in ("recipe by script", "recipe"):
    s = Q9[nm][0][0]; p0, h = stakes(s), heat(s); on = (h > 25) * .5; x = np.where(np.isfinite(s), s, -np.inf); o_ = np.argsort(-x, 1, kind="stable")[:, :10]; h21 = np.nanmean(np.take_along_axis(UP21, np.take_along_axis(cj, o_, 1), 1), 1); k21 = 9; hot63 = pd.Series(h > 25).rolling(k21, min_periods=1).max().values > 0; wide = np.array([np.mean(up[i][TT[i]] > 0) for i in range(len(D))]); COOL = stakes(np.where(up > 25, np.nan, s)); fresh = pct(np.where(TT, 1 - rel("days since its newest report"), np.nan)); sc = pct(np.where(TT, 4 * pct(s) + c(fresh), np.nan)); vote = sum(top(q[0], q[1]).astype(float) for q in Q9["third account"]) + top(s, 10) + sum(top(v, 10) for v in SMALL.values()); sv = np.where(TT & (vote > 0), vote + .5 * c(pct(s)), np.nan)
    if nm[-6:] == "script": print("looks per 63 days", np.searchsorted(D, D[600] + 63) - 600, "| hot", f"{np.mean(on > 0):.0%}", "| hot then turning", f"{np.mean(hot63 & (h21 < 0)):.0%}", "| narrow", f"{np.mean(wide < .4):.0%}")
    base = wait2(p0, BI, on); P = {"BASE K4": half(base), "A waits in cool tech": half(wait2(p0, COOL, on)), "B waits in cheap tech": half(wait2(p0, CHEAP, on)), "F waits in the outside rule": half(wait2(p0, OUTS, on)), "G only when it turns": half(wait2(p0, BI, (hot63 & (h21 < 0)) * .5)), "H also in a narrow market": half(wait2(p0, BI, ((h > 25) | (wide < .4)) * .5)), "I the hotter the more": half(wait2(p0, BI, np.clip((h - 15) / 30, 0, 1))), "C fresh reports": half(wait(stakes(sc), BI, heat(sc), .5)), "D votes": together([T_, T_, base, wait(stakes(sv), BI, heat(sv), .5)]), "E equal risk": risk([T_, base, Z9["area finance"], Z9["area industry"]]), "J everything braked": together([T_, base, J7]), "K cheap tech always": together([T_, base, CHEAP])}; b = row(P["BASE K4"]); print("\n" + nm); RES[nm] = P
    for k, p in P.items(): r = row(p); f = "" if k[:4] == "BASE" else ("both halves " if r[1] > b[1] and r[5] > b[5] else "") + ("safe" if r[10] > b[10] - 1 and r[11] > b[11] - 1 else ""); KEEP_.setdefault(k, []).append((r, b)); say(f"{k:28}{f}", r); rows.append((nm, k, *r))
pd.DataFrame(rows, columns=["recipe", "combo"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall"]).round(2).to_csv("fresh_combos.csv", index=False)
kept = [k for k, ((r, b), (r2, b2)) in KEEP_.items() if k[:4] != "BASE" and r[1] > b[1] and r[5] > b[5] and r[10] > b[10] - 1 and r[11] > b[11] - 1 and r2[9] > b2[9]]; print("\nKEPT:", kept, "\nbetter in 2012-18 alone:", [k for k, ((r, b), _) in KEEP_.items() if r[1] > b[1]])
pickle.dump(dict(RES=RES, T=T_, BI=BI, CHEAP=CHEAP, OUTS=OUTS, J7=J7), open("/tmp/fresh.pkl", "wb"))
