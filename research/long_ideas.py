"""The first ideas on the 17-year lab (Dec 28, 2026). THE LIST BELOW WAS SAVED TO GITHUB BEFORE ANY OF IT WAS RUN.
   cd research && python long_ideas.py first      only looks at 2012 to 2019 and picks
   python long_ideas.py second                    the picks on 2020 to 2026, which plays no part in the picking

TO GET PAST THE FIRST HALF (2012 to 2019, 8 years): at least 3 points a year ahead of SPY, ahead in 6 or more of the 8 years, a score of 1.5 or more, and better than 95% of 60 random accounts.
TO PASS: also ahead by 3 or more in 2020 to 2026, ahead in 12 or more of all 15 years, and a score near 3 over all of them.
"""
import sys
from lab import *

OUT = os.path.join(HERE, "long_ideas.csv")
T, V, U = table(), value(), universe()
P = np.cumsum(LR, 0, dtype=np.float64)
S = np.cumsum(np.log1p(SPY))[:, None].astype(np.float32)
IND2, IND3 = CO.sic.fillna(0).astype(int).values // 100, CO.sic.fillna(0).astype(int).values // 10


def back(x, k):
    return x - np.r_[np.full((k, M), np.nan), x[:-k]]


def lag(x, k):
    return np.r_[np.full((k, M), np.nan), x[:-k]]


def against(x, lab):
    """x minus the middle of its own industry (5 or more members that day)."""
    d = pd.DataFrame(np.where(U, x, np.nan)).T
    m = d.groupby(lab).transform("median").where(d.groupby(lab).transform("count") >= 5)
    return (d - m).T.values


def industry(x, lab=IND2):
    d = pd.DataFrame(np.where(U, x, np.nan)).T
    return d.groupby(lab).transform("median").where(d.groupby(lab).transform("count") >= 5).T.values


neg = lambda x: -x
P = P.astype(np.float32)
year, half = lag(back(P - S, 231), 21).astype(np.float32), back(P - S, 126).astype(np.float32)
above = (P - pd.DataFrame(P).rolling(200).mean().values).astype(np.float32)
vol = pd.DataFrame(LR).rolling(252, min_periods=200).std().values.astype(np.float32)
strength = mean_rank([year, half, above], 3)
high = (P - pd.DataFrame(P).rolling(252, min_periods=200).max().values).astype(np.float32)
steady_climb = year / vol
bump = -vol
A, OCF = T["total_assets"], T["operating_cash_flow"]
gross = np.where(np.isfinite(T["gross_profit"]), T["gross_profit"], T["revenue"] - T["cost_of_revenue"])
z0 = lambda x: np.nan_to_num(np.abs(x))
known = np.where(np.isfinite(T["net_income"]) | np.isfinite(OCF), 1, np.nan)
book = np.where(np.isfinite(T["common_equity"]), T["common_equity"], T["total_equity"])
firm = V + z0(T["long_term_debt"]) - z0(T["cash_and_equivalents"])
paid = (z0(T["dividends_paid"]) + z0(T["share_repurchase"]) - z0(T["stock_issued"])) * known / V
one = {     # single signals, bigger = better
    "earnings yield": lambda: T["net_income"] / V, "cash yield": lambda: OCF / V, "free cash yield": lambda: (OCF - z0(T["capital_expenditure"])) / V, "operating profit against the whole firm": lambda: np.where(firm > 0, T["operating_income"] / firm, np.nan),
    "sales against price": lambda: T["revenue"] / V, "book against price": lambda: book / V, "money given back": lambda: paid,
    "gross profit on assets": lambda: gross / A, "return on assets": lambda: T["net_income"] / A, "operating profit on assets": lambda: T["operating_income"] / A, "cash behind the profit": lambda: (OCF - T["net_income"]) / A,
    "slow asset growth": lambda: neg(A / T["total_assets_ago"]), "fewer shares": lambda: neg(T["shares"] / T["shares_ago"]), "research against price": lambda: T["research_and_development"] / V,
    "sales growth": lambda: T["revenue"] / T["revenue_ago"], "sales speeding up": lambda: T["q_revenue"] / T["q_revenue_ago"] - T["q_revenue_before"] / T["q_revenue_before_ago"],
    "profit up, against price": lambda: (T["q_net_income"] - T["q_net_income_ago"]) / V, "operating profit up, against assets": lambda: (T["q_operating_income"] - T["q_operating_income_ago"]) / A,
    "strength": lambda: strength, "last year without last month": lambda: year, "last half year": lambda: half, "near its one-year high": lambda: high, "climb against its bumps": lambda: steady_climb, "calm": lambda: bump, "fell last month": lambda: neg(back(P, 21)),
    "leader of its industry": lambda: .5 * rk(against(half, IND3)) + .5 * rk(year), "strong industry": lambda: rk(industry(half)) + 1e-3 * rk(strength),
}
one = Shelf('one', {k: f for k, f in one.items()})
ins = pd.read_csv(LONG + "insiders.csv.xz", dtype={"cik": str})
ins = ins[ins.cik.isin(set(CIK))]
ins["row"] = known_from(ins.public, DATES)
ins = ins[ins.row < N]
where = {}
for j, c in enumerate(CIK):
    where.setdefault(c, []).append(j)


