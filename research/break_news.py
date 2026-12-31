"""Trying to break the news helper (Dec 28, 2026). THIS LIST WAS SAVED TO GITHUB BEFORE ANY OF IT WAS RUN.      python break_news.py        results: break_news.csv
FIXED BEFOREHAND: the helper exactly as found: rank of (named in stories last week, month, 3 months, year, averaged), a quarter as much say as the team's own rank, in both teams of the two-team combo; 30 stocks a team.
 1 GONE COMPANIES. The news counts so far only covered companies that still exist. gather/news_names.py counts everyone by one rule. Does it hold on 2018-26?
 2 YEARS NOBODY LOOKED AT. The same news index goes back to April 2013. Does it help from April 2014 (when a year of news is in) to the end of 2017? The one test that can't be lucky picking. BROKEN if the gain is zero or less.
 3 SWAPPED NEWS. Each company gets the news of another one of the same size tenth and industry, 200 times, all years. BROKEN if more than 5 in 100 do as well.
 4 A FEW LUCKY STOCKS. Without the 1, 5, 10 and 20 stocks that made it the most (the plain combo loses its own best ones too); without the 20 and 50 biggest companies; without tech (SIC 35, 36, 73); without 2020.
 5 SOMETHING ELSE IN DISGUISE. News left over after size, last year's climb, wildness and research are taken out (straight-line fit each day).
 6 OLD NEWS. 12 and 24 months old. If that works as well, it is lasting fame, not news.
 7 TIMING. Everything decided one day later; each of the 21 start days alone; the halves evened out on another day.
 8 LUCK OF THE SEARCH. The best of 882 made-up numbers against it; and the gain drawn again from its own quarters 10,000 times: how often is it above zero?
 9 OTHER STOCKS. The 1,001st to 2,000th biggest companies (0.15% and 0.5% a trade), where the helper was never tried."""
import os
import sys
os.environ.setdefault("ALLIN", "/tmp/allin/"); BIG = "next" not in sys.argv
import all_in
from all_in import *

HERE_ = os.path.dirname(os.path.abspath(__file__)); CIK_ = [str(c).lstrip("0") for c in meta["CIK"]]; SIC = meta["SIC"] // 100; rows = []
c = lambda x: np.where(np.isfinite(x), x, .5)


def counts():
    """Stories a day (trading day x column), counted on the first trading day after they appeared."""
    d = pd.read_csv(os.path.join(HERE_, "..", "data", "long", "news_named.csv.xz"), dtype={"cik": str, "day": str}); tot = d[d.cik == "all"].set_index("day").stories; d = d[d.cik != "all"]; day_ = d.day.str[:4] + "-" + d.day.str[4:6] + "-" + d.day.str[6:]
    has = {z.lstrip("0") for z in pd.read_csv(os.path.join(HERE_, "..", "data", "long", "news_names.csv"), dtype=str).cik}      # a company without any name to look for is unknown, not unnamed
    row = np.searchsorted(DATES, day_, side="right"); k = {x: i for i, x in enumerate(sorted(set(CIK_)))}; d["r"], d["c"] = row, d.cik.str.lstrip("0").map(k); d = d[(d.r < N) & d.c.notna()]
    x = np.zeros((N, len(k)), np.float32); np.add.at(x, (d.r.values, d.c.values.astype(int)), d.stories.values); return np.cumsum(x, 0, dtype=np.float64), np.array([k[z] for z in CIK_]), np.array([z in has for z in CIK_]), min(DATES[min(row.min(), N - 1)], DATES[-1])


PAPERS = {"1120193", "71691"}          # Nasdaq and the New York Times: nearly every story that "names" them means the index or quotes the paper (added Dec 30, 2026, as in collector/slow.py)
CUM, AT, HAS, FIRST = counts(); f0 = day(FIRST); HAS = HAS & ~np.isin(CIK_, list(PAPERS)); V_ = np.load(BOX_ + "value.npy", mmap_mode="r"); BIG_ = np.stack([(lambda v: np.argsort(np.argsort(-v)) < 300)(np.where(ON[i], V_[D[i], np.maximum(COL[i], 0)], -1)) for i in range(len(D))])          # a giant with less than a story a month has a name the source can't read (AT&T, 3M): unknown, not "never in the news"; print("news from", FIRST, flush=True)


