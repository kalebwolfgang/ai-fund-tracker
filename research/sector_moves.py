"""Do whole areas give a warning before they fall behind SPY? (Kaleb's idea, Dec 29, 2026.) PLAN SAVED TO GITHUB BEFORE ANY RUN.   python sector_moves.py   -> data/labels/sector_moves.csv
Companies: the 1,000 biggest of each day, 2012 to 2026, gone ones included (lab.py), sorted into 11 areas by SIC code. What is predicted: the area's ETF against SPY, so nothing leans on today's winners.
Every month, only from reports already public that day. Each sign has ONE direction, chosen here, never turned round later (+ = more of it should mean a better area):
  speeding +   share of companies whose sales growth beats that of the quarter before      falling -    share with lower sales than a year ago
  growth up +  middle sales growth now minus a year earlier                               profit down - share with lower operating profit (or net profit) than a year ago
  margin +     share with a better profit margin than a year ago                          breadth +    share of stocks above their own average of 200 days
  climb +      the ETF against SPY over the last 12 months                                few carry - the ETF minus its middle stock over 6 months (a few giants doing all the work)
  pricey -     value for each dollar of sales against the area's own last 3 years         building -   spending on buildings and machines against a year ago, whole area
  new shares - new stock sold for each dollar of value
ALL ELEVEN together = the average place (rank) among the areas. This is the main test. The single ones: 11 signs x 3 horizons, so one or two will look good by luck.
 1 HOW MUCH IS THE GROUP: how far areas and single stocks end up from SPY after a year, and how much of a stock's difference its area explains.
 2 WARNINGS: the 3 worst places of 11 each month against the rest: next 3, 6, 12 months against SPY, and how often behind it; 2012-18 and 2019-26.
 3 LUCK: the same signs moved along in time together, all possible moves of a year or more: how often is luck as good.
 4 ALONE OR ALL OF THEM: a company with slower sales, or 10+ points behind SPY over 3 months. Is most of its area the same, or is it alone? Its next year against SPY and against its area.
 5 TECH ONLY: tech's own signs against tech's own past (place in the last 5 years), next 12 months."""
import contextlib, io, sys
from lab import *
E_ = ["XLK", "XLF", "XLV", "XLE", "XLI", "XLP", "XLY", "XLU", "XLB", "VNQ", "VOX"]; NAME = dict(XLK="tech", XLF="finance", XLV="health", XLE="energy", XLI="industry", XLP="everyday goods", XLY="shopping, leisure", XLU="utilities", XLB="materials", VNQ="real estate", VOX="phone, media")
src = open(os.path.join(HERE, "own_etf.py")).read(); exec(src[src.index("def sector(s):"):src.index("def finer(")])      # the same sorting as own_etf.py
SEC = np.array([sector(int(s)) for s in CO.sic.fillna(0)]); U = universe(); T = table(); V = value()
x = pd.read_csv(LONG + "industry_etfs.csv.xz"); px = x.pivot(index="day", columns="etf", values="close"); dv = x.pivot(index="day", columns="etf", values="dividend").fillna(0).astype(float); er = ((px + dv) / px.shift(1) - 1).reindex(DATES).fillna(0)
LE = np.cumsum(np.log1p(er[E_].values), 0); LS = np.cumsum(np.log1p(SPY)); LC = np.cumsum(LR, 0); T0 = np.arange(day("2012-01-03"), N, 21); Q = [list(s) for s in ()]
SIGN = {"speeding": 1, "falling": -1, "growth up": 1, "profit down": -1, "margin": 1, "breadth": 1, "climb": 1, "few carry": -1, "pricey": -1, "building": -1, "new shares": -1}; H = {"3 months": 63, "6 months": 126, "12 months": 252}
fwd = lambda t, h: 100 * (np.exp(LE[t + h] - LE[t]) - np.exp(LS[t + h] - LS[t])) if t + h < N else np.full(11, np.nan)
share = lambda a, ok: a[ok].mean() if ok.sum() >= 8 else np.nan


