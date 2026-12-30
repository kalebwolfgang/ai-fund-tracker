"""What if we only owned companies that are on ALL THREE lists at once: Climb, Research and Votes? (Kaleb, Dec 30, 2026, 10:50am.)      python all_three.py      after k7_today.py; results: all_three.csv, all_three_owned.csv
WRITTEN AND SAVED TO GITHUB BEFORE THE FIRST RUN. The lists are the tested K7's own (2012 to Nov 2026, 1,000 biggest companies of each day, gone ones too). Looked at every 21 trading days from seven start days, filled at the next close, 0.15% a trade, never a new buy of a stock that ran too far, equal money.
  STRICT   buy: among the best 30 of Climb, the best 30 of Research and the best 10 of Votes. Keep while still among the best 90, 90 and 25 (K7's own rule for staying).
  LOOSE    buy and keep: among the best 90, 90 and 25.
  WIDE     buy and keep: among the best 90 of each.
MONEY: all of it in the companies that qualify, however few; SPY when there is none. Second way: 10% each at most, the rest in SPY.
FAIR COMPARISON: (1) K7 itself and each list alone. (2) The same number of stocks taken from the best of Votes alone. (3) 200 times the same number of stocks drawn by chance from the best 25 of Votes: does agreeing add anything to being a good tech stock? (4) Every stock on 1, 2 or 3 of the strict lists: its lead over SPY in the next 21, 63 and 252 trading days.
IT IS BETTER THAN K7 ONLY IF it is ahead of K7 in 2012-18 AND in 2019-26, with a score at least as high. Score = lead a year over its luck (t-value of daily lead), the one used for K7."""
"""RESULT (Dec 30, 2026, 11:15am): 33.0% a year against 29.0% for K7 and 14.4% for SPY, but score 2.7 against 5.3, deepest loss -49%, worst 12 months -35%. It owns about ONE stock on average, none on 30% of days. Without Micron no lead in 2012-18, without Intel 4 points instead of 17.5 since 2019.
Not better than K7 (score lower in both halves). WORTH A TEST OF ITS OWN: the more lists a stock is on, the better: +7, +16, +30 points over SPY in 12 months on 1, 2, 3 lists (1,087, 193 and 32 different companies). Idea: more money in stocks on 2 or 3 lists, inside K7. """
SRCF = open("k7_today.py").read(); exec(SRCF[:SRCF.index("K6_, K7_ = k6h(False)[0]")])
import collections
PC, PR, PV = order(C1[0]), order(C2[0]), order(sv)
nD_ = len(D); top_ = lambda p, d, n: [int(j) for j in p[d][:n] if j >= 0]
lists = {n: ([set(top_(PC, d, a)) & set(top_(PR, d, b)) & set(top_(PV, d, c)) for d in range(nD_)]) for n, (a, b, c) in {"best": (30, 30, 10), "stay": (90, 90, 25), "wide": (90, 90, 90)}.items()}
WAYS = {"STRICT": ("best", "stay"), "LOOSE": ("stay", "stay"), "WIDE": ("wide", "wide")}


def play(buy, keep, most=1.):
    """buy(d, owned), keep(d) -> stocks. The average of seven start days, as growth of $1 from day A0; how many it owned."""
    tot, owned = 0, []
    for f in OFF:
        w, idle, out, n_ = {}, 1., [1.], []
        for t in range(A0, N - 1):
            for j in w: w[j] *= 1 + float(R[t + 1, j])
            idle *= 1 + float(SPY[t + 1])
            for j in [j for j in w if GONE[t + 1, j]]: idle += w.pop(j)
            d = ROW[f][t]
            if d >= 0:
                T = idle + sum(w.values()); st = [j for j in w if j in keep(d)]; nw = [j for j in buy(d) if j not in w and not FAR[d, j]]; own = st + nw
                z = {j: T * min(1 / len(own), most) for j in own}; cost = .0015 * (sum(abs(z.get(j, 0) - w.get(j, 0)) for j in set(z) | set(w)) + abs(T - sum(z.values()) - idle)); k = 1 - cost / T
                w = {j: v * k for j, v in z.items()}; idle = T * k - sum(w.values())
            n_.append(len(w)); out.append(idle + sum(w.values()))
        tot = tot + np.array(out); owned.append(n_)
    return tot / len(OFF), np.array(owned)


