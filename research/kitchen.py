"""THE KITCHEN: start over with every data bucket as an ingredient (Kaleb, Dec 29, 2026, 2:42pm). PLAN SAVED TO GITHUB BEFORE ANY RUN.      python kitchen.py reports | cusp | search tech | search big | judge | valves | luck A B
THE DREAM: +10 points a year over SPY, score above 3.5, never more than 5 points behind SPY over 12 months.
KITCHENS: tech = the 100 biggest tech companies of that day, 10 stocks (kept to 25); big = the 1,000 biggest companies, 30 stocks (kept to 90). 0.15% a trade, seven start days. No visas, no contracts.

1 REPORTS: is it worth reading 3,000 companies? In Kaleb's recipe (trend, news, funds) the hand-read report mix is swapped for: nothing | each of its three numbers alone | numbers a script already has for EVERY company from the SEC's own data: sales speeding up, sales growth, profit up, how the stock took its newest report, and their average. Same thing in "big".
  WORTH IT = the report numbers lift the score in both halves more than the script's numbers do. If the script's numbers do as well, nobody needs to read 3,000 companies.
2 THE CUSP: every stock of the tech list, every deciding day: how long has it been above its 200-day average without a break of more than 10 days? (below | under 1 month | 1-3 | 3-6 | 6-12 | over a year) -> its next 3 and 12 months against the tech ETF, in both halves. The young trends (under 3 months) split by: sales speeding up or not, funds buying or not, how it took its report, how many of its own bucket (SIC 3 digits) are above theirs, named more than usual or not.
3 THE RECIPE: 12 ingredients, one number each, fixed now, all pointing the way we already believe:
  trend (above the 200-day average) | climb (last year and half year against SPY) | speeding (sales speeding up) | reaction (how the stock took its newest report) | profit (operating profit up, on assets) | research (spending for the price) | funds (money in it + more buying than selling) | news (how often named) | talk (developers) | shares (fewer shares, buybacks) | insiders (officers buying, a year) | calm (small daily swings, a year)
  Every mix of them with equal say, 4,095 a kitchen. (a) what does each ingredient add on average in both halves (b) the best 20 by score of 2012-18, their AVERAGE result in 2019-26, and the other way round: that is what choosing is worth (c) the RECIPE = the ingredients that lift the score on average in both halves, all with equal say.
  LUCK: 12 made-up ingredients in "tech", 6 times the whole search.
4 VALVES, on: third account | Kaleb's recipe | half and half | the new recipes | all of them together. (a) none (b) swing limit: only as much in the dish that it swings no more than 8% a year around SPY, measured on the last 126 days, the rest in SPY (c) own trend: half the money to SPY while the dish trails its own 126-day average against SPY (d) both. Changed at most every 21 days, a day after it is known, 0.15% on what moves.
  A valve is kept only if it lifts the score in both halves."""
import itertools
import sys
AR = sys.argv[1:]; src3 = open("kaleb_recipe.py").read(); exec(src3[:src3.index("def table(CH_)")].replace("AR = sys.argv[1:]; ", "")); exec(src3[src3.index("P_ = {"):src3.index("s0 = rec()")])
rel = lambda n: full("results", n); wild = np.stack([R[max(t - 251, 0):t + 1].std(0) for t in D]); wild = np.where(ON, np.take_along_axis(wild, cj, 1), np.nan)
ING = {"trend": CH["trend"]["above 200"], "climb": S, "speeding": rel("sales speeding up"), "reaction": rel("how the stock took its newest report"), "profit": rel("operating profit up, against assets"), "research": RS, "funds": P_["funds"], "news": CH["news"]["often named"], "talk": BL["talk"], "shares": BL["shares"], "insiders": full("insiders", "officers buying, year"), "calm": pct(-wild)}
KIT = {"tech": (TT, 10, 25), "big": (ON, 30, 90)}


def ready(kit, X=None):
    ok = KIT[kit][0]; out = {}
    for k, x in (X or ING).items(): x = pct(np.where(ok, x, np.nan)); kn = np.isfinite(x).any(1)[:, None]; out[k] = (np.where(kn, c(x), 0).astype(np.float32), kn.astype(np.float32))
    return out


