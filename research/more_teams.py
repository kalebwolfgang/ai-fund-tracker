"""Three to five teams: what 50 years say should be added, tested in our own account (Dec 28, 2026, 10:45pm). SAVED TO GITHUB BEFORE ANY RUN.       python more_teams.py       results: more_teams.csv
sixty_years.py: climb + research were ahead of the S&P 500 in 1976-89, 1990-99 and 2000-11, which nobody had looked at. Of 151 other signals the ones that lift the pair in every span are mostly three kinds:
  shares   companies whose number of shares shrinks, that pay out more than they raise (ShareIss1Y, ShareIss5Y, NetPayoutYield, XFIN)
  profit   much gross profit or cash profit for their assets (GP, CBOperProf, OperProf, RoE)
  cheap    the whole firm costs little for its operating profit (EntMult, PayoutYield)
IN OUR ACCOUNT (1,000 biggest, 30 stocks a team, 0.15% a trade): shares = rank of (fewer shares than a year ago) + rank of (buybacks + dividends - new stock, for the price); profit = gross profit on assets + operating profit on assets; cheap = operating profit against the whole firm + cash against price.
PART 1, 50 years, each kind as the average of its signals above: 2, 3, 4, 5 teams, equal parts. PART 2, our account 2012-26: the same line-ups plain, with news, with managers, with both. Fixed: equal parts, evened out every 63 days.
What would be a STEP FORWARD: a higher yearly ratio than two teams in all four spans of part 1 AND a higher score in both halves of part 2. LUCK in part 2: 200 random third teams from the same 1,000 stocks."""
import contextlib
import io
import os
import sys
sys.argv = [sys.argv[0]]
from sixty_years import *
K = {"climb": ["Mom12m", "Mom6m", "High52"], "research": ["RD"], "shares": ["ShareIss1Y", "ShareIss5Y", "NetPayoutYield", "XFIN"], "profit": ["GP", "CBOperProf", "OperProf", "RoE"], "cheap": ["EntMult", "PayoutYield"]}
Z = pd.DataFrame({k: mix(v) for k, v in K.items()}); LINE = [("climb", "research"), ("climb", "research", "shares"), ("climb", "research", "profit"), ("climb", "research", "cheap"), ("climb", "research", "shares", "profit"), ("climb", "research", "shares", "cheap"), ("climb", "research", "shares", "profit", "cheap"), ("shares",), ("profit",), ("cheap",), ("climb", "shares"), ("research", "shares")]
print("PART 1, 50 years, before costs: points a year over the S&P 500 (yearly ratio)")
for l in LINE:
    r = mix(list(l), Z); g = {k: grade(r, k) for k in SPAN}; print(f"  {' + '.join(l):46} " + " | ".join(f"{k} {g[k][0]:+5.1f} ({g[k][2]:+.2f})" for k in ("1976-89", "1990-99", "2000-11", "2012-25", "all")) + f" | score {g['all'][1]:.1f} | worst 12 months {g['all'][3]:+.0f}")
e = np.log1p(Z).sub(np.log1p(SP), axis=0); e = e.groupby(np.arange(len(e)) // 3).sum(); print("  how alike (quarters):\n", e.corr().round(2).to_string())
with contextlib.redirect_stdout(io.StringIO()):
    from non_tech import *
    from break_news import grade as grade_
g2 = lambda p, a, b: grade_(p, a, b); full_ = lambda n: full("results", n); av_ = lambda *x: np.nanmean(np.stack(x), 0)
np.seterr(all="ignore"); c5 = lambda x: np.where(np.isfinite(x), x, np.nan)
Q = {"climb": S, "research": RS, "shares": pct(av_(1 - full_("more shares than a year ago"), pct(av_(full_("buybacks against price"), full_("dividends against price"), 1 - full_("new stock sold against price"))))), "profit": pct(av_(full_("gross profit on assets"), full_("operating profit on assets"))), "cheap": pct(av_(full_("operating profit against the whole firm"), full_("cash against price")))}
aw = c(full("managers", "average weight")); Hn = news_(); HLP = {"plain": lambda x: x, "news": lambda x: pct(x) + .25 * Hn, "managers": lambda x: np.where(ON & (aw > .2), x, np.nan), "both": lambda x: np.where(ON & (aw > .2), pct(x) + .25 * Hn, np.nan)}
TT = {(k, h): team(f(x)) for k, x in Q.items() for h, f in HLP.items()}; H4 = (("2012-01-03", "2019-01-01"), ("2019-01-01", "2027-01-01"), ("2012-01-03", "2027-01-01")); worst = lambda p: (lambda l: (l[252:] - l[:-252]).min() * 100)(np.log(p) - np.log(SP_)); from all_in import SP as SP_
won = lambda p: sum((p[j] / p[i]) > (SP_[j] / SP_[i]) for y in range(2012, 2027) for i, j in [(max(day(f"{y}-01-01") - 1 - A0, 0), min(day(f"{y + 1}-01-01") - 1 - A0, len(p) - 1))])
print("PART 2, our account 2012-26, after costs"); rows = []
for h in HLP:
    for l in LINE:
        p = together([TT[(k, h)] for k in l]) if len(l) > 1 else TT[(l[0], h)]; g = [v for a, b in H4 for v in g2(p, a, b)]; rows.append((" + ".join(l), h, *g, won(p), worst(p))); print(f"  {h:9} {' + '.join(l):46} 2012-18 {g[0]:+5.1f} ({g[1]:+.1f}) | 2019-26 {g[2]:+5.1f} ({g[3]:+.1f}) | all {g[4]:+5.1f} ({g[5]:+.1f}) | won {won(p)} of 15 | worst 12 months {worst(p):+.0f}")
pd.DataFrame(rows, columns=["teams", "helpers", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv(os.path.join(HERE_, "more_teams.csv"), index=False)
q = np.array([[v for a, b in H4 for v in g2(together([TT[("climb", "plain")], TT[("research", "plain")], team(np.where(ON, np.random.default_rng(i).random(M)[cj], np.nan))]), a, b)] for i in range(200)]); print("  random third team, plain: score 2012-18 middle %.1f (best 5%% %.1f), 2019-26 %.1f (%.1f), all %.1f (%.1f)" % tuple(v for k in (1, 3, 5) for v in (np.median(q[:, k]), np.quantile(q[:, k], .95))))
