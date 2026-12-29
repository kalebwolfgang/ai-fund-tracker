"""Every stock against its own industry's ETF (Kaleb's idea, Dec 28, 2026). SAVED TO GITHUB BEFORE ANY RUN.      python own_etf.py       results: own_etf_*.csv
WHY. SPY is about half tech by now, so a good bank or drug maker can lose to SPY and still be the right one to own among banks or drug makers. SPY stays the last test, but picking is judged against the ETF of the stock's own industry.
ETFs: XLK tech, XLF finance, XLV health, XLE energy, XLI industry, XLP everyday goods, XLY shopping and leisure, XLU utilities, XLB materials, VNQ real estate, VOX phone and media (XLRE and XLC are too young). With dividends, no costs. They hold the biggest most, so they are hard to beat, not easy. Which stock belongs where: by SIC code, table below.
 1 THE TEAMS WE HAVE against the same money in each stock's own ETF (the account is played again with every stock's return swapped for its ETF's).
 2 PICKING INSIDE EACH INDUSTRY. 29 numbers with the one direction of non_tech.py + research + the climb. 10 stocks an industry (kept while in the best 30), seven start days, 0.15% a trade. "POOLED" = the ten industries outside tech, the same money in each, against the same ten ETFs: one rule for all, so far less luck than the best rule of each.
   Choose on 2012-18, judge on 2019-26, and the other way round. FIND = ahead of the ETFs in both halves AND better than 95 of 100 random picks (200) in both.
   For each industry alone: how the pooled find does there, and how often the best number of one half is still ahead in the other (if that is about half the time, choosing per industry is luck).
 3 AGAINST SPY. The pooled finds with the industries weighted like the 1,000 biggest: tech part = XLK. Does it beat SPY? And as a third team next to the combo, against 200 random ones?
 4 ANOTHER YARDSTICK, only to check: narrower ETFs where there is one (KBE banks, KIE insurers, IBB drugs, IHI devices, IHF health services, XRT shops, ITA defense, ITB builders, XOP oil, IYT transport)."""
import contextlib
import io
with contextlib.redirect_stdout(io.StringIO()):
    from non_tech import *
LONG_ = os.path.join(HERE_, "..", "data", "long", ""); SIC4 = np.array(meta["SIC"])
E_ = ["XLK", "XLF", "XLV", "XLE", "XLI", "XLP", "XLY", "XLU", "XLB", "VNQ", "VOX"]


def sector(s):
    r = lambda *z: any(a <= s <= b for a, b in z)
    if r((1200, 1399), (2900, 2999), (3533, 3533), (4600, 4619), (4922, 4924), (5170, 5172)): return "XLE"
    if r((2833, 2836), (3826, 3826), (3840, 3851), (5047, 5047), (5122, 5122), (6324, 6324), (8000, 8099), (8731, 8731)): return "XLV"
    if r((3570, 3579), (3660, 3679), (3825, 3825), (3827, 3827), (5045, 5045), (5065, 5065), (7370, 7374)): return "XLK"
    if r((4800, 4899), (7310, 7319), (7800, 7899), (2700, 2799)): return "VOX"
    if r((4950, 4959)): return "XLI"
    if r((4900, 4999)): return "XLU"
    if r((6500, 6599), (6798, 6798)): return "VNQ"
    if r((6000, 6799)): return "XLF"
    if r((100, 299), (2000, 2199), (2840, 2844), (5140, 5159), (5180, 5189), (5331, 5331), (5399, 5499), (5912, 5912)): return "XLP"
    if r((1000, 1499), (2400, 2499), (2600, 2699), (2800, 2899), (3200, 3399)): return "XLB"
    if r((1520, 1531), (2200, 2399), (2500, 2599), (3000, 3199), (3630, 3639), (3650, 3652), (3700, 3716), (3750, 3759), (3790, 3799), (3900, 3999), (5200, 5999), (7000, 7299), (7500, 7699), (7900, 7999), (8200, 8299)): return "XLY"
    return "XLI"


def finer(s, big):
    r = lambda *z: any(a <= s <= b for a, b in z)
    for e, z in (("KBE", ((6020, 6036),)), ("KIE", ((6300, 6323), (6330, 6411))), ("IBB", ((2833, 2836),)), ("IHI", ((3840, 3851),)), ("IHF", ((6324, 6324), (8000, 8099))), ("XRT", ((5200, 5735), (5900, 5999))), ("ITA", ((3720, 3729), (3760, 3769), (3812, 3812))), ("ITB", ((1520, 1531),)), ("XOP", ((1300, 1330), (2911, 2911))), ("IYT", ((4000, 4599), (4700, 4799)))):
        if r(*z):
            return e
    return big


