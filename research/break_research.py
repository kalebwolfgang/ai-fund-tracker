"""Trying to break "research against price" (Dec 28, 2026): the 30 companies among the 1,000 biggest that spend the most on research for what the whole company costs to buy. SAVED TO GITHUB BEFORE ANY RUN.
It was picked on 2012 to 2019 out of 68 ideas and then also won in 2020 to 2026.    cd research && python break_research.py     results: break_research.csv

WHAT WOULD KILL IT: random companies from the same industries do as well (then it is only "own tech and drugs"); it lives off a few lucky stocks; other start days, sizes or costs turn it; it needs tiny companies.
PART 2 mixes it with other things. These are judged like before: first half first, and the second half is no longer fresh for this idea, so a mix has to be better in BOTH to count.
"""
from long_ideas import *

FILE = os.path.join(HERE, "break_research.csv")
rows = []
RD = np.where(T["research_and_development"] > 0, T["research_and_development"], np.nan)
x = np.where(U, RD / V, np.nan).astype(np.float32)


def test(name, score, **k):
    p, a = run(score, START, **k)
    g = show(name, p, a)
    rows.append(dict(name=name, **{c: round(float(g[c]), 2) for c in ("old", "new", "all", "won", "score", "worst12", "drop")}, turnover=round(account.turn, 1)))
    return p, a


def spread(name, make, n=30):
    r = []
    for s in range(n):
        p, a = run(make(np.random.default_rng(s)), START)
        g = grade(p, a)
        r.append((g["old"], g["new"], g["all"], g["score"]))
    r = np.array(r)
    print(f"{name:52} middle {np.median(r[:, 0]):+.1f} / {np.median(r[:, 1]):+.1f} / {np.median(r[:, 2]):+.1f} | best of {n}: {r[:, 2].max():+.1f}, score {r[:, 3].max():+.1f}", flush=True)
    rows.append(dict(name=name, old=np.median(r[:, 0]).round(2), new=np.median(r[:, 1]).round(2), all=np.median(r[:, 2]).round(2), best=r[:, 2].max().round(2)))


print("PART 1: is it real?")
base, a0 = test("research against price", x)
fixed = lambda g: g.random((1, M)).repeat(N, 0)
spread("random companies that do research", lambda g: np.where(np.isfinite(x) & (RD / T["revenue"] > .03), fixed(g), np.nan))
ind = industry(x, IND3)
top = np.zeros((N, M), bool)
r = rk(x)
for t in range(day(START) - 1, N):
    o = np.argsort(-np.nan_to_num(r[t], nan=-1))[:90]
    top[t] = np.isin(IND3, np.unique(IND3[o])) & U[t]
spread("random companies from the industries it buys", lambda g: np.where(top, fixed(g), np.nan))
share = np.zeros((N, M), np.float32)      # each industry gets the same number of stocks as in the real list, but which ones is random
def matched(g):
    f, out = g.random(M), np.full((N, M), np.nan, np.float32)
    for t in range(day(START) - 1, N):
        o = np.argsort(-np.nan_to_num(r[t], nan=-1))[:90]
        out[t] = 0
        labs, cnt = np.unique(IND3[o], return_counts=True)
        for lab, c in zip(labs, cnt):
            m = np.where((IND3 == lab) & U[t] & np.isfinite(x[t]))[0]
            out[t, m[np.argsort(-f[m])[:c]]] = 1 + f[m[np.argsort(-f[m])[:c]]]
        out[t][~U[t]] = np.nan
    return out
spread("random, same number from each industry", matched, 12)
test("only against its own industry", against(x, IND3))
test("never more than 6 from one industry", x, sector_cap=6)
drug = np.isin(IND3, [283, 873])
test("without drug companies", np.where(drug, np.nan, x)); test("only drug companies", np.where(drug, x, np.nan))
test("only the biggest 500", gate(x, V, .5)); test("only the smaller 500", np.where(rk(V) < .5, x, np.nan)); test("only the biggest 250", gate(x, V, .75))
test("15 stocks", x, n=15, keep=45); test("20 stocks", x, n=20, keep=60); test("50 stocks", x, n=50, keep=150)
test("looked at every quarter", x, step=63); test("twice the cost", x, cost=.003); test("sold as soon as it leaves the best 30", x, keep=30)
test("known three months late", lag(x, 63))
test("research against sales (no price)", np.where(T["revenue"] > 0, RD / T["revenue"], np.nan)); test("research against assets (no price)", RD / A)


