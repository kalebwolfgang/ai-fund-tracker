"""A team that makes money outside tech (Dec 28, 2026). SAVED TO GITHUB BEFORE ANY RUN.      python non_tech.py      results: non_tech.csv, non_tech_mix.csv          needs all_in.py prep and line_up
STOCKS. The 1,000 biggest less computers and machines, chips and electronics, software and internet (SIC 35, 36, 73). 30 stocks, kept while in the best 90, seven start days, 0.15% a trade, like the other teams.
NUMBERS. 26, each with ONE direction fixed here by common sense, and each in two forms: against all non-tech stocks, and only against its own industry (12 industries). Idea A = the climb inside its industry. Idea B = profit growth for the price.
THREE MIXES fixed here: "riser" (climb in its industry + profit up for the price + how the stock took its newest report), "bargain" (profit, cash and buybacks for the price + profit on assets, in its industry), "both" = riser + bargain.
CHOOSE ON SOME YEARS, JUDGE ON OTHERS. Best score of 2012-18 is judged on 2019-26, and the other way round. A number is a FIND if it beats SPY in both halves AND beats 95 of 100 random non-tech teams (200 of them) in the half it wasn't chosen on.
THE POINT is the whole: next to climb and research as a third team, does it raise the score in both halves, more than 95 of 100 random non-tech teams do? Also with the managers rule in all teams. And how alike are the good and bad quarters of the teams (link, 1 = the same, 0 = nothing to do with each other)?"""
import sys
sys.argv = [sys.argv[0]]
from break_news import *

F_ = {(b, n): f for b, n, f in names()}; full = lambda b, n: feature(np.load(F_[(b, n)], mmap_mode="r")); cj = np.maximum(COL, 0)
G2 = np.full(100, 11)
for i, z in enumerate(((60, 61), (63, 64), (62, 65, 67), (28,), (38, 80), (13, 29, 46), (49,), (10, 12, 14, 24, 26, 30, 32, 33), (15, 16, 17, 34, 37, 40, 42, 44, 45, 47), (20, 21, 22, 23, 25, 31, 39), tuple(range(50, 60)))):
    G2[list(z)] = i
NT = ON & ~np.isin(SIC[cj], (35, 36, 73)); IND = np.where(NT, G2[np.minimum(SIC, 99)][cj], -1)


def inside(x):
    """Rank among the stocks of its own industry (at least 8 known)."""
    out = np.full(x.shape, np.nan, np.float32)
    for g in range(12):
        z = np.where(IND == g, x, np.nan); ok = np.isfinite(z).sum(1) >= 8; r = pd.DataFrame(z).rank(axis=1, pct=True).values; n = np.isfinite(z).sum(1)[:, None]; out = np.where((IND == g) & ok[:, None], r - .5 / np.maximum(n, 1), out)
    return out


nt = lambda x: pct(np.where(NT, x, np.nan)); LISTED = [("prices", "last 6 months", 1), ("prices", "year without the last month", 1), ("prices", "steady climb", 1), ("prices", "below its one-year high", 0), ("prices", "bumps, year", -1), ("prices", "its industry, half year", 1),
    ("results", "profit up, against price", 1), ("results", "operating profit up, against assets", 1), ("results", "margin up in a year", 1), ("results", "sales growth, year", 1), ("results", "sales speeding up", 1), ("results", "profit against price", 1), ("results", "cash against price", 1),
    ("results", "free cash against price", 1), ("results", "operating profit against the whole firm", 1), ("results", "gross profit on assets", 1), ("results", "operating profit on assets", 1), ("results", "buybacks against price", 1), ("results", "more shares than a year ago", -1), ("results", "assets growing", -1),
    ("results", "how the stock took its newest report", 1), ("results", "cash behind the profit", 1), ("insiders", "people buying, year", 1), ("managers", "raised less cut", 1), ("managers", "average weight", 1), ("managers", "big bets", 1)]
HALF = (("2012-01-03", "2019-01-01"), ("2019-01-01", "2027-01-01")); g4 = lambda p: [v for a, b in HALF for v in grade(p, a, b)]
sg = lambda b, n, d: (lambda x: x if d >= 0 else 1 - x)(full(b, n))
N_ = {"the climb (as in the combo)": S, **{f"{n}": sg(b, n, d) for b, n, d in LISTED}}
T_ = {**{(k, "all non-tech"): nt(x) for k, x in N_.items()}, **{(k, "in its industry"): inside(x) for k, x in N_.items()}}
av = lambda *k: (lambda z: np.where(np.isfinite(z).sum(0) >= len(k) - 1, np.nanmean(z, 0), np.nan))(np.stack([T_[(a, "in its industry")] for a in k]))
np.seterr(all="ignore"); riser = av("the climb (as in the combo)", "profit up, against price", "how the stock took its newest report"); bargain = av("profit against price", "cash against price", "buybacks against price", "operating profit on assets")
T_[("MIX riser", "in its industry")], T_[("MIX bargain", "in its industry")], T_[("MIX both", "in its industry")] = nt(riser), nt(bargain), nt(nt(riser) + nt(bargain))
PL = {k: team(x) for k, x in T_.items()}; RN = [team(np.where(NT, np.random.default_rng(i).random(M)[cj], np.nan)) for i in range(200)]; rn = np.array([g4(p) for p in RN]); r3 = np.array([g4(together([ST, RT, p])) for p in RN]); base = g4(BASE)
print(f"random non-tech teams: 2012-18 middle {np.median(rn[:, 0]):+.1f}, best 5% {np.quantile(rn[:, 0], .95):+.1f} | 2019-26 {np.median(rn[:, 2]):+.1f}, {np.quantile(rn[:, 2], .95):+.1f} | as third team score {np.median(r3[:, 1]):.1f} (best 5% {np.quantile(r3[:, 1], .95):.1f}) and {np.median(r3[:, 3]):.1f} ({np.quantile(r3[:, 3], .95):.1f}); the combo alone {base[1]:.1f} and {base[3]:.1f}")
qs = lambda p: (lambda d: d[:len(d) // 63 * 63].reshape(-1, 63).sum(1))(np.diff(np.log(p)) - np.diff(np.log(SP))); link = lambda a, b: np.corrcoef(qs(a), qs(b))[0, 1]; out = []
for k, p in PL.items():
    g, t = g4(p), g4(together([ST, RT, p])); out.append((*k, *g, (rn[:, 0] < g[0]).mean() * 100, (rn[:, 2] < g[2]).mean() * 100, t[1], t[3], (r3[:, 1] < t[1]).mean() * 100, (r3[:, 3] < t[3]).mean() * 100, link(p, ST), link(p, RT)))
o = pd.DataFrame(out, columns=["number", "form", "old", "old_score", "new", "new_score", "old_beats_random", "new_beats_random", "third_old_score", "third_new_score", "third_old_beats", "third_new_beats", "like_climb", "like_research"]).round(2); o.to_csv(os.path.join(HERE_, "non_tech.csv"), index=False)
print("link climb and research", round(link(ST, RT), 2)); print(o.sort_values("old_score", ascending=False).to_string(index=False))
