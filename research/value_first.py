"""Real value before the market catches on (Kaleb's idea, Dec 28, 2026): a stock goes up for good when the business earns more. Can that be seen early? EVERYTHING BELOW WAS SAVED TO GITHUB BEFORE THE RUN.   python value_first.py      results: value_first_*.csv

(A) IS HE RIGHT? With hindsight: among companies whose sales grew 15%+ and operating profit 25%+ over the next year ("took off"), how often did the stock rise and beat similar stocks? And those whose profit fell 25%+?
(B) CAN A TAKE-OFF BE SEEN COMING? A learner on all buckets, trained on finished earlier years only, says how likely each company is to take off in the next year.
(C) IS IT IN THE PRICE ALREADY? Its surest 5%, split by whether the stock has already climbed and whether it is cheap.
(D) SIXTEEN SETUPS, written down beforehand, each a story of a business getting better. Fires the first time in a year for a company. Counted: how often the stock was up, up 5%+, ahead of similar stocks, down 20%+, a year later (and up after 2 years),
    against the usual rate of all stocks on the same days; older half (to 2018) and newer half apart.
AT LEAST = the lowest true rate that fits the count (95% sure, one-sided, as if the cases didn't lean on each other, which is kind: cases from the same year do). 15 right out of 15 only proves about 82%.
NVIDIA is looked up at the end by name, only to see whether a setup would have caught it; it plays no part in choosing."""
from conviction import *

T = table(); g = lambda k: np.array(T[k][DAYS], np.float32)
V = value()[DAYS]
yr = YEAR[DAYS]
ok = (CELL[DAYS] >= 0) & (LR[np.minimum(DAYS + 1, N - 1)] != 0)
cum = np.cumsum(np.log1p(returns()), 0, dtype=np.float64)
px = np.cumsum(LR, 0, dtype=np.float64)


def fwd(h):
    out = np.full((len(DAYS), M), np.nan, np.float32)
    for a, t in enumerate(DAYS):
        if t + 1 + h < N:
            out[a, ok[a]] = np.expm1(cum[t + 1 + h] - cum[t + 1])[ok[a]]
    return out


R1, R2, X1 = fwd(252), fwd(504), size_later()[4]
later_ = lambda k: np.stack([np.array(T[k][min(d + 252, N - 1)]) if d + 252 < N else np.full(M, np.nan) for d in DAYS]).astype(np.float32)
rev, oi, A = g("revenue"), g("operating_income"), g("total_assets")
rev1, oi1 = later_("revenue"), later_("operating_income")
base = np.isfinite(rev) & np.isfinite(rev1) & np.isfinite(oi) & np.isfinite(oi1) & (rev > 5e7) & ok
took = np.where(base & (oi > 0), (rev1 >= 1.15 * rev) & (oi1 >= 1.25 * oi), np.nan)
sank = np.where(base & (oi > 0), oi1 <= .75 * oi, np.nan)
rows = []


def low(k, n):
    """One-sided 95% lower bound of a rate."""
    from scipy.stats import beta
    return beta.ppf(.05, k, n - k + 1) if k else 0.


print("(A) with hindsight, next year's business against next year's stock")
for nm, m in (("took off", took == 1), ("neither", (took == 0) & (sank == 0)), ("profit fell 25%+", sank == 1)):
    q = m & np.isfinite(R1)
    print(f"  {nm:18} {q.sum() / (took >= 0).sum():5.0%} of companies | up {np.mean(R1[q] > 0):.0%} | up 5%+ {np.mean(R1[q] >= .05):.0%} | beat similar {np.mean(X1[q] > 0):.0%} | fell 20%+ {np.mean(R1[q] <= -.2):.0%} | middle return {np.median(R1[q]):+.0%}")
    rows.append(dict(part="A", name=nm, up=np.mean(R1[q] > 0), beat=np.mean(X1[q] > 0), drop=np.mean(R1[q] <= -.2), middle=np.median(R1[q])))
c = link(np.where(base, (oi1 - oi) / A, np.nan), X1)[:, 0]
print(f"  correlation of the profit gained in the year (against assets) with the stock's year against similar stocks: {np.nanmean(c):+.3f}, right sign in {np.mean(c[np.isfinite(c)] > 0):.0%} of months")

print("\n(B) seeing a take-off coming")
from sklearn.ensemble import HistGradientBoostingClassifier
F = {f"{b}: {k}": x for b, xs in sets().items() if b in ("prices", "results", "managers", "insiders", "groups") for k, x in xs.items()}
names = list(F)


