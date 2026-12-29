"""New combos (Kaleb, Dec 29, 2026, 1:44pm): the 100 companies read by hand together with our other data, and the H-1B visa team with everything else. PLAN SAVED TO GITHUB BEFORE ANY RUN.      python new_combos.py prep | reports | mixes | luck      results: new_combos_*.csv
All with the account of all_in.py: 30 stocks a team, seven start days, 0.15% a trade, against SPY, 2012-18 and 2019-26 apart. No new data.

REPORTS (tech companies read by hand, only those among the 1,000 biggest that day). Known from the day AFTER the first close with the report in it, for 120 days.
  report numbers (5): beat = last beat of its own forecast less its usual | speed = growth less the growth before | asks = growth its forecast means less the growth it just had | words = tone less its last 4 | report mix = average rank of beat, speed and asks
  other data (9): climb, research, visas (workers asked for), developers talking, shares shrinking, contracts, managers' average weight, news, insiders' officers buying in a year
  5 alone + 9 alone + 45 pairs (average of the two ranks; unknown = the middle) = 59 versions, 10 stocks each, kept while in the best 25.
  Careful: the biggest of 16 years were read first, so all of them together did better than anyone could know. So the bar is not SPY but THE SAME COMPANIES: all of them in equal parts, and 200 random tens of them.
  A LEAD = ahead of 95 of 100 random tens in both halves AND a pair better than both its halves in both. LUCK: the same 45 pairs with the report numbers handed to other companies, 40 times: how many leads come by themselves?

MIXES. Blocks: climb, research, visas, shares, talk, contracts. Helpers: none | news + managers (the third account's rules; on climb and research) | the same + report mix (a quarter as much say, unknown = the middle, in all).
  side by side   every set of 1 to 6 blocks as teams with equal money                               63 x 3 = 189
  one list       every set of 2 to 6 blocks, 30 stocks with the best average rank (unknown = the middle)   57 x 3 = 171
  inside         the best 30 by one block, only among the better half of another                           30 x 3 =  90
  To beat: the third account's rules (+8.2, score 3.3) and the same + visa team (+7.5, 3.7, potential idea A).
  (1) the best score of 2012-18 judged on 2019-26, and the other way round. (2) What does each block and shape add on average, in both halves? (3) How many beat the third account's rules in both halves by points AND score?
  LUCK: visas, shares, talk and contracts get made-up numbers for the same known companies, 30 times, everything again: how good is the best, how many pass (3)?
  Talk starts in 2014 and contracts and visas are slow numbers: before they are known a team sits in SPY."""
import contextlib
import io
import itertools
import os
import sys
STEP = sys.argv[1]; HERE0 = os.path.dirname(os.path.abspath(__file__)); TMP = "/tmp/newcombos/"; os.makedirs(TMP, exist_ok=True)
if STEP == "prep":
    WHO = sys.argv[2]; sys.argv = ["gov_fda.py", WHO]
    with contextlib.redirect_stdout(io.StringIO()):
        exec(open(os.path.join(HERE0, "gov_fda.py")).read())
    np.save(TMP + WHO + ".npy", f["workers" if WHO == "visas" else "contract mix"]); print(WHO, np.isfinite(f["workers" if WHO == "visas" else "contract mix"]).sum(1)[[0, 200, -1]]); sys.exit()
sys.argv = [sys.argv[0]]
with contextlib.redirect_stdout(io.StringIO()):
    from break_news import *