def news_(late=0, swap=None):
    """Average rank of the four windows; before a year of news is in, only the windows that fit; .5 before any."""
    t = np.maximum(D - late, 0); j = COL if swap is None else swap; col, known = AT[np.maximum(j, 0)], HAS[np.maximum(j, 0)]; out, n = np.zeros(COL.shape, np.float32), np.zeros((len(D), 1)); y_ = np.maximum(t - 250, 0); known = known & ~(BIG_ & (t - 250 >= f0)[:, None] & (CUM[t[:, None], col] - CUM[y_[:, None], col] < 12)) if swap is None else known
    for w in (5, 21, 63, 250):
        ok = (t - w >= f0)[:, None]; v = CUM[t[:, None], col] - CUM[np.maximum(t - w, 0)[:, None], col]; out += np.where(ok, c(pct(np.where(known, v, np.nan))), 0); n += ok
    return np.where(ON, np.where(n > 0, out / np.maximum(n, 1), .5), .5)


def go(h, w=.25, ban=None, s=(S, RS), share=None, **k):
    return together([team(np.where(ban if ban is not None else ON, pct(np.where(ban, z, np.nan) if ban is not None else z) + w * h, np.nan), **k) for z in s])


SPANS = (("2014-04-01", "2018-01-02"), ("2018-01-02", "2023-01-01"), ("2023-01-01", "2027-01-01"), ("2014-04-01", "2027-01-01"))


def tell(name, p, b):
    """The account with the helper against the same account without it."""
    r = [name]
    for x, y in SPANS:
        (e, s), (e0, s0) = grade(p, x, y), grade(b, x, y); r += [e0, e, s0, s]
    w = lambda q: (lambda l: (l[252:] - l[:-252]).min() * 100)((np.log(q) - np.log(SP))[day("2014-04-01") - A0:]); r += [w(b), w(p)]; rows.append(r)
    print(f"{name:60} 2014-17 {r[1]:+5.1f} > {r[2]:+5.1f} | 2018-22 {r[5]:+5.1f} > {r[6]:+5.1f} | 2023-26 {r[9]:+5.1f} > {r[10]:+5.1f} | all {r[13]:+5.1f} > {r[14]:+5.1f} (score {r[15]:.1f} > {r[16]:.1f}) | worst 12 months {r[17]:+.0f} > {r[18]:+.0f}", flush=True)