def learn_c(Y, h, use, names):
    t, j = np.where(use & np.isfinite(Y)); tt, jj = np.where(use)
    P = np.full((len(DAYS), M), np.nan, np.float32)
    G, Gt = np.stack([F[n][t, j] for n in names], 1), np.stack([F[n][tt, jj] for n in names], 1)
    y = Y[t, j]
    for Yr in range(2014, 2027):
        te, tr = yr[tt] == Yr, DAYS[t] + 1 + h < DAYS[yr == Yr].min()
        o = np.array([np.isfinite(G[tr, c]).any() for c in range(G.shape[1])])
        m = HistGradientBoostingClassifier(max_iter=120, learning_rate=.06, max_leaf_nodes=12, min_samples_leaf=600, l2_regularization=50, max_features=.5, random_state=0, early_stopping=False).fit(G[tr][:, o], y[tr])
        P[tt[te], jj[te]] = m.predict_proba(Gt[te][:, o])[:, 1]
    return P


use = ok & np.isfinite(rev) & (rev > 5e7) & (oi > 0)
PT, PS = learn_c(took, 252, use, names), learn_c(sank, 252, use, names)
for nm, P, Y in (("take-off", PT, took), ("profit falling 25%+", PS, sank)):
    s = summary(measure(P, Y, 252), 252, yr)
    print(f"  {nm:20} score {s['score']:.1f} | usual {s['usual']:.0f}% | surest 5%: {s['sure5']:.0f}% right | surest 1%: {s['sure1']:.0f}% | better in {s['years_right']} of {s['years']} years")
    rows.append(dict(part="B", name=nm, **s))


def rates(q, name, part, gap=True):
    """q: day x stock, true where it fires. First time in a year for a company."""
    q = q & ok & np.isfinite(X1)
    if gap:
        f = np.zeros_like(q); last = np.full(M, -99)
        for a in range(len(DAYS)):
            n = q[a] & (a - last >= 12); f[a] = n; last[n] = a
        q = f
    a, j = np.where(q)
    if len(a) < 8:
        print(f"  {name:74} only {len(a)} times"); return
    r, x, r2 = R1[a, j], X1[a, j], R2[a, j]
    us = lambda m: np.mean([np.nanmean(m[d][ok[d] & np.isfinite(R1[d])]) for d in a])
    U = {"up": us(np.where(np.isfinite(R1), R1 > 0, np.nan)), "up5": us(np.where(np.isfinite(R1), R1 >= .05, np.nan)), "beat": us(np.where(np.isfinite(X1), X1 > 0, np.nan)), "drop": us(np.where(np.isfinite(R1), R1 <= -.2, np.nan))}
    k = np.mean(r > 0), np.mean(r >= .05), np.mean(x > 0), np.mean(r <= -.2)
    o = yr[a] <= 2018
    z = r2[np.isfinite(r2)]
    print(f"  {name:74} {len(a):5} times, {len(set(j)):4} companies | up {k[0]:.0%} (usual {U['up']:.0%}; at least {low((r > 0).sum(), len(r)):.0%}) | +5% {k[1]:.0%} ({U['up5']:.0%}) | beat {k[2]:.0%} ({U['beat']:.0%}; {np.mean(x[o] > 0):.0%} / {np.mean(x[~o] > 0) if (~o).any() else np.nan:.0%}) | fell 20%+ {k[3]:.0%} ({U['drop']:.0%}) | middle {np.median(r):+.0%}, average extra {np.mean(x):+.1%} | up after 2 years {np.mean(z > 0) if len(z) else np.nan:.0%}")
    rows.append(dict(part=part, name=name, times=len(a), companies=len(set(j)), up=k[0], usual_up=U["up"], up_at_least=low((r > 0).sum(), len(r)), up5=k[1], usual_up5=U["up5"], beat=k[2], usual_beat=U["beat"], beat_old=np.mean(x[o] > 0) if o.any() else np.nan, beat_new=np.mean(x[~o] > 0) if (~o).any() else np.nan, drop=k[3], usual_drop=U["drop"], middle=np.median(r), extra=np.mean(x), up_2y=np.mean(z > 0) if len(z) else np.nan))
    return q


fr = sets(); PR, RS, IN, AG = fr["prices"], fr["results"], fr["insiders"], fr["against"]
top = lambda P, s: P >= np.nanquantile(np.where(ok, P, np.nan), 1 - s, axis=1, keepdims=True)
half = px[DAYS] - px[np.maximum(DAYS - 126, 0)] - (np.cumsum(np.log1p(SPY))[DAYS] - np.cumsum(np.log1p(SPY))[np.maximum(DAYS - 126, 0)])[:, None]
quiet, cheap = half < .05, RS["operating profit against the whole firm"] > .5
print("\n(C) the surest take-offs: is it in the price?")
S5 = top(PT, .05)
rates(S5, "surest 5% for a take-off", "C"); rates(S5 & quiet, "  and the stock has not beaten SPY by more than 5% in half a year", "C"); rates(S5 & cheap, "  and cheap on operating profit (better half)", "C"); rates(S5 & quiet & cheap, "  and both", "C")
rates(top(PT, .01), "surest 1% for a take-off", "C"); rates(top(PS, .05), "surest 5% for profit falling 25%+", "C")