F_ = {(b, n): f for b, n, f in names()}; full = lambda b, n: feature(np.load(F_[(b, n)], mmap_mode="r")); res = lambda n: full("results", n); av = lambda *x: np.nanmean(np.stack(x), 0); np.seterr(all="ignore"); cj = np.maximum(COL, 0)
import warnings; warnings.filterwarnings("ignore")
aw = c(full("managers", "average weight")); Hn = news_(); TK = np.load("/tmp/talk.npz")["dev level"].astype(np.float32)
BL = {"climb": S, "research": RS, "visas": pct(np.load(TMP + "visas.npy")), "shares": pct(av(1 - res("more shares than a year ago"), pct(av(res("buybacks against price"), res("dividends against price"), 1 - res("new stock sold against price"))))), "talk": feature(TK), "contracts": pct(np.load(TMP + "contracts.npy"))}
H3 = (("2012-01-03", "2019-01-01"), ("2019-01-01", "2027-01-01"), ("2012-01-03", "2027-01-01")); g6 = lambda p: [v for a, b in H3 for v in grade(p, a, b)]; w12 = lambda p: (lambda l: (l[252:] - l[:-252]).min() * 100)(np.log(p) - np.log(SP)); won = lambda p: sum((p[j] / p[i]) > (SP[j] / SP[i]) for y in range(2012, 2027) for i, j in [(max(day(f"{y}-01-01") - 1 - A0, 0), min(day(f"{y + 1}-01-01") - 1 - A0, len(p) - 1))])
line = lambda g: f"2012-18 {g[0]:+5.1f} ({g[1]:+.1f}) | 2019-26 {g[2]:+5.1f} ({g[3]:+.1f}) | all {g[4]:+5.1f} ({g[5]:+.1f})"


def reports():
    """Report numbers of the companies read by hand, on every deciding day; and which stocks they are."""
    from side_by_side import load
    x = load(); lab = pd.read_csv(os.path.join(HERE0, "..", "data", "labels", "tech_buckets.csv")).ticker; x = x[x.ticker.isin(lab)].sort_values(["ticker", "filed"]); t = pd.read_csv(os.path.join(HERE0, "..", "data", "labels", "tech.csv"), dtype=str).set_index("ticker").ciks; t["META"], t["AVGO"] = "1326801", "1730168 1441634"; g = x.groupby("ticker"); x["beat_"] = x.beat.where(x.beat.abs() <= 30)
    x["beat"] = x.beat_ - g.beat_.transform(lambda s: s.shift(1).rolling(8, min_periods=4).median()); x["speed"] = x.growth - g.growth.shift(1); x["asks"] = x.promised_growth - x.growth; x["words"] = x.tone - x.tone_usual; ck = np.array(CIK_); out = {k: np.full((N, M), np.nan, np.float32) for k in ("beat", "speed", "asks", "words")}; read = np.zeros(M, bool); miss = []
    for n, z in x.groupby("ticker"):
        js = np.flatnonzero(np.isin(ck, [q.lstrip("0") for q in t.get(n, "").split()]))
        if not len(js): miss.append(n); continue
        read[js] = True; r = np.searchsorted(DATES, z.first_close.fillna("9999").astype(str).values) + 1
        for i, a in enumerate(r):
            b = min(a + 84, r[i + 1] if i + 1 < len(r) else N, N)          # 84 trading days = 120 days
            if a < N:
                for k in out: out[k][a:b, js] = z[k].values[i]
    print("companies without a column:", miss, "| read:", read.sum(), "columns"); ON2 = ON & read[cj]; f = {k: np.where(ON2, v[D[:, None], cj], np.nan) for k, v in out.items()}; f = {k: pct(v) for k, v in f.items()}; f["report mix"] = pct(av(f["beat"], f["speed"], f["asks"])); return f, ON2