def signs():
    """months x signs x areas"""
    g = lambda k, t: np.array(T[k][t]); out = np.full((len(T0), len(SIGN), 11), np.nan); med = np.full((len(T0), 11), np.nan); ps = med.copy()
    for n, t in enumerate(T0):
        q, qa, b, ba = (g(k, t) for k in ("q_revenue", "q_revenue_ago", "q_revenue_before", "q_revenue_before_ago")); g1 = np.where(qa > 0, q / qa - 1, np.nan); g0 = np.where(ba > 0, b / ba - 1, np.nan); p, pa = g("q_operating_income", t), g("q_operating_income_ago", t); ni, na = g("q_net_income", t), g("q_net_income_ago", t); no = ~np.isfinite(p) | ~np.isfinite(pa); p, pa = np.where(no, ni, p), np.where(no, na, pa)
        rev, so, cap = g("revenue", t), g("stock_issued", t), g("capital_expenditure", t); cap0 = g("capital_expenditure", t - 252) if t >= 252 else np.full(M, np.nan); v = V[t]; a200 = np.nanmean(LC[t - 200:t + 1], 0); up = LC[t] > a200; six = LC[t] - LC[t - 126]
        for e, name in enumerate(E_):
            m = U[t] & (SEC == name); f = np.isfinite; A = out[n, :, e]
            A[0] = share(g1 > g0, m & f(g1) & f(g0)); A[1] = share(g1 < 0, m & f(g1)); med[n, e] = np.nanmedian(g1[m]) if (m & f(g1)).sum() >= 8 else np.nan
            if n >= 12: A[2] = med[n, e] - med[n - 12, e]
            A[3] = share(p < pa, m & f(p) & f(pa)); A[4] = share(p / q > pa / qa, m & f(p) & f(pa) & (q > 0) & (qa > 0)); A[5] = share(up, m); A[6] = (LE[t, e] - LE[t - 252, e]) - (LS[t] - LS[t - 252]); A[7] = (LE[t, e] - LE[t - 126, e]) - np.median(six[m])
            k = m & f(v) & (rev > 0); ps[n, e] = v[k].sum() / rev[k].sum() if k.sum() >= 8 else np.nan
            if n >= 12: A[8] = np.log(ps[n, e] / np.nanmean(ps[max(0, n - 36):n, e]))
            k = m & (cap > 0) & (cap0 > 0); A[9] = cap[k].sum() / cap0[k].sum() - 1 if k.sum() >= 8 else np.nan; k = m & f(v); A[10] = np.nansum(so[k]) / v[k].sum() if k.sum() >= 8 else np.nan
    return out


def places(S):
    """Each sign as a place among the areas, 0 worst to 1 best, in its fixed direction; last row = all eleven together."""
    P = np.full(S.shape, np.nan)
    for i, s in enumerate(SIGN.values()): P[:, i] = pd.DataFrame(S[:, i] * s).rank(axis=1, pct=True).values
    a = np.nanmean(P, 1); a = pd.DataFrame(np.where(np.isfinite(P).sum(1) >= 6, a, np.nan)).rank(axis=1, pct=True).values; return np.concatenate([P, a[:, None]], 1)


def worst(P): return pd.DataFrame(P).rank(axis=1).values <= 3


def gap(w, F, rows): a, b = F[rows][w[rows]], F[rows][~w[rows] & np.isfinite(F[rows])]; return np.nanmean(a) - np.nanmean(b), np.nanmean(a), np.nanmean(b), 100 * np.mean(a[np.isfinite(a)] < 0), 100 * np.mean(b[np.isfinite(b)] < 0)