print("\n(D) sixteen setups")
qr, qa, qb, qba, qo, qoa = g("q_revenue"), g("q_revenue_ago"), g("q_revenue_before"), g("q_revenue_before_ago"), g("q_operating_income"), g("q_operating_income_ago")
pos = (qa > 1e7) & (qba > 1e7)
gr, grb = np.where(pos, qr / qa - 1, np.nan), np.where(pos, qb / qba - 1, np.nan)
mg, mga = np.where(qr > 0, qo / qr, np.nan), np.where(qa > 0, qoa / qa, np.nan)
keepx = np.where(qr > qa, (qo - qoa) / (qr - qa), np.nan)              # how much of each new sales dollar becomes profit
sh = g("shares") / g("shares_ago")
CF, NI, RD = g("operating_cash_flow"), g("net_income"), g("research_and_development")
ind = CO.sic.fillna(0).astype(int).values // 10
wave = pd.DataFrame(np.where(ok, gr - grb, np.nan)).T.groupby(ind).transform("median").T.values
wavg = pd.DataFrame(np.where(ok, gr, np.nan)).T.groupby(ind).transform("median").T.values
speed = (gr >= .2) & (gr - grb >= .05)
better = speed & (mg - mga >= .03) & (qo > 0)
nv = (gr >= .2) & (gr > grb) & (keepx >= .4) & (qo > 0)
sold = IN["people selling, 3 months"]; bought = IN["people buying, 3 months"]
capex = np.abs(np.nan_to_num(g("capital_expenditure"))); order = (-np.where(CELL[DAYS] >= 0, np.nan_to_num(V), -1)).argsort(1).argsort(1)
spend = np.array([np.nansum(np.where(order[a] < 800, capex[a], 0)) for a in range(len(DAYS))]); boom = np.r_[np.zeros(12), spend[12:] / spend[:-12] - 1] >= .10
maker = np.isin(CO.sic.fillna(0).astype(int).values // 100, [35, 36, 38])
D = {
    "1 sales up 20%+ and speeding up": speed,
    "2 that, with better margins and a profit": better,
    "3 that, and the stock hasn't moved yet": better & quiet,
    "4 that, and cheap": better & quiet & cheap,
    "5 each new sales dollar is 40%+ profit, sales up 20%+ and speeding up": nv,
    "6 that, and the stock hasn't moved yet": nv & quiet,
    "7 that (5), and no new shares": nv & (sh <= 1.01),
    "8 that (5), cash behind the profit, no new shares, cheap": nv & (sh <= 1.01) & (CF > NI) & cheap,
    "9 that (5), and it spends 10%+ of sales on research": nv & (RD / rev >= .1),
    "10 a wave: its whole industry is speeding up too (5)": nv & (wave > .02) & (wavg > .08),
    "11 a wave, and the stock hasn't moved yet": nv & (wave > .02) & (wavg > .08) & quiet,
    "12 big companies' building up 10%+ and it makes equipment or chips, sales speeding up": speed & (qo > 0) & boom[:, None] & maker[None],
    "13 from a loss to a profit, sales up 15%+": (qoa < 0) & (qo > 0) & (gr >= .15) & (mg >= .05),
    "14 setup 2 while insiders buy": better & (bought > .8),
    "15 setup 2 while few bet against it": better & (AG["FINRA days to buy them back"] < .3),
    "16 profit up a lot, the stock down in the half year": (qo >= 1.5 * qoa) & (qoa > 0) & (gr >= .1) & (half < -.15),
}
fired = {k: rates(np.nan_to_num(x).astype(bool), k, "D") for k, x in D.items()}
print("\nTHE ONE OR TWO SUREST A MONTH: all together, learner's chance of a take-off x not sinking, quiet and cheap")
both = np.where(quiet & cheap, PT * (1 - PS), np.nan)
for n in (1, 3):
    r = np.argsort(np.argsort(-np.nan_to_num(both, nan=-1), 1), 1) < n
    rates(r & np.isfinite(both), f"best {n} each month", "E")
j = [i for i in np.where(CO.symbol.values == "NVDA")[0] if ok[:, i].sum() > 50][0]
print("\nNVIDIA:")
for k, q in fired.items():
    if q is not None and q[:, j].any():
        print(f"  setup {k[:60]:60} fired", ", ".join(f"{DATES[DAYS[a]]} (year after {R1[a, j]:+.0%})" for a in np.where(q[:, j])[0]))
print("  learner's take-off rank (1 = surest) by year:", {int(y): round(float(np.nanmean(pd.DataFrame(np.where(ok, PT, np.nan)).rank(axis=1, pct=True).values[yr == y, j])), 2) for y in range(2014, 2027)})
pd.DataFrame(rows).round(4).to_csv(os.path.join(HERE, "value_first.csv"), index=False)