if __name__ == "__main__":
    NAMES_ = ["lead 2012-18", "score 2012-18", "worst year 2012-18", "deepest fall 2012-18", "lead 2019-26", "score 2019-26", "worst year 2019-26", "deepest fall 2019-26", "lead", "score", "worst year", "deepest fall"]
    rows = []
    def note3(n, p, c=None):
        r = row(p)[:12]; m = [round(float(x), 2) for x in ((c.mean(), np.median(c), (c == 0).mean() * 100, (c == 1).mean() * 100) if c is not None else (np.nan,) * 4)]
        yr = (p[-1] ** (252 / (len(p) - 1)) - 1) * 100; rows.append((n, round(yr, 1), *[round(float(x), 2) for x in r], *m)); print(n.ljust(44), "a year", round(yr, 1), "|", "  ".join(f"{a} {b:.1f}" for a, b in zip(("12-18", "score", "worst", "fall", "19-26", "score", "worst", "fall", "ALL", "score", "worst", "fall"), r)), "| owns", m, flush=True)
    def play2(P, n, keep):                                     # one list by my own code, to check play() against the tested code
        S = [top_(P, d, keep) for d in range(nD_)]; own_ = {}
        tot = 0
        for f in OFF:
            w, out = {}, [1.]
            for t in range(A0, N - 1):
                for j in w: w[j] *= 1 + float(R[t + 1, j])
                g = sum(w.pop(j) for j in [j for j in w if GONE[t + 1, j]]); d = ROW[f][t]
                if g and w: q = sum(w.values()); w = {j: v * (1 + g / q) for j, v in w.items()}
                if d >= 0:
                    T = sum(w.values()) or 1.; st = [j for j in S[d] if j in w][:n]; nw = [j for j in top_(P, d, 900) if j not in w and not FAR[d, j]][:n - len(st)]; z = {j: T / n for j in st + nw}
                    k = 1 - .0015 * sum(abs(z.get(j, 0) - w.get(j, 0)) for j in set(z) | set(w)) / T; w = {j: v * k for j, v in z.items()}
                out.append(sum(w.values()))
            tot = tot + np.array(out)
        return tot / len(OFF)
    print("my code against the tested code (votes, 10 of 25, equal): growth", round(play2(PV, 10, 25)[-1], 2), "and", round(acc(sv, 10, 25, FAR)[-1], 2))
    note3("K7", k6h(True, **K_)[0]); note3("SPY", SP)
    for n, p in (("Climb alone", acc(C1[0], 30, 90, FAR)), ("Research alone", acc(C2[0], 30, 90, NO)), ("Votes alone (equal money)", acc(sv, 10, 25, FAR))): note3(n, p)
    keepc = {}
    for n, (x, y) in WAYS.items():
        for most in (1., .1):
            p, c = play(lambda d: lists[x][d], lambda d: lists[y][d], most); keepc[n] = c; note3(f"{n}, " + ("all the money" if most == 1 else "10% each at most, rest SPY"), p, c)
    size = [int(round(np.mean([len(lists["best"][d])]))) for d in range(nD_)]
    first = lambda d: [j for j in top_(PV, d, 60) if not FAR[d, j]][:max(size[d], 0)]
    note3("as many, simply the best of Votes", *play(first, lambda d: set(first(d))))
    note3("STRICT lists, sold when off the strict lists", *play(lambda d: lists["best"][d], lambda d: lists["best"][d]))
    rg = np.random.default_rng(3); L_ = []
    for i in range(200):
        pick = [set(rg.permutation([j for j in top_(PV, d, 25) if not FAR[d, j]])[:size[d]].tolist()) for d in range(nD_)]
        L_.append(row(play(lambda d: pick[d], lambda d: pick[d])[0])[8])
    s_ = row(play(lambda d: lists["best"][d], lambda d: lists["best"][d])[0])[8]
    print("by chance from the best 25 of Votes, 200 times: middle lead", round(np.median(L_), 1), "best tenth", round(np.quantile(L_, .9), 1), "| STRICT beats", f"{np.mean(np.array(L_) < s_):.0%}")
    pd.DataFrame(rows, columns=["what", "a year", *NAMES_, "owns on average", "owns usually", "% of days nothing", "% of days one stock"]).to_csv("all_three.csv", index=False)
    print("\nEVERY STOCK ON 1, 2 OR 3 STRICT LISTS: lead over SPY, points (average, middle, how often ahead)"); o = []
    for d in range(nD_):
        q = int(D[d]); A = [set(top_(P, d, n)) for P, n in ((PC, 30), (PR, 30), (PV, 10))]; k_ = collections.Counter(j for x in A for j in x)
        for j, k in k_.items():
            if not FAR[d, j]: o.append((d, j, k, "+".join(n for n, x in zip(("Climb", "Research", "Votes"), A) if j in x), *[float(np.expm1(CL[q + 1 + h, j] - CL[q + 1, j]) - np.expm1(LS[q + 1 + h] - LS[q + 1])) * 100 if q + 1 + h < N else np.nan for h in (21, 63, 252)]))
    o = pd.DataFrame(o, columns=["d", "j", "lists", "which", "1 month", "3 months", "12 months"])
    for c in ("lists", "which"):
        g = o.groupby(c); print(pd.concat({h: g[h].agg(["mean", "median", lambda x: (x.dropna() > 0).mean() * 100]).round(1).set_axis(["avg", "mid", "ahead%"], axis=1) for h in ("1 month", "3 months", "12 months")}, axis=1).assign(n=g.size(), stocks=g.j.nunique()).to_string())
    z = o[o.lists == 3].assign(day=lambda x: [DATES[D[i]] for i in x.d], stock=lambda x: [str(SY[j]) for j in x.j]); z["year"] = z.day.str[:4]
    print("\nwho was on all three, by year:"); print(z.groupby("year").stock.apply(lambda x: ", ".join(f"{a} {b}" for a, b in x.value_counts().head(9).items())).to_string()); print("last day:", DATES[D[-1]], [str(SY[j]) for j in lists["best"][-1]], "| staying:", [str(SY[j]) for j in lists["stay"][-1]])
    top = z.groupby("stock")["12 months"].agg(["size", "mean"]).sort_values("size", ascending=False); top.round(1).to_csv("all_three_owned.csv")
    # without its luckiest stock
    for s0 in top.index[:3]:
        j0 = {j for j in range(M) if str(SY[j]) == s0}; note3(f"STRICT without {s0}", *play(lambda d: lists["best"][d] - j0, lambda d: lists["stay"][d] - j0))