def people(rows, days=126):
    """How many different people did it in the last half year (each counted once a month)."""
    x = np.zeros((N, M), np.float32)
    g = rows.assign(m=rows.row // 21).drop_duplicates(["cik", "person", "m"])
    for c, r in zip(g.cik, g.row):
        x[r, where[c]] += 1
    y = np.cumsum(x, 0)
    return y - np.r_[np.zeros((days, M), np.float32), y[:-days]]


buys, sells = people(ins[(ins.code == "P") & (ins.usd >= 10000)]), people(ins[(ins.code == "S") & (ins.plan == 0) & (ins.usd >= 10000)])
one["insiders buying"] = np.where(buys > 0, buys, np.nan) + 1e-3 * rk(strength)
one["insiders, buyers less sellers"] = buys - sells / 4 + 1e-3 * rk(strength)
hold = pd.read_csv(LONG + "holders.csv.xz")
hold = hold[hold.k.isin(set(KS))]
kx = {k: j for j, k in enumerate(KS)}


def held(col):
    """From the 47th day after the quarter ends."""
    out = np.full((N, M), np.nan, np.float32)
    for q, g in hold.assign(v=col(hold)).groupby("quarter"):
        a = day((pd.Timestamp(q) + pd.Timedelta(days=47)).strftime("%Y-%m-%d"))
        out[a:min(a + 70, N)] = np.nan
        out[a:min(a + 70, N), [kx[k] for k in g.k]] = g.v.values
    return out


one["more managers buying than selling"] = held(lambda h: (h.new + h.up - h.down - h.gone) / h.pickers.clip(lower=20))
one["new managers coming in"] = held(lambda h: (h.new - h.gone) / h.pickers.clip(lower=20))
one["a big bet for its managers"] = held(lambda h: h.big / h.pickers.clip(lower=20))
o = one
cheap = mean_rank([o[k] for k in ("earnings yield", "cash yield", "free cash yield", "operating profit against the whole firm", "money given back")], 3)
good = mean_rank([o[k] for k in ("gross profit on assets", "return on assets", "operating profit on assets", "cash behind the profit", "fewer shares")], 3)
grow = mean_rank([o[k] for k in ("sales growth", "sales speeding up", "profit up, against price", "operating profit up, against assets")], 3)
people_ = mean_rank([o["insiders, buyers less sellers"], o["more managers buying than selling"], o["a big bet for its managers"]], 1)
lead, mom = o["leader of its industry"], strength


def mix(*a):
    """Ranks averaged; every part must be known."""
    return sum(rk(x) for x in a) / len(a)


def gate(score, test, floor):
    """Only stocks above the floor on the test may be bought."""
    return np.where(rk(test) >= floor, score, np.nan)


up = pd.Series(np.cumsum(np.log1p(SPY)))
calm_market = (up >= up.rolling(200, min_periods=1).mean()).values[:, None]
combos = {
    "MIX cheap (5 measures)": lambda: cheap, "MIX good business (5)": lambda: good, "MIX growing (4)": lambda: grow, "MIX people (insiders + managers)": lambda: people_,
    "MIX cheap + good": lambda: mix(cheap, good), "MIX cheap + strength": lambda: mix(cheap, mom), "MIX good + strength": lambda: mix(good, mom), "MIX growing + strength": lambda: mix(grow, mom), "MIX people + strength": lambda: mix(people_, mom),
    "MIX cheap + good + strength": lambda: mix(cheap, good, mom), "MIX good + growing + strength": lambda: mix(good, grow, mom), "MIX cheap + growing + strength": lambda: mix(cheap, grow, mom), "MIX cheap + good + growing + strength": lambda: mix(cheap, good, grow, mom),
    "MIX all five": lambda: mix(cheap, good, grow, mom, people_), "MIX leaders + good": lambda: mix(lead, good), "MIX leaders + growing": lambda: mix(lead, grow), "MIX leaders + good + growing": lambda: mix(lead, good, grow), "MIX leaders + good + growing + people": lambda: mix(lead, good, grow, people_),
    "MIX good + calm": lambda: mix(good, bump), "MIX good + growing + calm": lambda: mix(good, grow, bump), "MIX calm + strength": lambda: mix(bump, mom), "MIX cheap + good + calm": lambda: mix(cheap, good, bump),
    "STEPS strong industry, then good + growing": lambda: gate(mix(good, grow), industry(half), .7), "STEPS strong industry, then leaders + good + growing": lambda: gate(mix(lead, good, grow), industry(half), .7),
    "STEPS strong industry, then cheap + good": lambda: gate(mix(cheap, good), industry(half), .7), "STEPS strong stocks, then good + growing": lambda: gate(mix(good, grow), mom, .7), "STEPS strong stocks, then cheap + good": lambda: gate(mix(cheap, good), mom, .7),
    "STEPS good businesses, then strength": lambda: gate(mom, good, .7), "STEPS growing, then strength": lambda: gate(mom, grow, .7), "STEPS growing + good businesses, then strength": lambda: gate(mom, mix(good, grow), .7),
    "SWITCH strength while SPY is above its 200 days, else good + calm": lambda: np.where(calm_market, rk(mom), mix(good, bump)), "SWITCH good + growing + strength, else good + calm": lambda: np.where(calm_market, mix(good, grow, mom), mix(good, bump)),
    "BIG the biggest 30": lambda: V, "BIG biggest 200, then strength": lambda: gate(mom, V, .8), "BIG biggest 200, then good + growing + strength": lambda: gate(mix(good, grow, mom), V, .8), "BIG biggest 200, then leaders + good + growing": lambda: gate(mix(lead, good, grow), V, .8),
}
combos = Shelf('combos', combos)
IDEAS = {**one, **combos}
if len(sys.argv) > 2 and sys.argv[2] == "shares":          # only what used the wrong share counts until 12:50pm on Dec 28, 2026 (see lab.py)
    IDEAS = {k: v for k, v in IDEAS.items() if k == "fewer shares" or "good" in k or k == "MIX all five"}
    OUT = os.path.join(HERE, "long_ideas_fixed.csv")
START, HALF = "2012-01-03", day("2019-12-31")
if __name__ == "__main__":
    first = sys.argv[1] == "first"
    if first:
        rnd = []
        for s in range(60):
            p, a = run(np.random.default_rng(s).random((1, M)).repeat(N, 0), START, end=HALF)
            rnd.append(grade(p, a)["old"])
        limit = np.percentile(rnd, 95)
        print(f"60 random accounts, 2012-19: middle {np.median(rnd):+.1f}, 95% are under {limit:+.1f}\n{len(IDEAS)} ideas")
        rows = []
        for k, x in IDEAS.items():
            p, a = run(x, START, end=HALF)
            g = grade(p, a)
            ok = g["old"] >= 3 and g["won"] >= 6 and g["score"] >= 1.5 and g["old"] > limit
            rows.append(dict(idea=k, edge=round(g["old"], 1), won=g["won"], score=round(g["score"], 2), worst12=round(g["worst12"]), turnover=round(account.turn, 1), passed=ok, years=" ".join(f"{v:+.0f}" for v in g["by"].values())))
        d = pd.DataFrame(rows).sort_values("score", ascending=False)
        d.to_csv(OUT, index=False)
        print(d.to_string(index=False))
    else:
        d = pd.read_csv(OUT)
        for only in (True, False):
            print("\nPICKED ON 2012-19, NOW ON ALL YEARS" if only else "\nTHE REST, only to learn from (these no longer count)")
            for k in d[d.passed == only].idea:
                p, a = run(IDEAS[k], START)
                g = show(k, p, a)
                for c in ("new", "all", "won", "score", "worst12", "drop"):
                    d.loc[d.idea == k, "full_" + c] = round(float(g[c]), 2)
        d.to_csv(OUT, index=False)
