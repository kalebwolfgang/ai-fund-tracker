"""SPY's split + the two-team combo + an extra bet on the winning industry (Kaleb, Dec 28, 2026, 9pm). SAVED TO GITHUB BEFORE ANY RUN.      python combo_split.py       results: combo_split.csv
EACH OF 11 INDUSTRIES gets its share of the market's money. Inside it the two teams of the combo pick, half each: climb and research (30 stocks a team in tech, 10 elsewhere). Where too few companies do research, that half sits in the industry's ETF.
THE BET. The industry that did best (its ETF) over the last 3 or 12 months gets 1.5 or 2 times its share, the rest give up the same part. KALEB'S PULL-BACK: after 4 quarters in a row as the winner, back to 1x or down to half. Every 63 trading days, average of three start months.
TWO WAYS to combine: (1) the split with the combo picking inside; (2) half the money in that, half in the combo as it is. Each plain and with the news and managers helpers.
FAIR? The bet is judged against 100 accounts whose "winner" is drawn at random each quarter, on the same picks."""
import contextlib
import io
import sys
with contextlib.redirect_stdout(io.StringIO()):
    src = open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "winner_bet_etfs.py")).read(); exec(src[:src.index('for nm, H in (("ETFs"')])
out.clear(); two2 = lambda f: {e: together([in_sector(f(S), e, *((30, 90) if e == "XLK" else (10, 30))), in_sector(f(RS), e, *((30, 90) if e == "XLK" else (10, 30)))]) for e in E_}
D1, D2 = two2(lambda x: x), two2(hlp); BET = {"no bet": None, "3m, 1.5x, 4 in a row: 1x": (63, 1.5, 4, 1.), "3m, 2x, 4 in a row: 1x": (63, 2., 4, 1.), "12m, 1.5x, 4 in a row: 1x": (252, 1.5, 4, 1.), "12m, 1.5x, 4 in a row: half": (252, 1.5, 4, .5), "12m, 2x, no pull back": (252, 2., None, 1.), "12m, 2x, 4 in a row: 1x": (252, 2., 4, 1.), "12m, 2x, 4 in a row: half": (252, 2., 4, .5)}
for nm, H, whole in (("combo inside the split", D1, BASE), ("the same + news, managers", D2, tr)):
    P = [H[e] for e in E_]
    for k, b in BET.items():
        p = mean(P, W_) if b is None else together([mean(P, bets(*b, 0, o)[0]) for o in (0, 21, 42)]); tell(f"{nm}: {k}", p); tell(f"   half that, half the combo", together([p, whole]))
tell("the combo", BASE); tell("combo + news + managers (third account)", tr)
rng = np.random.default_rng(5); P = [D2[e] for e in E_]; r_ = []
for i in range(100):
    f = np.ones((len(E_), N - A0 - 1))
    for a in range(0, N - A0 - 1, 63):
        f[rng.integers(0, len(E_)), a:a + 63] = 2.
    g = f * W_; on = f != 1; x = np.where(on, g, W_ * (1 - ((g - W_) * on).sum(0) / (W_ * ~on).sum(0))); r_.append(g6(mean(P, x), SP))
r_ = np.array(r_); print("random 'winner' at 2x on the picks with news and managers: 2012-18 middle %+.1f, best 5%% %+.1f | 2019-26 %+.1f, %+.1f | all score best 5%% %.1f" % (np.median(r_[:, 0]), np.quantile(r_[:, 0], .95), np.median(r_[:, 2]), np.quantile(r_[:, 2], .95), np.quantile(r_[:, 5], .95)))
pd.DataFrame(out, columns=["name", "old", "old_score", "new", "new_score", "all", "all_score", "etf_old", "etf_new", "won", "worst12"]).round(2).to_csv(os.path.join(HERE_, "combo_split.csv"), index=False)
