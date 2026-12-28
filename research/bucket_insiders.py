"""Bucket 5, insiders, tested as deep as the data goes (Dec 28, 2026). THE LIST WAS SAVED TO GITHUB BEFORE ANY RUN.     cd research && python bucket_insiders.py      results: bucket_insiders.csv
Open-market buys and sells of officers, directors and 10% owners, 2009 on. What the file knows: when it was public, who, bought or sold, by a plan made earlier or not, officer or not, dollars."""
from signal_lab import *

d = pd.read_csv(LONG + "insiders.csv.xz", dtype={"cik": str, "person": str})
where = {}
for j, c in enumerate(CIK):
    where.setdefault(c, []).append(j)
d = d[d.cik.isin(where)]
d["t"] = known_from(d.public, DATES)
d = d[d.t < N - 6].sort_values("t").reset_index(drop=True)
cum, V = np.cumsum(LR, 0, dtype=np.float64), value()


def main_class(c, t):
    js = where[c]
    ok = [j for j in js if CELL[t, j] >= 0]
    return ok[0] if ok else -1


d["j"] = [main_class(c, t) for c, t in zip(d.cik, d.t)]
first_seen = d.groupby("cik").t.transform("min")
B, S = d[(d.code == "P") & (d.usd >= 5000)].copy(), d[(d.code == "S") & (d.usd >= 5000)].copy()
for x in (B, S):                                     # what was known at the time about the person and the company
    x["prev_person"] = x.t - x.groupby(["cik", "person"]).t.shift(1)
    x["n_person"] = x.groupby(["cik", "person"]).cumcount()
    x["month"] = MONTH[x.t]
    past = {}
    usual = []
    for k, m in zip(zip(x.cik, x.person), x.month):  # did the same person do it in this month of the year in at least 2 of the last 3 years?
        h = past.setdefault(k, set())
        usual.append(sum(m - 12 * y in h for y in (1, 2, 3)) >= 2)
        h.add(m)
    x["usual"] = usual


def others(x, days):
    """Different people of the same company in the last `days` trading days, this one included; and any at all in the 2 years before."""
    n, quiet, hist = [], [], {}
    for c, p, t in zip(x.cik, x.person, x.t):
        h = hist.setdefault(c, [])
        n.append(len({q for q, u in h if t - u <= days} | {p}))
        quiet.append(not any(0 < t - u <= 504 for q, u in h[-400:]))
        h.append((p, t))
    return np.array(n), np.array(quiet)


B["n"], B["quiet"] = others(B, 21); S["n"], S["quiet"] = others(S[S.plan >= 0], 21)
known2y = lambda x: x.t >= 504
for x in (B, S):
    ok = x.j >= 0
    x.drop(x.index[~ok], inplace=True)
    x["mv"] = V[x.t, x.j]
    x["share"] = x.usd / x.mv
    x["year"] = cum[x.t, x.j] - cum[np.maximum(x.t - 252, 0), x.j]
    x["mon"] = cum[x.t, x.j] - cum[np.maximum(x.t - 21, 0), x.j]
day_sum = lambda x: x.groupby(["t", "j"]).share.transform("sum")
B["tot"], S["tot"] = day_sum(B), day_sum(S)
g = lambda x: (x.t.values, x.j.values)
F = S[S.plan == 0]
net = {}


def stopped():
    """Someone sold in at least 6 of the last 12 months, and now nobody has for 3 months."""
    x = np.zeros((N, M), bool); x[S.t, S.j] = True
    m = np.add.reduceat(x, np.arange(0, N, 21), axis=0) > 0
    m = m.astype(int)
    t, j = [], []
    for a in range(15, len(m)):
        for q in np.where((m[a - 3:a].sum(0) == 0) & (m[a - 4] > 0) & (m[a - 15:a - 3].sum(0) >= 6))[0]:
            t.append(a * 21); j.append(q)
    return np.array(t), np.array(j)


both = set(zip(F.cik, F.t // 21))
signals = {
    "BUY any, $5,000 or more": g(B), "BUY $100,000 or more": g(B[B.usd >= 1e5]), "BUY $1 million or more": g(B[B.usd >= 1e6]),
    "BUY by an officer": g(B[B.officer == 1]), "BUY by an officer, $100,000 or more": g(B[(B.officer == 1) & (B.usd >= 1e5)]), "BUY by a director or big owner, not an officer": g(B[B.officer == 0]),
    "BUY by 2 or more people in a month": g(B[B.n >= 2]), "BUY by 3 or more people in a month": g(B[B.n >= 3]), "BUY by 5 or more people in a month": g(B[B.n >= 5]),
    "BUY worth 0.1% or more of the company": g(B[B.tot >= .001]), "BUY worth 1% or more of the company": g(B[B.tot >= .01]),
    "BUY, first by anyone there in 2 years": g(B[B.quiet & known2y(B)]), "BUY, this person's first ever": g(B[(B.n_person == 0) & known2y(B)]), "BUY, this person's 4th or later": g(B[B.n_person >= 3]),
    "BUY that is not a yearly habit": g(B[~B.usual]), "BUY that is a yearly habit": g(B[B.usual]),
    "BUY after the stock fell 30%+ in a year": g(B[B.year < np.log(.7)]), "BUY after it fell 15%+ in a month": g(B[B.mon < np.log(.85)]), "BUY after it rose 30%+ in a year": g(B[B.year > np.log(1.3)]),
    "BUY, 3+ people, after a 30%+ fall": g(B[(B.n >= 3) & (B.year < np.log(.7))]), "BUY, 3+ people, after a 30%+ rise": g(B[(B.n >= 3) & (B.year > np.log(1.3))]),
    "BUY, officer, $100,000+, first by anyone in 2 years": g(B[(B.officer == 1) & (B.usd >= 1e5) & B.quiet & known2y(B)]),
    "BUY while nobody sold that month": g(B[[(c, t // 21) not in both for c, t in zip(B.cik, B.t)]]),
    "SELL without a plan, any": g(F), "SELL without a plan, $1 million or more": g(F[F.usd >= 1e6]), "SELL without a plan, $10 million or more": g(F[F.usd >= 1e7]), "SELL by an officer without a plan": g(F[F.officer == 1]),
    "SELL without a plan, 3+ people in a month": g(F[F.n >= 3]), "SELL without a plan, 5+ people in a month": g(F[F.n >= 5]), "SELL without a plan, 1%+ of the company": g(F[F.tot >= .01]),
    "SELL without a plan, first by anyone in 2 years": g(F[F.quiet & known2y(F)]), "SELL without a plan, not a yearly habit": g(F[~F.usual]), "SELL without a plan, a yearly habit": g(F[F.usual]),
    "SELL after the stock fell 30%+ in a year": g(F[F.year < np.log(.7)]), "SELL after it rose 50%+ in a year": g(F[F.year > np.log(1.5)]), "SELL by a plan made earlier": g(S[S.plan == 1]),
    "STOPPED: sold most months, now silent for 3": stopped(),
}
if __name__ == "__main__":
    print("buys", len(B), "sells", len(S), "from", DATES[d.t.min()])
    bucket(signals, "bucket_insiders.csv")
