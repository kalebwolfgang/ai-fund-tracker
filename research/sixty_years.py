"""Our teams and 179 other known signals over 60 years (Dec 28, 2026, 10:30pm). SAVED TO GITHUB BEFORE ANY RUN.      python sixty_years.py      results: sixty_years_*.csv
DATA: data/long/osap_vw.csv.xz (Open Source Asset Pricing, Chen & Zimmermann 2022, CC BY 4.0): each month's return of the best tenth of all US stocks by one signal, big companies counting most. Against the S&P 500 with dividends. BEFORE trading costs: a signal that changes fast (momentum) really costs 1 to 2 points a year more, slow ones 0.2 or so.
WHY. Everything so far was judged on 2012-26, seen many times. 1976 to 2011 has never been looked at for our teams.
 1 OUR TEAMS. climb = average of Mom12m, Mom6m, High52 (12 months, 6 months, near its high); research = RD (research spending / company value); buybacks = ShareRepurchase, NetPayoutYield, ShareIss1Y (fewer shares). Points a year over the S&P 500 and score in 1976-89, 1990-99, 2000-11 (all unseen) and 2012-25. Two teams = half climb, half research, evened out every quarter.
 2 A NEW TEAM. Every signal with data from 1976 on, as third team (a third each). Chosen by the score of 1976-1999, judged on 2000-2011 and 2012-2025. FIND = lifts the two teams' score in ALL of 1976-99, 2000-11, 2012-25.
 3 FROM SCRATCH. The best mix of 2 to 6 signals, added one by one by the score of 1976-1999, then judged on 2000-11 and 2012-25. LUCK: 500 mixes of the same size drawn at random from all signals, and from those that were ahead in 1976-99.
Score as always: yearly edge / yearly swing x root of years, from quarters. 3.0 means more here than in 15 years only if years are the same, so the YEARLY RATIO (edge / swing) is given too."""
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(HERE, "..", "data", "long", "")
Y = pd.read_csv(L + "osap_vw.csv.xz", index_col=0) / 100; SP = pd.read_csv(L + "sp500_month.csv", index_col=0).ret / 100; DOC = pd.read_csv(L + "osap_doc.csv").set_index("Acronym")
T = Y[[c for c in Y if c.endswith("|10")]].rename(columns=lambda c: c[:-3])["1976-01":"2025-12"]; SP = SP.reindex(T.index); SPAN = {"1976-89": ("1976-01", "1989-12"), "1990-99": ("1990-01", "1999-12"), "2000-11": ("2000-01", "2011-12"), "2012-25": ("2012-01", "2025-12"), "1976-99": ("1976-01", "1999-12"), "2000-25": ("2000-01", "2025-12"), "all": ("1976-01", "2025-12")}