if __name__ == "__main__":
    np.seterr(all="ignore"); import warnings; warnings.filterwarnings("ignore"); S = signs(); P = places(S); names = [*SIGN, "ALL ELEVEN"]; Y = np.array([int(DATES[t][:4]) for t in T0]); F = {h: np.array([fwd(t, k) for t in T0]) for h, k in H.items()}
    pd.concat([pd.DataFrame(S[:, i], columns=E_).assign(day=[DATES[t] for t in T0], sign=k) for i, k in enumerate(SIGN)]).round(4).to_csv(os.path.join(HERE, "..", "data", "labels", "sector_moves.csv"), index=False)
    print("companies in each area, usual month:", {NAME[e]: int(np.median([(U[t] & (SEC == e)).sum() for t in T0])) for e in E_})
    print("\n1 HOW MUCH IS THE GROUP"); d = F["12 months"]; ok = np.isfinite(d); st, ex = [], []
    for n, t in enumerate(T0[::3]):
        if t + 252 >= N: break
        i = np.where(U[t])[0]; r = np.log1p(100 * (np.exp(LC[t + 252, i] - LC[t, i]) - np.exp(LS[t + 252] - LS[t])) / 100 + 1e-9 + 0); r = 100 * (np.exp(LC[t + 252, i] - LC[t, i]) - np.exp(LS[t + 252] - LS[t])); r = np.clip(r, -100, 200); m = np.array([np.median(r[SEC[i] == s]) for s in E_]); gm = np.array([m[E_.index(s)] for s in SEC[i]]); st.append(np.median(np.abs(r))); ex.append(1 - np.abs(r - gm).mean() / np.abs(r - np.median(r)).mean())
    print(f"   after a year the usual distance from SPY: an area {np.median(np.abs(d[ok])):.0f} points, a single stock {np.mean(st):.0f}. Knowing how its area did takes {100 * np.mean(ex):.0f}% off the miss for a single stock"); print("   areas behind SPY after a year:", {NAME[e]: f"{100 * np.nanmean(d[:, i][np.isfinite(d[:, i])] < 0):.0f}%" for i, e in enumerate(E_)})
    print("\n2 + 3 WARNINGS: the 3 worst places of 11 (points against SPY; behind = how often behind SPY); luck = how often a shift in time does as well (the gap at least as bad)"); rows = []
    for i, k in enumerate(names):
        w = worst(P[:, i]); has = np.isfinite(P[:, i]).sum(1) >= 9; w = w & has[:, None]
        for h in H:
            f = np.where(has[:, None], F[h], np.nan); z = lambda r: gap(w, f, r); a, e_, l = z(Y > 0), z(Y < 2019), z(Y >= 2019); L = np.where(has & np.isfinite(F[h][:, 0]))[0]; sh = [gap(np.roll(w[L], s, 0), F[h][L], np.ones(len(L), bool))[0] for s in range(12, len(L) - 12)]
            rows.append((k, h, *a, e_[0], l[0], 100 * np.mean(np.array(sh) <= a[0])))
    o = pd.DataFrame(rows, columns=["sign", "next", "gap", "warned", "others", "warned behind %", "others behind %", "gap 2012-18", "gap 2019-26", "luck %"]).round(1); print(o.to_string(index=False))
    print("\nyear by year, ALL ELEVEN, next 12 months, warned minus others:", {y: round(gap(worst(P[:, -1]), F["12 months"], Y == y)[0], 1) for y in range(2012, 2026)}); print("warned right now:", [NAME[E_[j]] for j in np.where(worst(P[-1:, -1])[0])[0]], "| best places:", [NAME[E_[j]] for j in np.argsort(-P[-1, -1])[:3]], DATES[T0[-1]])
    print("\n4 ALONE OR ALL OF THEM (next 12 months; share = how much of its area has the same trouble, against the usual share in all areas that month)"); out = []
    for n, t in enumerate(T0[::3]):
        if t + 252 >= N: break
        g = lambda k: np.array(T[k][t]); g1 = g("q_revenue") / g("q_revenue_ago") - 1; g0 = g("q_revenue_before") / g("q_revenue_before_ago") - 1; r3 = np.exp(LC[t] - LC[t - 63]) - np.exp(LS[t] - LS[t - 63]); r = np.clip(100 * (np.exp(LC[t + 252] - LC[t]) - np.exp(LS[t + 252] - LS[t])), -100, 300)
        for what, bad, ok in (("sales 5+ points slower", g1 < g0 - .05, np.isfinite(g1) & np.isfinite(g0)), ("10+ points behind SPY in 3 months", r3 < -.10, np.ones(M, bool))):
            ok = ok & U[t]; al = bad[ok].mean()
            for s in E_:
                m = ok & (SEC == s); q = bad[m].mean() if m.sum() >= 8 else np.nan
                if np.isnan(q): continue
                mid = r[m].mean()
                for kind, k in (("bad", m & bad), ("fine", m & ~bad)):
                    if k.any(): out.append((what, "most of its area too" if q > al * 1.25 else "alone" if q < al * .75 else "in between", kind, t, int(k.sum()), r[k].sum(), (r[k] - mid).sum(), (r[k] < 0).sum(), int(DATES[t][:4]) < 2019))
    z = pd.DataFrame(out, columns=["trouble", "group", "company", "t", "n", "r", "own", "behind", "early"])
    for a, g in (("all years", z), ("2012-18", z[z.early]), ("2019-26", z[~z.early])): k = g.groupby(["trouble", "group", "company"])[["n", "r", "own", "behind"]].sum(); print(a); print(pd.DataFrame({"cases": k.n, "against SPY": k.r / k.n, "against its area": k.own / k.n, "behind SPY %": 100 * k.behind / k.n}).round(1).to_string())
    print("\n5 TECH ONLY, each sign against its own last 5 years, 0 = the worst it has been (direction as fixed); next 12 months XLK against SPY"); f = F["12 months"][:, 0]; pl = [(pd.Series(S[:, i, 0] * s).rolling(60, min_periods=24).rank(pct=True)).values for i, s in enumerate(SIGN.values())]; pl.append(pd.Series(np.nanmean(pl, 0)).rolling(60, min_periods=24).rank(pct=True).values)
    for k, a in zip(names, pl): ok = np.isfinite(a) & np.isfinite(f); lo, hi = ok & (a <= 1 / 3), ok & (a > 2 / 3); print(f"   {k:12s} low third {f[lo].mean():+5.1f} ({lo.sum():3d} months)   high third {f[hi].mean():+5.1f} ({hi.sum():3d})   now {a[-1]:.2f}")
    print(f"   tech in any month: {np.nanmean(f):+.1f}, behind SPY {100 * np.mean(f[np.isfinite(f)] < 0):.0f}% of the time")
