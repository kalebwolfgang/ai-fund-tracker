"""How well can we call the next earnings report? (Kaleb's idea, Dec 29, 2026.) PLAN SAVED BEFORE ANY RUN.   python predict_report.py
We have no Wall Street estimates, so two things we do have:
 A  BEAT = sales against the company's OWN forecast from the report before (the companies read so far that give one in dollars). Guessing "it beats" is easy, because most always beat, so the real question is by how much, and whether it beats by MORE than its usual (middle of its last 8).
 B  JUMP = the first day's move against SPY, for all 50 companies in the return map, 2002 to 2026.
What may be used, all known the evening before the report: its usual beat, its last beat, its last mood and whether that was weaker than usual, its last sales growth against its usual, what its forecast means for growth, the stock's 3 months and year before (to the day before),
its last jump and the average of its last 4, and THE GROUP: how the other companies that reported in the 45 days before did against their own usual (beats, or jumps).
How: a plain straight-line fit, made again for every year from the years before it only (first test year 2012 for B, 2014 for A). Judged by: right how often, how far off, against the simple guesses, and against the same thing with the guesses shuffled (500 times)."""
from side_by_side import *
warn = np.seterr(all="ignore"); rng = np.random.default_rng(3)


def fit(d, feats, y, first, last=2026, k=20.):
    """Past-only guesses, year by year; missing facts count as average."""
    out = pd.Series(np.nan, d.index); yr = d.filed.str[:4].astype(int)
    for n in range(first, last + 1):
        a, b = d[(yr < n) & d[y].notna()], d[yr == n]
        if len(a) < 60 or not len(b): continue
        m, s = a[feats].mean(), a[feats].std().replace(0, 1); X = ((a[feats] - m) / s).clip(-3, 3).fillna(0).to_numpy(); Z = ((b[feats] - m) / s).clip(-3, 3).fillna(0).to_numpy(); t = a[y].clip(*a[y].quantile([.02, .98])); w = np.linalg.solve(X.T @ X + k * np.eye(len(feats)), X.T @ (t - t.mean())); out[b.index] = t.mean() + Z @ w
    return out


def group(d, col, days=45):
    """Average of the other companies in the days before, at least 3."""
    t = pd.to_datetime(d.filed).to_numpy(); v = d[col].to_numpy(float); w = d.ticker.to_numpy(); o = np.full(len(d), np.nan)
    for i in range(len(d)):
        k = (t < t[i]) & (t >= t[i] - np.timedelta64(days, "D")) & (w != w[i]) & np.isfinite(v)
        if k.sum() >= 3: o[i] = v[k].mean()
    return o


def luck(p, y, n=500):
    r = np.array([((rng.permutation(p) > 0) == (y > 0)).mean() for _ in range(n)]); return 100 * (r >= ((p > 0) == (y > 0)).mean()).mean()


