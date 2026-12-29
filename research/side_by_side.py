"""The five clues, company by company, and all together. python side_by_side.py   -> data/labels/clues_by_company.csv
Apple and Alphabet are where the clues came from, so the totals leave them out: the other companies are the real test (their plan was fixed first, cards.py).
'own' takes away each company's own average year, so a company that simply rose a lot can't carry a clue."""
from cards import *

C = ["words weaker", "worry", "headline weaker", "thin beat", "forecast drop", "slower"]; Y = "1y_vs_spy"


def load():
    out = []
    for p in sorted(glob.glob(ROOT + "/data/labels/report_cards/*.csv")):
        x = pd.read_csv(p); t = os.path.basename(p)[:-4]; x["ticker"] = t
        if t == "GOOGL": x["words weaker"] = (x.tone < x.tone_usual).where(x.tone_usual.notna()); x["slower"] = x["slower"].where(x.growth_usual.notna())
        if t == "AAPL":
            h = x["mood"] if pd.api.types.is_numeric_dtype(x.mood) else np.nan; u = h.shift(1).rolling(4, min_periods=3).mean(); x["words weaker"] = (h < u).where(u.notna()); x["tone"] = h
        out.append(x)
    x = pd.concat(out, ignore_index=True)
    for c in C: x[c] = x[c].map({True: 1.0, False: 0.0, "True": 1.0, "False": 0.0, 1: 1.0, 0: 0.0}) if c in x else np.nan
    x["own"] = x[Y] - x.groupby("ticker")[Y].transform("mean"); return x


def line(g, c):
    a, b = g[(g[c] == 1) & g[Y].notna()], g[(g[c] == 0) & g[Y].notna()]
    if len(a) < 4 or len(b) < 4: return None
    return dict(reports=len(a), of=len(a) + len(b), avg_with=a[Y].mean(), avg_without=b[Y].mean(), typical_with=a[Y].median(), typical_without=b[Y].median(), ahead_with=100 * (a[Y] > 0).mean(), ahead_without=100 * (b[Y] > 0).mean(), own_gap=a.own.mean() - b.own.mean())


if __name__ == "__main__":
    x = load(); rows = []
    for c in C:
        for t, g in [*x.groupby("ticker"), ("NEW ONES", x[~x.ticker.isin(["AAPL", "GOOGL"])]), ("NEW, before mid 2015", x[~x.ticker.isin(["AAPL", "GOOGL"]) & (x.filed < "2015-06")]), ("NEW, since", x[~x.ticker.isin(["AAPL", "GOOGL"]) & (x.filed >= "2015-06")])]:
            r = line(g, c)
            if r: rows.append(dict(clue=c, who=t, **r))
    o = pd.DataFrame(rows).round(1); o.to_csv(ROOT + "/data/labels/clues_by_company.csv", index=False); print(o.to_string(index=False))
    # how much could be luck: shift each company's clue along its own reports (keeps the clumps), 2000 times
    rng = np.random.default_rng(1); n = x[~x.ticker.isin(["AAPL", "GOOGL"])]
    for c in C:
        g = n[n[c].notna() & n[Y].notna()]; gap = lambda f: g.own[f == 1].mean() - g.own[f == 0].mean(); real = gap(g[c].to_numpy()); parts = [v[c].to_numpy() for _, v in g.groupby("ticker", sort=False)]
        s = [gap(np.concatenate([np.roll(p, rng.integers(len(p))) for p in parts])) for _ in range(2000)]; print(f"{c:16s} gap {real:+6.1f} points a year against its own average | luck alone gives a bigger gap (either way) {100 * np.mean(np.abs(s) >= abs(real)):.0f}% of the time")
    t = n[n.tone.notna() & n[Y].notna()]; print(t.groupby(t.tone.round())[[Y, "own"]].agg(["count", "mean", "median"]).round(1).to_string())
    # is each company its own case? 1) do the gaps differ between companies more than luck would make them? 2) does a company's gap before mid 2015 tell its gap after?
    for c in ("words weaker", "slower"):
        g = x[x[c].notna() & x[Y].notna()]; P = [(t, v[c].to_numpy(), v.own.to_numpy()) for t, v in g.groupby("ticker") if 4 <= v[c].sum() <= len(v) - 4]; gp = lambda f, y: y[f == 1].mean() - y[f == 0].mean(); sp = lambda k: np.mean([(gp(np.roll(f, rng.integers(len(f))) if k else f, y) / y.std()) ** 2 for _, f, y in P]) ** .5
        r0 = sp(0); print(f"\n{c}: spread between companies {r0:.2f}, luck alone gives more {100 * np.mean([sp(1) >= r0 for _ in range(1000)]):.0f}% of the time")
        for t, v in g.groupby("ticker"): a, b = v[v.filed < "2015-06"], v[v.filed >= "2015-06"]; print(f"   {t:6s} before {gp(a[c].to_numpy(), a.own.to_numpy()):+6.1f}   since {gp(b[c].to_numpy(), b.own.to_numpy()):+6.1f}")
    z = x[(x.tone == 0) & x[Y].notna()]; print("\nno praise at all, by company"); print(pd.DataFrame({"reports": z.groupby("ticker")[Y].count(), "next year": z.groupby("ticker")[Y].mean(), "against its own average": z.groupby("ticker").own.mean(), "ahead %": z.groupby("ticker")[Y].apply(lambda s: 100 * (s > 0).mean())}).round(0).to_string())
    n = n.copy(); n["none"] = (n.tone == 0).astype(float).where(n.tone.notna()); g = n[n.none.notna() & n[Y].notna()]; gap = lambda f: g.own[f == 1].mean() - g.own[f == 0].mean(); real = gap(g.none.to_numpy()); parts = [v.none.to_numpy() for _, v in g.groupby("ticker", sort=False)]; s = [gap(np.concatenate([np.roll(p, rng.integers(len(p))) for p in parts])) for _ in range(2000)]; print(f"no praise: gap {real:+.1f}, luck {100 * np.mean(np.abs(s) >= abs(real)):.0f}% (found while looking, not planned)")
