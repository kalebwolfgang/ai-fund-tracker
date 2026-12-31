"""The third team: what people who USE the products already know (Kaleb's idea, Dec 28, 2026). WRITTEN AND SAVED TO GITHUB BEFORE THE DATA HAD ARRIVED.      python talk.py ask | features | test | team | nvidia        results: talk_*.csv

WHO: developers and tech people (Hacker News, different writers a month who name the company) and scientists (life-science papers that name it in their methods). Every company of the 17-year set, by a mechanical name rule (gather/company_names.py).
EVERYDAY WORDS OUT: a name counts only if tech people write it with a capital 70% of the time or more (Target, Gap, Match drop out by themselves). More in good_names().
TIMING: a month of posts counts from the day after it ends; a quarter of papers from 90 days after it ends (papers are indexed late). Counts are shares of all writers or all papers, so a growing site doesn't look like growing interest.
NUMBERS for each source, for companies with 12 or more writers in the last 12 months (20 or more papers in the last four quarters):
  level; level for its size (rank of level less rank of market value); growth 3m = last 3 months against the 12 before; growth year = last 12 months against the 12 before; speeding up = growth of the last 6 months against the 6 before, less the same a year ago
  EARLY = growth year in the best fifth, while the stock has not beaten SPY by more than 10% in a year and sales are not yet growing faster than a year ago
QUESTIONS, in this order:
 (1) THE BUSINESS. Does growing talk go with faster sales a year later, beyond what sales growth today already says? (link with next year's sales growth, both cleared of today's growth and size)
 (2) THE STOCK. Link with the later return against similar stocks (3 months, 1 year), older half and newer half, all and the 1,000 biggest; and the best tenth.
 (3) THE TEAM. The 30 best on the average of the growth ranks and level for size of both sources (whichever a company has), 1,500 biggest, 2012-18 and 2019-26; alone, and as a third team next to strength and research.
     Controls: 20 random teams from the same talked-about companies; QQQ.
It is worth keeping if (2) points the same way in both halves with SURE of 2 or more in each, OR the third team lifts the two-team account's score in both spans by more than 18 of the 20 random teams do.
 (4) NVIDIA, last and only to look: what did the numbers show, and when?"""
import sys
from all_buckets import *

LONGD = LONG
yr = YEAR[DAYS]
NAMES = pd.read_csv(LONGD + "names.csv", dtype={"cik": str})
hn = lambda: pd.read_csv(LONGD + "hn_names.csv.xz")


def good_names():
    h = hn(); t = h.pivot_table(index="name", columns="form", values="people", aggfunc="sum").fillna(0)
    t["share"] = t.Upper / (t.Upper + t.lower)
    n = NAMES.merge(t, left_on="name", right_index=True, how="left")
    # Changed Dec 28, 2026, 3pm, after seeing the names and before any result: "health in", "power of" and "California" had come through. Now EVERY name must be written with a capital 70% of the time; a name tech people never used is kept
    # if it has 2 or 3 words and none of them is a small word; and a shortened name (Boston for Boston Therapeutics) only if it isn't used more than 300 times as often as the whole one (Tesla for Tesla Motors passes).
    small = {"in", "of", "at", "on", "be", "is", "to", "for", "as", "by", "it", "we", "my", "no", "up", "all", "new", "t", "s"}
    n["ok"] = np.where(n.share.isna(), (n.words >= 2).values & np.array([not (set(x.split()) & small) for x in n.name]), n.share >= .7)
    whole = n[n.how == "whole"].groupby("cik").Upper.max(); u = n.Upper.fillna(0) / (n.cik.map(whole).fillna(0) + 1)
    n["ok"] &= (n.how != "without its general word") | (u <= 300)
    return n


def ask():
    """Which names to ask the paper index by quarter."""
    n, a = good_names(), pd.read_csv(LONGD + "paper_all_years.csv")
    n = n.merge(a, on="name"); q = n[(n.papers >= 60) & n.ok]
    print(len(q), "names to ask; most:", q.sort_values("papers", ascending=False)[["name", "papers", "share"]].head(40).to_string(index=False)); q[["name"]].drop_duplicates().to_csv(LONGD + "paper_ask.csv", index=False)