def luck(skip=()):
    R, w = returns(), np.zeros(M)
    s = np.array(x); s[:, list(skip)] = np.nan
    return s
gain = np.zeros(M)
R = returns()
for t in range(a0, N - 1):               # who made the money, roughly: the best 30 each day
    if (t - a0) % 21 == 0:
        o = np.argsort(-np.nan_to_num(x[t], nan=-1))[:30]
    gain[o] += (R[t + 1, o] - SPY[t + 1]) / 30
best = np.argsort(-gain)
print("made the most:", [(CO.symbol.iloc[j], round(100 * gain[j])) for j in best[:20]], "\ncost the most:", [(CO.symbol.iloc[j], round(100 * gain[j])) for j in best[::-1][:10]], "\ndifferent companies held:", int((gain != 0).sum()))
for n in (5, 10, 20):
    test(f"without its {n} luckiest companies", luck(best[:n]))
for y in ("2012-06-29", "2016-06-30", "2020-06-30", "2024-06-28", DATES[-1]):
    t = min(day(y), N - 1); o = np.argsort(-np.nan_to_num(x[t], nan=-1))[:30]
    print(y, " ".join(f"{CO.symbol.iloc[j]}:{x[t, j]:.0%}" for j in o))

print("\nPART 2: mixes")

withrd = lambda v: v + np.nan_to_num(RD)
true_profit = np.where(np.isfinite(T["operating_income"]), withrd(T["operating_income"]) / A, np.nan)        # profit before research, on assets
true_yield = np.where(np.isfinite(T["operating_income"]), withrd(T["operating_income"]) / V, np.nan)
cash_yield2 = np.where(np.isfinite(OCF), withrd(OCF) / V, np.nan)
has = np.where(np.isfinite(x), 1, np.nan)
mixes = {
    "profit before research, against price": true_yield, "cash before research, against price": cash_yield2, "profit before research, against price (only companies that do research)": true_yield * has,
    "research + strength": mix(x, mom), "research + good (profit before research on assets)": mix(x, true_profit), "research + cheap": mix(x, cheap), "research + growing": mix(x, grow), "research + calm": mix(x, bump),
    "research + strength + growing": mix(x, mom, grow), "research, only above its own 200 days": np.where(above > 0, x, np.nan), "research, not the weakest 30% of the year": gate(x, year, .3), "research, only stronger half": gate(x, mom, .5),
    "research best fifth, then strength": gate(mom, x, .8), "research best fifth, then growing": gate(grow, x, .8), "research best fifth, then profit before research": gate(true_profit, x, .8), "research best fifth, then money given back": gate(one["money given back"], x, .8),
    "research, only companies that make money": np.where(T["net_income"] > 0, x, np.nan), "research, only companies with cash coming in": np.where(OCF > 0, x, np.nan),
}
acc = {"research": base}
for k, s in mixes.items():
    acc[k], _ = test(k, s)
acc["strength"], _ = test("strength", mom); acc["leader"], _ = test("leader of its industry", lead); acc["half"], _ = test("last half year", half)


def together(names):
    """Separate accounts, the money evened out every quarter."""
    r = np.array([np.r_[0, acc[k][1:] / acc[k][:-1] - 1] for k in names])
    w, out = np.ones(len(names)) / len(names), [1.]
    for t in range(1, r.shape[1]):
        w = w * (1 + r[:, t]); out.append(w.sum())
        if t % 63 == 0:
            w = np.full(len(names), w.sum() / len(names))
    return np.array(out)
for names in (["research", "strength"], ["research", "leader"], ["research", "half"], ["research", "strength", "leader"]):
    k = "HALF THE MONEY EACH " + " / ".join(names)
    g = show(k, together(names), a0); rows.append(dict(name=k, **{c: round(float(g[c]), 2) for c in ("old", "new", "all", "won", "score", "worst12", "drop")}))
pd.DataFrame(rows).to_csv(FILE, index=False)