def grade(r, span):
    a, b = SPAN[span]; x, s = r[a:b], SP[a:b]
    if x.isna().mean() > .1:
        return np.nan, np.nan, np.nan, np.nan
    x = x.fillna(s); q = 12 / len(x); e = ((1 + x).prod() ** q - (1 + s).prod() ** q) * 100; d = np.log1p(x) - np.log1p(s); k = d.groupby(np.arange(len(d)) // 3).sum(); ratio = k.mean() * 4 / (k.std() * 2); return e, ratio * (len(x) / 12) ** .5, ratio, d.rolling(12).sum().min() * 100


def mix(cols, t=T):
    """Equal parts, evened out every quarter. Months without a team: its part sits in the S&P 500."""
    r = t[cols].apply(lambda c: c.fillna(SP)).values; n = len(cols); w, out = np.ones(n) / n, []
    for i in range(len(r)):
        g = w * (1 + r[i]); out.append(g.sum() - 1); w = g / g.sum()
        if i % 3 == 2:
            w = np.ones(n) / n
    return pd.Series(out, index=t.index)


if __name__ == "__main__":
    X = T.copy(); X["CLIMB"] = mix(["Mom12m", "Mom6m", "High52"]); X["RESEARCH"] = X["RD"]; X["BUYBACKS"] = mix(["ShareRepurchase", "NetPayoutYield", "ShareIss1Y"]); two = mix(["CLIMB", "RESEARCH"], X)
    show = lambda n, r, s=("1976-89", "1990-99", "2000-11", "2012-25", "all"): print(f"{n:44} " + " | ".join(f"{k} {g[0]:+5.1f} ({g[1]:+.1f})" for k in s for g in [grade(r, k)]) + f" | yearly ratio {grade(r, 'all')[2]:.2f}, worst 12 months {grade(r, 'all')[3]:+.0f}")
    print("1 OUR TEAMS"); [show(n, X[n]) for n in ("CLIMB", "Mom12m", "Mom6m", "High52", "RESEARCH", "BUYBACKS", "ShareRepurchase", "NetPayoutYield", "ShareIss1Y")]; show("TWO TEAMS", two); show("two teams + buybacks", mix(["CLIMB", "RESEARCH", "BUYBACKS"], X))
    try:                                                       # is this the same thing as our own teams? link of the monthly edges 2012-25
        import contextlib, io
        with contextlib.redirect_stdout(io.StringIO()):
            import sys; sys.argv = ["x"]; import all_in as A
        mm = lambda p: (lambda s: s.groupby(s.index.str[:7]).last().pct_change())(pd.Series(p, index=A.DATES[A.A0:])); m = {"CLIMB": mm(A.ST), "RESEARCH": mm(A.RT)}
        for k, v in m.items():
            j = v.index.intersection(T.index); print(f"  link of {k} with our own team, monthly edge over SPY:", round(np.corrcoef((v[j] - SP[j]).fillna(0), (X[k][j] - SP[j]).fillna(0))[0, 1], 2))
    except Exception as e:
        print("no lab here:", e)
    ok = [c for c in T if T[c]["1976-01":"1999-12"].notna().mean() > .9 and T[c]["2000-01":].notna().mean() > .9]; print(len(ok), "signals with data all along"); rows = []
    b = {k: grade(two, k) for k in SPAN}
    for c in ok:
        g, h = {k: grade(T[c], k) for k in SPAN}, {k: grade(mix(["CLIMB", "RESEARCH", c], X), k) for k in SPAN}
        rows.append((c, DOC.LongDescription.get(c), DOC["Cat.Economic"].get(c), DOC.Year.get(c), *[v for k in ("1976-89", "1990-99", "2000-11", "2012-25") for v in g[k][:2]], g["1976-99"][1], *[h[k][1] - b[k][1] for k in ("1976-99", "2000-11", "2012-25")], h["all"][2]))
    o = pd.DataFrame(rows, columns=["signal", "what", "kind", "published", "p76", "s76", "p90", "s90", "p00", "s00", "p12", "s12", "s7699", "third_7699", "third_0011", "third_1225", "third_ratio"]).round(2); o.to_csv(os.path.join(HERE, "sixty_years_signals.csv"), index=False)
    print("ahead of the S&P 500 in all four spans:", int(((o.p76 > 0) & (o.p90 > 0) & (o.p00 > 0) & (o.p12 > 0)).sum())); print(o[(o.p76 > 0) & (o.p90 > 0) & (o.p00 > 0) & (o.p12 > 0)].sort_values("s7699", ascending=False).drop(columns=["third_ratio"]).to_string(index=False))
    f = o[(o.third_7699 > 0) & (o.third_0011 > 0) & (o.third_1225 > 0)].sort_values("third_7699", ascending=False); print("2 FINDS as third team:", len(f)); print(f[["signal", "what", "published", "p76", "p90", "p00", "p12", "third_7699", "third_0011", "third_1225", "third_ratio"]].head(30).to_string(index=False))
    t = o.sort_values("third_7699", ascending=False).head(10); print("the ten best third teams of 1976-99: change in score later, middle", t.third_0011.median(), t.third_1225.median(), "| all signals", o.third_0011.median(), o.third_1225.median())
    got = []; 
    for n in range(6):
        c = max((c for c in ok if c not in got), key=lambda c: grade(mix(got + [c]), "1976-99")[1]); got.append(c); show(f"3 {n + 1}: + {c}", mix(got))
    good = o[o.p76.gt(0) & o.p90.gt(0)].signal.tolist(); rng = np.random.default_rng(1)
    for nm, pool in (("any signals", ok), (f"the {len(good)} ahead in both 1976-89 and 1990-99", good)):
        q = np.array([[grade(r, k)[i] for k in ("2000-11", "2012-25") for i in (0, 1)] for r in (mix(list(rng.choice(pool, 6, replace=False))) for _ in range(300))]); print(f"  luck, 6 drawn from {nm}: 2000-11 {np.median(q[:, 0]):+.1f} ({np.median(q[:, 1]):.1f}, best 5% {np.quantile(q[:, 1], .95):.1f}) | 2012-25 {np.median(q[:, 2]):+.1f} ({np.median(q[:, 3]):.1f}, best 5% {np.quantile(q[:, 3], .95):.1f})")