def wide(c, name, per, val):
    """Company x period table: the most used good name of each company."""
    n = good_names(); n = n[n.ok]
    c = c[c[name].isin(set(n.name))]
    tot = c.groupby(name)[val].sum()
    n = n.assign(tot=n.name.map(tot)).dropna(subset=["tot"]).sort_values("tot", ascending=False).drop_duplicates("cik")
    t = c.pivot_table(index=per, columns=name, values=val, aggfunc="sum")
    return t.reindex(columns=n.name).set_axis(n.cik.values, axis=1).fillna(0)


def put(tab, x):
    """Company columns to the lab's stock columns."""
    out = np.full((len(DAYS), M), np.nan, np.float32); at = {c: i for i, c in enumerate(tab.columns)}
    for j, c in enumerate(CIK):
        if c in at:
            out[:, j] = x[:, at[c]]
    return out


def features():
    T, V = table(), value()[DAYS]
    h = pd.read_csv(LONGD + "hn_talk.csv.xz", keep_default_na=False); months = pd.read_csv(LONGD + "hn_talk_months.csv").set_index("month")
    sys.path.insert(0, ".."); from collector.slow import talkers          # since Dec 30, 2026 (11pm) with the names people really use, and the same function as the live job
    a = talkers(h, months.index, pd.read_csv(LONGD + "talk_names.csv", dtype={"cik": str}, keep_default_na=False)); tot = months.people.values[:, None]
    p = pd.read_csv(LONGD + "paper_names.csv.xz"); pt = pd.read_csv(LONGD + "paper_totals.csv").set_index("quarter"); pt = pt[pt.papers_the > 0]
    b = wide(p, "name", "quarter", "papers").reindex(pt.index).fillna(0); ptot = pt.papers_the.values[:, None]
    lastm = np.array([np.searchsorted(a.index.values, DATES[d][:7]) - 1 for d in DAYS])                       # the newest month that is over
    qend = np.array([(pd.Period(q, "Q").end_time + pd.Timedelta(days=90)).strftime("%Y-%m-%d") for q in pd.PeriodIndex([q.replace("-", "") for q in b.index], freq="Q").astype(str)])
    lastq = np.array([np.searchsorted(qend, DATES[d], side="right") - 1 for d in DAYS])
    F = {}
    for nm, X, tt, last, y, need in (("dev", a.values, tot, lastm, 12, 12), ("sci", b.values, ptot, lastq, 4, 20)):
        cx, ct = np.cumsum(np.r_[np.zeros((1, X.shape[1])), X], 0), np.cumsum(np.r_[[[0.]], tt], 0)

        def share(k, back=0):
            e = last + 1 - back; ok = e - k >= 0; e0 = np.maximum(e, 0); s = np.maximum(e0 - k, 0)
            n = cx[e0] - cx[s]; d = ct[e0] - ct[s]
            return np.where(ok[:, None], (n + .5) / np.maximum(d, 1), np.nan), np.where(ok[:, None], n, np.nan)
        yearn = share(y)[1]; enough = yearn >= need
        g = lambda k1, k2, b=0: np.log(share(k1, b)[0] / share(k2, b + k1)[0])
        lev = np.log(share(y)[0]); q = max(y // 4, 1); h2 = y // 2
        f = {"level": lev, "growth 3m": g(q, y), "growth year": g(y, y), "speeding up": g(h2, h2) - g(h2, h2, y)}
        tab = a if nm == "dev" else b
        for k, x in f.items():
            F[f"{nm} {k}"] = ranks(put(tab, np.where(enough, x, np.nan)))
        L, Vr = F[f"{nm} level"], ranks(np.where(np.isfinite(F[f"{nm} level"]), V, np.nan)); F[f"{nm} level for its size"] = ranks(L - Vr)
    both = lambda k: np.nanmean(np.stack([F["dev " + k], F["sci " + k]]), 0)
    F["both growth year"] = both("growth year"); F["both growth 3m"] = both("growth 3m")
    cum = np.cumsum(LR, 0, dtype=np.float64); s = np.cumsum(np.log1p(SPY)); climb = cum[DAYS] - cum[np.maximum(DAYS - 252, 0)] - (s[DAYS] - s[np.maximum(DAYS - 252, 0)])[:, None]
    g_ = lambda k: np.array(T[k][DAYS], np.float32); sales, before = g_("q_revenue") / g_("q_revenue_ago"), g_("q_revenue_before") / g_("q_revenue_before_ago")
    quiet = (climb < .1) & ~(sales > before + .03)
    F["EARLY"] = np.where(np.isfinite(F["both growth year"]), F["both growth year"] * quiet, np.nan).astype(np.float32)
    F["TEAM"] = np.nanmean(np.stack([F["both growth year"], F["both growth 3m"], both("level for its size")]), 0)
    np.savez("/tmp/talk.npz", **F)
    print("companies with numbers on a usual day:", {k: int(np.isfinite(x[100:]).sum(1).mean()) for k, x in F.items()})


def test():
    F = dict(np.load("/tmp/talk.npz")); T, V = table(), value()[DAYS]; rows = []
    rev = np.array(T["revenue"][DAYS], np.float32); ago = np.array(T["revenue_ago"][DAYS], np.float32)
    nxt = np.stack([np.array(T["revenue"][min(d + 252, N - 1)]) if d + 252 < N else np.full(M, np.nan) for d in DAYS])
    ok = (CELL[DAYS] >= 0) & (rev > 5e7) & (ago > 5e7); now_, later_ = np.where(ok, np.log(rev / ago), np.nan), np.where(ok & (nxt > 0), np.log(nxt / rev), np.nan)
    order = (-np.where(CELL[DAYS] >= 0, np.nan_to_num(V), -1)).argsort(1).argsort(1); top = order < 1000

    def clear(x, others):
        """What is left of x's rank after a straight line on the others' ranks, day by day."""
        out = np.full_like(x, np.nan, dtype=np.float64)
        for t in range(len(x)):
            g = np.isfinite(x[t]) & np.all([np.isfinite(o[t]) for o in others], 0)
            if g.sum() >= 60:
                r = lambda z: pd.Series(z[t, g]).rank(pct=True).values
                A_ = np.c_[np.ones(g.sum()), *[r(o) for o in others]]; y = r(x); out[t, g] = y - A_ @ np.linalg.lstsq(A_, y, rcond=None)[0]
        return out

    def lk(x, y, h, need=60):
        c = np.full(len(x), np.nan)
        for t in range(len(x)):
            g = np.isfinite(x[t]) & np.isfinite(y[t])
            if g.sum() >= need and x[t, g].std() > 0:
                c[t] = pd.Series(x[t, g]).rank().corr(pd.Series(y[t, g]).rank())
        i = np.where(np.isfinite(c))[0]
        if len(i) < 40:
            return [np.nan] * 6
        m = i[len(i) // 2]; return [*tval(c, h), *tval(c[:m], h), *tval(c[m + h // 21:], h)]
    print("(1) THE BUSINESS: link with next year's sales growth, cleared of today's growth and size | (2) THE STOCK")
    for k, x in F.items():
        b = lk(clear(x, [now_, V]), clear(later_, [now_, V]), 252)
        line = f"{k:26} sales next year {b[0]:+.3f} ({b[1]:+.1f}; {b[2]:+.3f}/{b[4]:+.3f})"
        rows.append(dict(number=k, question="sales next year", link=b[0], sure=b[1], old=b[2], old_sure=b[3], new=b[4], new_sure=b[5]))
        for nm, i, h in (("3m", 2, 63), ("1y", 4, 252)):
            for who, w in (("all", None), ("top 1,000", top)):
                y = LATER[i][DAYS]; xx = x if w is None else np.where(w, x, np.nan); r = lk(xx, y, h)
                q = pd.DataFrame(np.where(np.isfinite(y), xx, np.nan)).rank(axis=1, pct=True).values > .9; e = np.array([np.nanmean(y[t][q[t]]) - np.nanmean(y[t][np.isfinite(xx[t])]) if q[t].sum() >= 5 else np.nan for t in range(len(DAYS))]); te = tval(e, h)
                line += f" | {who} {nm} {r[0]:+.3f} ({r[1]:+.1f}; {r[2]:+.3f}/{r[4]:+.3f}) best tenth {te[0] * 100:+.1f}% ({te[1]:+.1f})"
                rows.append(dict(number=k, question=f"stock {nm}, {who}", link=r[0], sure=r[1], old=r[2], old_sure=r[3], new=r[4], new_sure=r[5], tenth=te[0] * 100, tenth_sure=te[1]))
        print(line, flush=True)
    pd.DataFrame(rows).round(4).to_csv(os.path.join(HERE, "talk_links.csv"), index=False)


def team():
    F = dict(np.load("/tmp/talk.npz")); V = value()[DAYS]; order = (-np.where(CELL[DAYS] >= 0, np.nan_to_num(V), -1)).argsort(1).argsort(1); PF = files("prices"); rows = []
    parts = (("new", "2019-01-02", N - 1), ("old", "2012-01-03", day("2018-12-31")))

    def run_(x, n=1000, off=(0, 7, 14)):
        p_ = pd.DataFrame(np.where(order < n, x, np.nan)).rank(axis=1, pct=True).values; full = np.full((N, M), np.nan, np.float32)
        for i, t in enumerate(DAYS):
            full[t:DAYS[i + 1] if i + 1 < len(DAYS) else N] = p_[i]
        return {k: np.mean([account(full, day(a), off=o, end=e) for o in off], 0) for k, a, e in parts}

    def together(ps):
        out = {}
        for k in ("new", "old"):
            r = np.array([np.r_[0, p[k][1:] / p[k][:-1] - 1] for p in ps]); w = np.ones(len(ps)) / len(ps); v = [1.]
            for t in range(1, r.shape[1]):
                w = w * (1 + r[:, t]); v.append(w.sum())
                if t % 63 == 0:
                    w = np.full(len(ps), w.sum() / len(ps))
            out[k] = np.array(v)
        return out

    def tell(name, P, quiet=False):
        g = {k: grade(P[k], day(a)) for k, a, e in parts}; a, b = g["old"], g["new"]
        if not quiet:
            print(f"{name:44} 2012-18 {a['all']:+5.1f}, won {a['won']} of {a['years']}, score {a['score']:+.1f} | 2019-26 {b['all']:+5.1f}, won {b['won']} of {b['years']}, score {b['score']:+.1f}, worst 12 months {b['worst12']:+.0f} | " + " ".join(f"{str(k)[2:]}:{v:+.0f}" for k, v in {**a["by"], **b["by"]}.items()), flush=True)
            rows.append(dict(name=name, old=a["all"], old_won=a["won"], old_score=a["score"], new=b["all"], new_won=b["won"], new_score=b["score"], worst12=b["worst12"]))
        return g
    S = run_(np.nanmean(np.stack([PF[k] for k in ("year without the last month", "last 6 months", "above its 200 days")]), 0)); RS = run_(files("results")["research against price"])
    W = run_(F["TEAM"], 1500)
    tell("strength / research (two teams)", together([S, RS])); tell("TALK team alone", W); main = tell("strength / research / TALK", together([S, RS, W]))
    for k in ("both growth year", "dev growth year", "sci growth year", "dev level for its size", "EARLY"):
        tell("only " + k, run_(F[k], 1500))
    has = np.isfinite(F["TEAM"]); c = []
    for i in range(20):
        r = run_(np.where(has, np.random.default_rng(i).random((1, M)), np.nan), 1500, (0, 10)); a, b = tell("", r, True), tell("", together([S, RS, r]), True); c.append((a["old"]["all"], a["new"]["all"], b["old"]["score"], b["new"]["score"], b["old"]["all"], b["new"]["all"]))
    c = np.array(c)
    print(f"20 random teams of talked-about companies: alone 2012-18 {np.median(c[:, 0]):+.1f} (best {c[:, 0].max():+.1f}), 2019-26 {np.median(c[:, 1]):+.1f} (best {c[:, 1].max():+.1f}) | as third team: score {np.median(c[:, 2]):.1f} / {np.median(c[:, 3]):.1f}; TALK beats {int((c[:, 2] < main['old']['score']).sum())} of 20 in 2012-18 and {int((c[:, 3] < main['new']['score']).sum())} of 20 in 2019-26")
    pd.DataFrame(rows).round(2).to_csv(os.path.join(HERE, "talk_team.csv"), index=False)


def nvidia():
    F = dict(np.load("/tmp/talk.npz")); cum = np.cumsum(np.log1p(returns()), 0, dtype=np.float64)
    j = [i for i in np.where(CO.symbol.values == "NVDA")[0] if np.isfinite(PRICE[:, i]).sum() > 1000][0]
    for i in range(0, len(DAYS), 6):
        d = DAYS[i]; print(DATES[d], {k: round(float(F[k][i, j]), 2) for k in ("dev level", "dev growth year", "sci growth year", "TEAM", "EARLY") if np.isfinite(F[k][i, j])}, "a year later", f"{np.expm1(cum[min(d + 253, N - 1), j] - cum[d + 1, j]):+.0%}")


if __name__ == "__main__":
    {"ask": ask, "features": features, "test": test, "team": team, "nvidia": nvidia}[sys.argv[1]]()