SEC = np.array([sector(int(s)) for s in SIC4]); FIN = np.array([finer(int(s), b) for s, b in zip(SIC4, SEC)])
x = pd.read_csv(LONG_ + "industry_etfs.csv.xz"); px = x.pivot(index="day", columns="etf", values="close"); dv = x.pivot(index="day", columns="etf", values="dividend").fillna(0).astype(float); er = ((px + dv) / px.shift(1) - 1).reindex(DATES).fillna(0)
for e in sorted(set(E_) | set(FIN)):
    assert px[e].dropna().index[0] < "2011-12-01", e
swap = lambda by: np.ascontiguousarray(np.stack([er[e].values for e in by], 1), np.float32); RE, RF = swap(SEC), swap(FIN); GONE0 = GONE; R0 = all_in.R; SPY0 = all_in.SPY


def etf_team(score, by=None, **k):
    """The same picks, but each stock earns what its ETF earned; no costs."""
    all_in.R = RE if by is None else by
    try:
        return team(score, cost=1e-12, **k)
    finally:
        all_in.R = R0


def in_sector(score, e, n=10, keep=30, **k):
    """Picks inside one industry; money without a pick sits in that industry's ETF, not in SPY (fixed Dec 28, 9pm: before, research at banks and utilities was mostly SPY)."""
    all_in.SPY = er[e].values.astype(np.float64)
    try:
        return team(np.where((SEC[cj] == e) & ON, score, np.nan), n=n, keep=keep, **k)
    finally:
        all_in.SPY = SPY0


def against(p, b, a, z):
    i, j = max(day(a) - 1 - A0, 0), min(day(z) - 1 - A0, len(p) - 1); q = 252 / (j - i); d = np.diff(np.log(p[i:j + 1])) - np.diff(np.log(b[i:j + 1])); k = len(d) // 63; y = d[:k * 63].reshape(k, 63).sum(1)
    return ((p[j] / p[i]) ** q - (b[j] / b[i]) ** q) * 100, y.mean() * 4 / (y.std() * 2) * (len(d) / 252) ** .5


H3 = (("2012-01-03", "2019-01-01"), ("2019-01-01", "2027-01-01"), ("2012-01-03", "2027-01-01")); g6 = lambda p, b: [v for a, z in H3 for v in against(p, b, a, z)]; line = lambda g: f"2012-18 {g[0]:+5.1f} ({g[1]:+.1f}) | 2019-26 {g[2]:+5.1f} ({g[3]:+.1f}) | all {g[4]:+5.1f} ({g[5]:+.1f})"
sec = SEC[cj]; print("stocks per ETF, usual day:", {e: int(np.median(((sec == e) & ON).sum(1))) for e in E_})
print("1 THE TEAMS WE HAVE, points a year (score)"); aw = c(full("managers", "average weight")); Hn = news_(); k20 = aw > .2; two = lambda a, b: together([a, b])
for n, s2 in (("combo", (S, RS)), ("combo + news + managers", tuple(np.where(k20, pct(z) + .25 * Hn, np.nan) for z in (S, RS)))):
    a = [team(z) for z in s2]; b = [etf_team(z) for z in s2]; f = [etf_team(z, RF) for z in s2]
    print(f"  {n:26} against SPY  {line(g6(two(*a), SP))}\n  {'':26} against own ETFs {line(g6(two(*a), two(*b)))} | narrower {line(g6(two(*a), two(*f)))}"); print(f"  {'':10} climb against own ETFs {line(g6(a[0], b[0]))}\n  {'':10} research against own ETFs {line(g6(a[1], b[1]))}")