if __name__ == "__main__":
    x = load().sort_values(["ticker", "filed"]).reset_index(drop=True); g = x.groupby("ticker"); x["beat"] = x.beat.where(x.beat.abs() <= 30); x["usual"] = g.beat.transform(lambda s: s.shift(1).rolling(8, min_periods=4).median()); x["extra"] = x.beat - x.usual
    for a, b in (("beat", "last_beat"), ("extra", "last_extra"), ("tone", "last_tone"), ("words weaker", "last_weaker"), ("jump_vs_spy", "last_jump")): x[b] = g[a].shift(1)
    x["last_speed"] = g.growth.shift(1) - g.growth_usual.shift(1); x["asks"] = g.promised_growth.shift(1) - g.growth.shift(1); x = x.sort_values("filed").reset_index(drop=True); x["peers"] = group(x, "extra"); x["peer_jumps"] = group(x, "jump_vs_spy")
    a = x[x.extra.notna()].copy(); F = ["last_extra", "last_beat", "last_tone", "last_weaker", "last_speed", "asks", "3m_before_vs_spy", "year_before_vs_spy", "last_jump", "peers", "peer_jumps"]
    print("A BEATS ITS OWN FORECAST:", a.ticker.nunique(), "companies,", len(a), "reports", a.filed.min()[:7], a.filed.max()[:7]); print(f"   beats {100 * (a.beat > 0).mean():.0f}% of the time, usually by {a.beat.median():.1f}%"); print(a.groupby("ticker").beat.agg(["count", "median", lambda s: 100 * (s > 0).mean(), "std"]).round(1).to_string())
    a["guess"] = fit(a, F, "extra", 2014); t = a[a.guess.notna()]
    for n, q in (("2014-26", t), ("2014-19", t[t.filed < "2020"]), ("2020-26", t[t.filed >= "2020"])):
        print(f"   {n}: {len(q)} reports | will it beat? always yes {100 * (q.beat > 0).mean():.0f}%, ours {100 * (((q.usual + q.guess) > 0) == (q.beat > 0)).mean():.0f}% | by how much, usual miss: guess 0 {q.beat.abs().mean():.2f}, its usual beat {q.extra.abs().mean():.2f}, ours {(q.extra - q.guess).abs().mean():.2f} | more than usual? right {100 * ((q.guess > 0) == (q.extra > 0)).mean():.0f}% (more than usual happens {100 * (q.extra > 0).mean():.0f}%), luck as good {luck(q.guess.to_numpy(), q.extra.to_numpy()):.0f}% | link {q.guess.corr(q.extra, method='spearman'):+.2f}")
    q = t[t.guess.abs() >= t.guess.abs().quantile(.75)]; print(f"   its surest quarter of guesses: right {100 * ((q.guess > 0) == (q.extra > 0)).mean():.0f}% of {len(q)}"); print("   each fact alone, link with beating by more than usual (all years):", {f: round(a[f].astype(float).corr(a.extra, method="spearman"), 2) for f in F}); print("   does a bigger beat move the stock? link of extra beat with the jump:", round(a.extra.corr(a.jump_vs_spy, method="spearman"), 2))
    r = pd.read_csv(ROOT + "/data/labels/report_returns.csv").sort_values(["ticker", "filed"]); g = r.groupby("ticker"); r["last"] = g.jump_vs_spy.shift(1); r["last4"] = g.jump_vs_spy.transform(lambda s: s.shift(1).rolling(4, min_periods=3).mean()); r["size"] = g.jump_vs_spy.transform(lambda s: s.abs().shift(1).rolling(8, min_periods=4).mean()); r = r.sort_values("filed").reset_index(drop=True); r["peers"] = group(r, "jump_vs_spy"); G = ["last", "last4", "3m_before_vs_spy", "year_before_vs_spy", "peers", "size"]; r["guess"] = fit(r, G, "jump_vs_spy", 2012); t = r[r.guess.notna() & r.jump_vs_spy.notna()]
    print("\nB THE FIRST DAY'S JUMP:", r.ticker.nunique(), "companies,", len(r), "reports")
    for n, q in (("2012-26", t), ("2012-18", t[t.filed < "2019"]), ("2019-26", t[t.filed >= "2019"])):
        s = q[q.guess >= q.guess.quantile(.9)]; w = q[q.guess <= q.guess.quantile(.1)]; print(f"   {n}: {len(q)} | up or down right {100 * ((q.guess > 0) == (q.jump_vs_spy > 0)).mean():.0f}% (up happens {100 * (q.jump_vs_spy > 0).mean():.0f}%), luck as good {luck(q.guess.to_numpy(), q.jump_vs_spy.to_numpy()):.0f}% | link {q.guess.corr(q.jump_vs_spy, method='spearman'):+.2f} | best tenth of guesses {s.jump_vs_spy.mean():+.1f}, worst tenth {w.jump_vs_spy.mean():+.1f} | usual size of a jump {q.jump_vs_spy.abs().mean():.1f}, how big it will be: link {q['size'].corr(q.jump_vs_spy.abs(), method='spearman'):+.2f}")
    print("   each fact alone:", {f: round(r[f].corr(r.jump_vs_spy, method="spearman"), 2) for f in G})
    m = x[x.jump_vs_spy.notna()].copy(); m["guess"] = fit(m, F, "jump_vs_spy", 2012); q = m[m.guess.notna()]; print(f"   the {m.ticker.nunique()} companies read by hand, with their words too: {len(q)} reports, right {100 * ((q.guess > 0) == (q.jump_vs_spy > 0)).mean():.0f}% (up {100 * (q.jump_vs_spy > 0).mean():.0f}%), link {q.guess.corr(q.jump_vs_spy, method='spearman'):+.2f}, luck as good {luck(q.guess.to_numpy(), q.jump_vs_spy.to_numpy()):.0f}%")