if __name__ == "__main__":
    H = news_(); zero = 0 * H; plain = go(zero)
    if not BIG:
        tell("9 the 1,001st to 2,000th biggest", go(H), plain); tell("9 the same, 0.5% a trade", go(H, cost=.005), go(zero, cost=.005))
        old = pd.read_csv(os.path.join(HERE_, "break_news.csv")); pd.concat([old[~old.iloc[:, 0].str.startswith("9 ")], pd.DataFrame(rows, columns=old.columns).round(2)]).to_csv(os.path.join(HERE_, "break_news.csv"), index=False); sys.exit()
    HP = go(H); tell("1+2 everyone's news, also the gone ones", HP, plain)
    # 4
    V_ = np.where(ON, np.load(BOX_ + "value.npy", mmap_mode="r")[D[:, None], np.maximum(COL, 0)], np.nan); big = pd.DataFrame(-V_).rank(axis=1).values

    def helped(h, k):
        """The k stocks without which the account would have made least less: what each added, by weight x return, roughly."""
        g = np.zeros(M)
        for z in (S, RS):
            s = pct(z) + .25 * h; o = np.argsort(-np.where(np.isfinite(s), s, -9), 1)[:, :30]
            for i in range(0, len(D) - 7, 7):
                if DATES[D[i]] >= "2014-04-01":
                    j = COL[i, o[i]]; e = D[min(i + 7, len(D) - 1)]; g[j] += np.log(np.prod(1 + R[D[i] + 1:e + 1, j], 0) / np.prod(1 + SPY[D[i] + 1:e + 1]))
        return set(np.argsort(-g)[:k])
    for k in (1, 5, 10, 20):
        a, b = helped(H, k), helped(zero, k); print("   ", k, "best with news:", [meta["SYM"][j] for j in a][:10], "| without:", [meta["SYM"][j] for j in b][:10])
        tell(f"4 without its {k} best stocks", go(H, ban=ON & ~np.isin(COL, list(a))), go(zero, ban=ON & ~np.isin(COL, list(b))))
    for k in (20, 50):
        tell(f"4 without the {k} biggest companies", go(H, ban=ON & (big > k)), go(zero, ban=ON & (big > k)))
    te = np.isin(SIC[np.maximum(COL, 0)], (35, 36, 73)); tell("4 without tech", go(H, ban=ON & ~te), go(zero, ban=ON & ~te))
    q = np.array([d_[:4] == "2020" for d_ in DATES[A0:]]); cut = lambda p: np.cumprod(np.r_[1, np.where(q[1:len(p)], SP[1:] / SP[:-1], p[1:] / p[:-1])]); tell("4 without 2020 (SPY held that year)", cut(HP), cut(plain))
    # 5
    lv = np.cumsum(np.log1p(np.clip(R, -.9, 3)), 0, dtype=np.float64); yr = lv[D] - lv[np.maximum(D - 252, 0)]; wild = np.stack([R[max(t - 126, 0):t + 1].std(0) for t in D]); cj = np.maximum(COL, 0); other = [c(pct(np.take_along_axis(x, cj, 1))) for x in (yr, wild)] + [c(pct(V_)), c(RS)]; left = np.full(H.shape, .5)
    for i in range(len(D)):
        g = ON[i]; X = np.c_[np.ones(g.sum()), np.stack([o[i, g] for o in other], 1)]; b = np.linalg.lstsq(X, H[i, g], rcond=None)[0]; left[i, g] = H[i, g] - X @ b
    known = (D - 5 >= f0)[:, None]; tell("5 news after size, climb, wildness, research are taken out", go(np.where(known, c(pct(left)), .5)), plain)
    # 6
    for k in (1, 3, 12, 24):
        tell(f"6 news {k} months older", go(news_(21 * k)), plain)
    # 7
    lag = lambda x: np.vstack([x[:1], x[:-1]]); late = lambda z: z                                              # one day later: ranks of the day before, for the same stocks
    S1, R1 = small(np.vstack([np.load(BOX_ + "strength.npy")[:1], np.load(BOX_ + "strength.npy")[:-1]])), small(np.vstack([np.load(BOX_ + "research.npy")[:1], np.load(BOX_ + "research.npy")[:-1]])); tell("7 decided a day earlier than bought", go(news_(1), s=(S1, R1)), go(zero, s=(S1, R1)))
    # 8
    lr = (np.diff(np.log(HP)) - np.diff(np.log(plain)))[day("2014-04-01") - A0:]; q_ = lr[:len(lr) // 63 * 63].reshape(-1, 63).sum(1); rng = np.random.default_rng(1); bs = rng.choice(q_, (10000, len(q_))).mean(1) * 400; print(f"8 gain a year {q_.mean() * 400:+.1f}, drawn again: 90% between {np.quantile(bs, .05):+.1f} and {np.quantile(bs, .95):+.1f}, above zero {np.mean(bs > 0):.1%}")
    # 3
    dec = np.minimum((np.nan_to_num(pct(V_)) * 10).astype(int), 9); grp = SIC[cj] // 10 * 100 + dec; res = []
    for sd in range(200):
        r = np.random.default_rng(sd); key = r.random(M); sw = np.zeros_like(COL)
        for i in range(len(D)):                                                                                # the same swap all along as long as the group stays together
            g = np.where(ON[i])[0]; a = g[np.lexsort((COL[i, g], grp[i, g]))]; b = g[np.lexsort((key[COL[i, g]], grp[i, g]))]; sw[i, a] = COL[i, b]
        p = go(news_(swap=sw)); res.append([v for x, y in SPANS for v in grade(p, x, y)])
    res = np.array(res); me = [v for x, y in SPANS for v in grade(HP, x, y)]
    for i, n in enumerate(("2014-17", "2018-22", "2023-26", "all")):
        print(f"3 swapped news, {n}: middle {np.median(res[:, 2 * i]):+.1f}, best 5% {np.quantile(res[:, 2 * i], .95):+.1f}, real {me[2 * i]:+.1f}, beats {np.mean(res[:, 2 * i] < me[2 * i]):.0%} | score middle {np.median(res[:, 2 * i + 1]):.1f}, best 5% {np.quantile(res[:, 2 * i + 1], .95):.1f}, real {me[2 * i + 1]:.1f}, beats {np.mean(res[:, 2 * i + 1] < me[2 * i + 1]):.0%}")
    top = []
    for i in range(882):
        z = c(feature(all_in.made_up(5000 + i))); top.append(grade(go(np.where(known, z, .5)), *SPANS[3]))
    top = np.array(top); m = grade(HP, *SPANS[3]); print(f"8 best of 882 made-up numbers: {top[:, 0].max():+.1f} a year, score {top[:, 1].max():.1f}; the news: {m[0]:+.1f}, {m[1]:.1f}")
    pd.DataFrame(rows, columns=["name"] + [f"{b}_{a}" for a in ("2014_17", "2018_22", "2023_26", "all") for b in ("points_without", "points_with", "score_without", "score_with")] + ["worst12_without", "worst12_with"]).round(2).to_csv(os.path.join(HERE_, "break_news.csv"), index=False)