# 2
X = {"research": RS, **N_}; OUT = [e for e in E_ if e != "XLK"]; ETF = {e: np.r_[1, np.cumprod(1 + er[e].values[A0 + 1:N])] for e in E_}; mean = lambda ps, w=None: np.r_[1, np.cumprod(1 + (np.array([p[1:] / p[:-1] - 1 for p in ps]) if w is None else np.array([p[1:] / p[:-1] - 1 for p in ps]) * w).__getattribute__("mean" if w is None else "sum")(0))]
inn = lambda x, e: np.where((sec == e) & ON, x, np.nan); TM = {(k, e): in_sector(x, e) for k, x in X.items() for e in E_}; B10 = mean([ETF[e] for e in OUT]); pool = lambda k: mean([TM[(k, e)] for e in OUT])
RND = [{e: in_sector(np.random.default_rng(i).random(M)[cj], e) for e in E_} for i in range(200)]; rp = np.array([g6(mean([q[e] for e in OUT]), B10) for q in RND]); print(f"2 POOLED, ten industries outside tech against their ten ETFs. Random picks: 2012-18 middle {np.median(rp[:, 0]):+.1f}, best 5% {np.quantile(rp[:, 0], .95):+.1f} | 2019-26 {np.median(rp[:, 2]):+.1f}, {np.quantile(rp[:, 2], .95):+.1f}"); rows = []
for k in X:
    g = g6(pool(k), B10); s_ = g6(pool(k), SP); per = [g6(TM[(k, e)], ETF[e]) for e in OUT]; rows.append((k, *g, (rp[:, 0] < g[0]).mean() * 100, (rp[:, 2] < g[2]).mean() * 100, sum(p[0] > 0 for p in per), sum(p[2] > 0 for p in per), s_[0], s_[2], g6(TM[(k, "XLK")], ETF["XLK"])[0], g6(TM[(k, "XLK")], ETF["XLK"])[2]))
o = pd.DataFrame(rows, columns=["number", "old", "old_score", "new", "new_score", "all", "all_score", "old_beats", "new_beats", "industries_ahead_old", "industries_ahead_new", "spy_old", "spy_new", "tech_old", "tech_new"]).round(1).sort_values("old_score", ascending=False); o.to_csv(os.path.join(HERE_, "own_etf_pooled.csv"), index=False); print(o.to_string(index=False))
full_ = [(e, k, *g6(TM[(k, e)], ETF[e])) for e in E_ for k in X]; f = pd.DataFrame(full_, columns=["etf", "number", "old", "old_score", "new", "new_score", "all", "all_score"]).round(2); f.to_csv(os.path.join(HERE_, "own_etf_each.csv"), index=False)
rr = {e: np.array([g6(q[e], ETF[e]) for q in RND]) for e in E_}; print("each industry: the best number of 2012-18, then 2019-26 | the best of 2019-26, back in 2012-18 | random picks middle")
for e in E_:
    z = f[f.etf == e]; a, b = z.loc[z.old_score.idxmax()], z.loc[z.new_score.idxmax()]; print(f"  {e:5} {a.number:40} {a.old:+5.1f} then {a.new:+5.1f} (beats {np.mean(rr[e][:, 2] < a.new):.0%} of random) | {b.number:40} {b.new:+5.1f}, before {b.old:+5.1f} | random {np.median(rr[e][:, 0]):+.1f} / {np.median(rr[e][:, 2]):+.1f}")
finds = o[(o.old > 0) & (o.new > 0) & (o.old_beats > 95) & (o.new_beats > 95)].number.tolist(); print("FINDS:", finds)
# 3
VV = np.where(ON, np.maximum(np.nan_to_num(np.load(BOX_ + "value.npy", mmap_mode="r")[D[:, None], cj]), 0), 0); sh = np.stack([np.where(sec == e, VV, 0).sum(1) for e in E_], 1); sh /= sh.sum(1, keepdims=True); W_ = np.zeros((len(E_), N - A0 - 1))
for i, t in enumerate(range(A0, N - 1)):
    W_[:, i] = sh[max(np.searchsorted(D, t, side="right") - 1, 0)]
for k in list(dict.fromkeys(finds + o.number.head(2).tolist() + ["the climb (as in the combo)", "research"])):
    p = mean([ETF["XLK"] if e == "XLK" else TM[(k, e)] for e in E_], W_); q = mean([TM[(k, e)] for e in E_], W_); t3, g3 = together([ST, RT, pool(k)]), g6(together([ST, RT, pool(k)]), SP); print(f"3 {k:36} weighted like the market, tech = XLK, against SPY {line(g6(p, SP))}\n  {'':36} tech picked too {line(g6(q, SP))} | third team {line(g3)}")
print("3 the ETFs themselves weighted like the market against SPY", line(g6(mean([ETF[e] for e in E_], W_), SP)), "| combo", line(g6(BASE, SP))); r3 = np.array([g6(together([ST, RT, mean([q[e] for e in OUT])]), SP) for q in RND]); print("  random third team score, best 5%:", np.quantile(r3[:, 1], .95).round(1), np.quantile(r3[:, 3], .95).round(1))
# 4
for k in list(dict.fromkeys(finds + o.number.head(2).tolist())):
    print("4 narrower ETFs:", k, line(g6(pool(k), mean([etf_team(inn(X[k], e), RF, n=10, keep=30) for e in OUT]))))