RP, READ = reports(); HR = c(RP["report mix"])
if STEP == "reports":
    r2 = lambda x: np.where(READ, c(pct(np.where(READ, x, np.nan))), np.nan); X = {**{k: BL[k] for k in BL}, "talk": BL["talk"], "managers' weight": np.where(READ, aw, np.nan), "news": np.where(READ, Hn, np.nan), "officers buying": full("insiders", "officers buying, year")}
    ten = lambda x: team(x, n=10, keep=25); every = team(np.where(READ, 1., np.nan), n=45, keep=400)          # 45: never more than are known, or money sits in SPY (first run had 150 and showed +3.7; fixed right after); E = g6(every); print("known on a usual day", int(np.median(READ.sum(1)))); print("all of them, equal parts", line(E))
    rn = np.array([g6(ten(np.where(READ, np.random.default_rng(i).random(M)[cj], np.nan))) for i in range(200)]); print("random tens: middle", line(np.median(rn, 0)), "| best 5%", line(np.quantile(rn, .95, 0))); beats = lambda g: [100 * (rn[:, k] < g[k]).mean() for k in (0, 2, 4)]

    def all_(R_, show=True):
        rows = []; al = {k: g6(ten(r2(v))) for k, v in {**R_, **X}.items()}
        for k, g in al.items(): rows.append((k, "", *g, *beats(g), False))
        for a in R_:
            for b in X:
                g = g6(ten(r2(R_[a]) + r2(X[b]))); q = beats(g); rows.append((a, b, *g, *q, q[0] > 95 and q[1] > 95 and g[0] > max(al[a][0], al[b][0]) and g[2] > max(al[a][2], al[b][2])))
        return pd.DataFrame(rows, columns=["report", "with", "old", "old_score", "new", "new_score", "all", "all_score", "old_beats", "new_beats", "all_beats", "lead"])
    o = all_(RP); o.round(2).to_csv(os.path.join(HERE0, "new_combos_reports.csv"), index=False); print(o.round(1).to_string(index=False)); k = []
    pair = o[o["with"] != ""]; alone = o[(o["with"] == "") & o.report.isin(X)].set_index("report"); print("adding a report number to the other data, average change in points:"); print(pd.DataFrame({a: {"2012-18": np.mean([r.old - alone.old[r["with"]] for _, r in z.iterrows()]), "2019-26": np.mean([r.new - alone.new[r["with"]] for _, r in z.iterrows()]), "better in both, of 9": sum((r.old > alone.old[r["with"]]) & (r.new > alone.new[r["with"]]) for _, r in z.iterrows())} for a, z in pair.groupby("report")}).T.round(1).to_string())
    for s in range(40):                                                          # the numbers go to another company, for good
        q = np.random.default_rng(s); js = np.flatnonzero(np.isin(np.arange(M), cj[READ])); to = np.arange(M); to[js] = q.permutation(js); full_ = {}
        for n, v in RP.items():
            z = np.full((len(D), M), np.nan, np.float32); ii, kk = np.nonzero(READ); z[ii, cj[ii, kk]] = v[ii, kk]; full_[n] = np.where(READ, np.take_along_axis(z[:, to], cj, 1), np.nan)
        u = all_(full_); k.append((u.lead.sum(), u[u["with"] != ""]["all"].max()))
    k = np.array(k); print(f"LEADS {o.lead.sum()} of 45 | with the numbers handed to others: usual {np.median(k[:, 0]):.0f}, 95 of 100 at most {np.quantile(k[:, 0], .95):.0f} | best pair {pair['all'].max():+.1f}, by luck usual {np.median(k[:, 1]):+.1f}, best 5% {np.quantile(k[:, 1], .95):+.1f}"); sys.exit()

KEEP = ON & (aw > .2); hp = {"none": lambda x, b: x, "news+managers": lambda x, b: np.where(KEEP, pct(x) + .25 * Hn, np.nan) if b in ("climb", "research") else x}; hp["news+managers+reports"] = lambda x, b: hp["news+managers"](x, b) + .25 * HR if b in ("climb", "research") else pct(x) + .25 * HR


def everything(BL):
    rows = []; NM = list(BL); T_ = {(b, h): team(hp[h](BL[b], b)) for b in NM for h in hp}; both = lambda x, h: hp[h](x, "climb")
    for h in hp:
        for k in range(1, 7):
            for s in itertools.combinations(NM, k): rows.append(("side by side", " + ".join(s), h, together([T_[(b, h)] for b in s])))
        for k in range(2, 7):
            for s in itertools.combinations(NM, k): rows.append(("one list", " + ".join(s), h, team(both(np.where(ON, np.mean([c(BL[b]) for b in s], 0), np.nan), h))))
        for a, b in itertools.permutations(NM, 2): rows.append(("inside", f"{a} inside {b}", h, team(both(np.where(BL[b] > .5, BL[a], np.nan), h))))
    return [(a, b, h, *g6(p), won(p), w12(p)) for a, b, h, p in rows]


COLS = ["shape", "blocks", "helpers", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]