def dish(kit, parts, R_, ban=None):
    ok = KIT[kit][0] if ban is None else KIT[kit][0] & ~ban; n = sum(R_[k][1] for k in parts); s = sum(R_[k][0] for k in parts) / np.maximum(n, 1); return np.where(ok & (n > 0), s, np.nan)


cook = lambda kit, s, **k: team(s, n=KIT[kit][1], keep=KIT[kit][2], **k)
STEP_ = AR[0]
if STEP_ == "reports":
    base = ("trend", "news", "funds"); mach = {k: rel(n) for k, n in (("sales speeding up", "sales speeding up"), ("sales growth", "sales growth, quarter"), ("profit up", "operating profit up, against assets"), ("took its report", "how the stock took its newest report"))}; mach["all four by script"] = pct(np.nanmean(np.stack(list(mach.values())), 0)); mach["speeding + reaction"] = pct(np.nanmean(np.stack([mach["sales speeding up"], mach["took its report"]]), 0))
    R_ = ready("tech"); s = dish("tech", base, R_); out = {"no reports": cook("tech", s)}
    for k in ("report mix", "beat", "speed", "asks", "words"): out["hand: " + k] = cook("tech", places(s, (s * 3 + c(RP[k])) / 4))
    for k, x in mach.items(): q = ready("tech", {**ING, "m": x}); out["script: " + k] = cook("tech", dish("tech", base + ("m",), q)); out["script, read companies only: " + k] = cook("tech", places(s, (s * 3 + c(pct(np.where(READ, x, np.nan)))) / 4))
    tell("tech", out); hx = np.isfinite(RP["speed"]); print("alike, hand speed and script speed:", round(pd.Series(RP["speed"][hx & READ]).corr(pd.Series(mach["sales speeding up"][hx & READ]), method="spearman"), 2))
    q = ready("big"); out = {"no reports": cook("big", dish("big", base, q))}
    for k, x in mach.items(): q = ready("big", {**ING, "m": x}); out["script: " + k] = cook("big", dish("big", base + ("m",), q))
    tell("big", out); pd.DataFrame(ROWS, columns=["test", "account", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv("kitchen_reports.csv", index=False)
if STEP_ == "cusp":
    ab_ = np.nan_to_num(ab(200), nan=-1) > 0; age = np.zeros(ab_.shape, np.int32); gapn = np.zeros(M, int); a_ = np.zeros(M, int)
    for t in range(N):
        up = ab_[t]; gapn = np.where(up, 0, gapn + 1); a_ = np.where(gapn > 10, 0, a_ + 1); age[t] = np.where(up, a_, np.where(gapn > 10, 0, a_))
    AG = np.where(TT, age[D[:, None], cj], -1); lr = np.r_[np.zeros((1, M)), np.cumsum(np.log1p(np.clip(np.nan_to_num(R), -.95, 5)), 0)]; lx = np.log(np.r_[np.ones(A0), XL])
    def fwd(h_): e2 = np.minimum(D + h_, N - 1); f = lr[e2[:, None] + 1, cj] - lr[D[:, None] + 1, cj] - (lx[np.minimum(e2, len(lx) - 1)] - lx[D])[:, None]; return np.where(TT & (D + h_ < N)[:, None], 100 * (np.exp(f) - 1), np.nan)
    F3, F12 = fwd(63), fwd(252); dts = DATES[D]; HV = {"2012-18": (dts < "2019")[:, None], "2019-26": (dts >= "2019")[:, None]}
    def show_(n, m): r = []; [r.append(f"{h_}: 3 months {np.nanmean(F3[m & v]):+.1f} (ahead {100 * np.nanmean(F3[m & v][np.isfinite(F3[m & v])] > 0):.0f}%), 12 months {np.nanmean(F12[m & v]):+.1f}, typical {np.nanmedian(F12[m & v]):+.1f} (doubled XLK's lead 50+: {100 * np.mean(F12[m & v][np.isfinite(F12[m & v])] > 50):.0f}%)") for h_, v in HV.items()]; print(f"{n:44} {100 * m.sum() / TT.sum():3.0f}% of stock-days | " + " | ".join(r))
    show_("every tech stock", TT); lab = [("below its average", AG == 0), ("above for under 1 month", (AG > 0) & (AG <= 21)), ("1 to 3 months", (AG > 21) & (AG <= 63)), ("3 to 6 months", (AG > 63) & (AG <= 126)), ("6 to 12 months", (AG > 126) & (AG <= 252)), ("over a year", AG > 252)]; [show_(n, m & TT) for n, m in lab]; young = TT & (AG > 0) & (AG <= 63); old_ = TT & (AG > 126)
    ind = SIC[cj] * 0 + np.array([int(s_) // 10 for s_ in meta["SIC"]])[cj]; br = np.full(TT.shape, np.nan)
    for i in range(len(D)):
        z = np.flatnonzero(TT[i]); u = (AG[i, z] > 0).astype(float); g_ = pd.Series(u).groupby(ind[i, z]); sm, ct = g_.transform("sum").values, g_.transform("count").values; br[i, z] = np.where(ct >= 4, (sm - u) / np.maximum(ct - 1, 1), np.nan)
    t_ = lambda x: pct(np.where(TT, x, np.nan)); SP_ = {"sales speeding up": t_(ING["speeding"]), "took its report well": t_(ING["reaction"]), "funds buying": t_(CH["funds"]["buying less selling"]), "funds: new owners": t_(CH["funds"]["new less gone"]), "named more than usual": t_(CH["news"]["more than usual"]), "often named": t_(ING["news"]), "its neighbours are up too": t_(br), "operating profit up": t_(ING["profit"]), "calm": t_(ING["calm"]), "big climb already": t_(S)}
    print("YOUNG TRENDS (under 3 months):"); [(show_("   + " + k, young & (x > .67)), show_("   - without " + k, young & (x < .33))) for k, x in SP_.items()]
    print("OLD TRENDS (over 6 months):"); [(show_("   + " + k, old_ & (x > .67)), show_("   - without " + k, old_ & (x < .33))) for k, x in SP_.items()]
if STEP_ == "search":
    k_ = AR[1]; R_ = ready(k_); NM = list(ING); rows = []
    for n in range(1, 13):
        for p in itertools.combinations(NM, n): q = cook(k_, dish(k_, p, R_)); rows.append((" + ".join(p), n, *g6(q), won(q), w12(q)))
    pd.DataFrame(rows, columns=["mix", "parts", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(3).to_csv(f"kitchen_{k_}.csv", index=False); print(k_, len(rows))
if STEP_ == "luck":
    for s_ in range(int(AR[1]), int(AR[2])):
        X = {f"m{i}": np.where(np.isfinite(x), feature(all_in.made_up(20000 + 40 * s_ + i)), np.nan) for i, x in enumerate(ING.values())}; R_ = ready("tech", X); t = np.array([g6(cook("tech", dish("tech", p, R_))) for n in range(1, 13) for p in itertools.combinations(X, n)]); o1, o2 = np.argsort(-t[:, 1])[:20], np.argsort(-t[:, 3])[:20]; print(s_, "best score %.1f | best points %.1f | best 20 of 2012-18, later: %.1f (%.1f) | best 20 of 2019-26, before: %.1f (%.1f)" % (t[:, 5].max(), t[:, 4].max(), t[o1, 2].mean(), t[o1, 3].mean(), t[o2, 0].mean(), t[o2, 1].mean()), flush=True)


def judge(k_, talk_=True):
    o = pd.read_csv(f"kitchen_{k_}.csv"); m = o.mix.str.split(" + ", regex=False); has = {q: m.apply(lambda z: q in z).values for q in ING}; key = m.apply(frozenset); at = {z: i for i, z in enumerate(key)}; good = []; pr = print if talk_ else (lambda *a: None); pr(f"\n== {k_}: {len(o)} mixes, usual", line(o[["old", "old_score", "new", "new_score", "all", "all_score"]].median().tolist()), "| usual worst", round(o.worst12.median()))
    for q in ING:
        i = [n for n in np.flatnonzero(has[q]) if len(key[n]) > 1]; j_ = [at[key[n] - {q}] for n in i]; d_ = {z: (o[z].values[i] - o[z].values[j_]) for z in ("old", "old_score", "new", "new_score", "worst12")}; pr(f"  {q:9} points {d_['old'].mean():+.1f} / {d_['new'].mean():+.1f} | score {d_['old_score'].mean():+.2f} / {d_['new_score'].mean():+.2f} | worst {d_['worst12'].mean():+.1f} | lifts both {100 * np.mean((d_['old_score'] > 0) & (d_['new_score'] > 0)):.0f}%"); good += [q] if d_["old_score"].mean() > 0 and d_["new_score"].mean() > 0 else []
    for a, b, n in (("old_score", "new", "2012-18"), ("new_score", "old", "2019-26")): t = o.sort_values(a, ascending=False).head(20); pr(f"  best 20 of {n}, in the other half: {t[b].mean():+.1f} (score {t[b + '_score'].mean():.1f}); all mixes there: {o[b].mean():+.1f} ({o[b + '_score'].mean():.1f}) | first: {t.mix.iloc[0]}")
    o["lo"] = o[["old_score", "new_score"]].min(axis=1); pr("  best by the lower half:"); [pr("    ", r.mix, line([r.old, r.old_score, r.new, r.new_score, r["all"], r.all_score]), f"| won {r.won} | worst {r.worst12:+.0f}") for _, r in o.sort_values("lo", ascending=False).head(6).iterrows()]; r = o.iloc[at[frozenset(good)]] if good else None
    pr("  RECIPE, lifts both halves:", " + ".join(good), "|", line([r.old, r.old_score, r.new, r.new_score, r["all"], r.all_score]) if good else "", f"| won {r.won} | worst {r.worst12:+.0f}" if good else ""); pr("  how near the dream: mixes with +10 and score 3.5:", int(((o["all"] >= 10) & (o.all_score >= 3.5)).sum()), "| least bad worst among those with +7:", o[o["all"] >= 7].worst12.max()); return good


if STEP_ == "judge": [judge(k) for k in ("tech", "big")]
if STEP_ == "valves":
    def valve(p, swing=None, own=False, cost=.0015):
        """Money between the dish and SPY; decided on day t, done on t+1."""
        r_, b_ = np.diff(np.log(p)), np.diff(np.log(SP)); d_ = r_ - b_; cum = np.cumsum(d_); w = 1.; v = 1.; out = [1.]
        for t in range(len(d_)):
            v *= 1 + w * (np.exp(r_[t]) - 1) + (1 - w) * (np.exp(b_[t]) - 1)
            if t % 21 == 20 and t >= 126:
                new = 1.
                if swing: new = min(1., swing / max(d_[t - 125:t + 1].std() * 252 ** .5, 1e-6))
                if own and cum[t] < cum[t - 125:t + 1].mean(): new *= .5
                v *= 1 - cost * abs(new - w); w = new          # from the next day on
            out.append(v)
        return np.array(out)
    T_, K_ = go2()["T"], ten(rec()); G = {k: judge(k, False) for k in ("tech", "big")}; nt, nb = [cook(k, dish(k, G[k], ready(k))) for k in ("tech", "big")]; print("new recipes:", G)
    DI = {"third account": T_, "Kaleb's recipe": K_, "third + Kaleb's": together([T_, K_]), "new tech recipe": nt, "new big recipe": nb, "new tech + new big": together([nt, nb]), "third + Kaleb's + new tech": together([T_, K_, nt]), "all four": together([T_, K_, nt, nb])}
    for n, p in DI.items(): tell(n, {"none        ": p, "swing 8%    ": valve(p, .08), "own trend   ": valve(p, None, True), "both        ": valve(p, .08, True)})
    l_ = {k: np.diff(np.log(p) - np.log(SP))[:len(p) // 63 * 63 - 63].reshape(-1, 63).sum(1) for k, p in DI.items() if k in ("third account", "Kaleb's recipe", "new tech recipe", "new big recipe")}; print("alike by quarter:\n", pd.DataFrame(l_).corr().round(2).to_string()); pd.DataFrame(ROWS, columns=["dish", "valve", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv("kitchen_valves.csv", index=False)