def third(o): return o[(o["shape"] == "side by side") & (o.blocks == "climb + research") & (o.helpers == "news+managers")].iloc[0]


def passes(o, t): return (o.old > t.old) & (o.new > t.new) & (o.old_score > t.old_score) & (o.new_score > t.new_score)


sh = lambda r: f"{r['shape']}: {r.blocks} [{r.helpers}] {line([r.old, r.old_score, r.new, r.new_score, r['all'], r.all_score])} | won {r.won} | worst {r.worst12:+.0f}"
if STEP == "mixes":
    o = pd.DataFrame(everything(BL), columns=COLS); o.round(3).to_csv(os.path.join(HERE0, "new_combos_mixes.csv"), index=False); t = third(o); print(len(o), "mixes"); print("third account's rules:", sh(t))
    a, b = o.loc[o.old_score.idxmax()], o.loc[o.new_score.idxmax()]; print("(1) best of 2012-18:", sh(a), "| place in 2019-26:", int((o.new_score > a.new_score).sum()) + 1); print("    best of 2019-26:", sh(b), "| place in 2012-18:", int((o.old_score > b.old_score).sum()) + 1); print("    the halves agree on the order:", round(o.old_score.corr(o.new_score, method="spearman"), 2))
    for q in BL:
        m = o[o["shape"] != "inside"].copy(); m["has"] = m.blocks.str.split(" + ", regex=False).apply(lambda z: q in z); m["rest"] = m.blocks.str.split(" + ", regex=False).apply(lambda z: " + ".join(k for k in z if k != q)); u = m[m.has].merge(m[~m.has], on=["shape", "rest", "helpers"], suffixes=("", "_0")); print(f"(2) adding {q:10}: " + " | ".join(f"{s_}: points {(z.old - z.old_0).mean():+.1f} / {(z.new - z.new_0).mean():+.1f}, score {(z.old_score - z.old_score_0).mean():+.2f} / {(z.new_score - z.new_score_0).mean():+.2f}, worst {(z.worst12 - z.worst12_0).mean():+.0f}" for s_, z in u.groupby("shape")))
    for x_, y_ in (("news+managers", "none"), ("news+managers+reports", "news+managers")):
        u = o[o.helpers == x_].merge(o[o.helpers == y_], on=["shape", "blocks"], suffixes=("", "_0")); print(f"(2) {x_} against {y_}: points {(u.old - u.old_0).mean():+.1f} / {(u.new - u.new_0).mean():+.1f}, score {(u.old_score - u.old_score_0).mean():+.2f} / {(u.new_score - u.new_score_0).mean():+.2f}, better score in both {((u.old_score > u.old_score_0) & (u.new_score > u.new_score_0)).mean():.0%}")
    p = o[passes(o, t)]; print("(3) better than the third account in both halves, points and score:", len(p)); [print("   ", sh(r)) for _, r in p.sort_values("all_score", ascending=False).head(15).iterrows()]
    print("7 or more points, best score:"); [print("   ", sh(r)) for _, r in o[o["all"] >= 7].sort_values("all_score", ascending=False).head(15).iterrows()]
if STEP == "luck":
    k = []; t = third(pd.read_csv(os.path.join(HERE0, "new_combos_mixes.csv")))
    for s in range(30):
        q = np.random.default_rng(500 + s); u = pd.DataFrame(everything({b: (x if b in ("climb", "research") else np.where(np.isfinite(x), q.random(M)[cj], np.nan)) for b, x in BL.items()}), columns=COLS); v = u[u["all"] >= 7]; a = u.loc[u.old_score.idxmax()]; k.append((passes(u, t).sum(), u.all_score.max(), v.all_score.max() if len(v) else np.nan, a.new, a.new_score)); print(s, np.round(k[-1], 2), flush=True)
    k = pd.DataFrame(k, columns=["passes", "best score", "best score with 7+", "chosen, later points", "chosen, later score"]); k.round(3).to_csv(os.path.join(HERE0, "new_combos_luck.csv"), index=False); print(k.describe(percentiles=[.05, .5, .95]).round(2).to_string())
