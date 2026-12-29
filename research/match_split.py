"""SPY's own split, but the best of each area (Kaleb's idea, Dec 28, 2026, 9pm). SAVED TO GITHUB BEFORE ANY RUN OF THIS PART.      python match_split.py       results: match_split.csv
THE ACCOUNT. If tech is half of the market's money today, half of the account is tech, and so on for 11 industries. In each only the best stocks: 30 in tech, 10 in every other industry (kept while in the best three times as many). Money without a pick sits in that industry's ETF.
WHICH RULE WHERE, two groups only, tech and everything else, because choosing a rule for each of 11 industries is mostly luck (own_etf.py):
  A  CLEAN: for each group the number with the best score against its own ETFs in 2012-18, judged on 2019-26; and the other way round.
  B  TWO RULES A GROUP, half the money each: tech = climb + research (the combo's), the rest = research + buybacks. Seen on all years, so weaker proof.
  C  B with the managers rule and the news. Also seen.
AGAINST: SPY; the same split held in ETFs; 200 accounts with the same split and random stocks. Also: half this and half the combo."""
import contextlib
import io
with contextlib.redirect_stdout(io.StringIO()) as say:
    from own_etf import *
print(say.getvalue()[say.getvalue().index("2 POOLED"):say.getvalue().index("3 the ETFs")])
worst = lambda p: (lambda l: (l[252:] - l[:-252]).min() * 100)(np.log(p) - np.log(SP)); ETFS_ = mean([ETF[e] for e in E_], W_); out = []
won = lambda p: sum((p[j] / p[i]) > (SP[j] / SP[i]) for y in range(2012, 2027) for i, j in [(max(day(f"{y}-01-01") - 1 - A0, 0), min(day(f"{y + 1}-01-01") - 1 - A0, len(p) - 1))])


def split(tech, rest, nt=30):
    """tech, rest: lists of scores, equal parts."""
    two_ = lambda ps: ps[0] if len(ps) == 1 else together(ps); return mean([two_([in_sector(x, e, nt, nt * 3) for x in tech]) if e == "XLK" else two_([in_sector(x, e) for x in rest]) for e in E_], W_)


def tell(n, p):
    g, h = g6(p, SP), g6(p, ETFS_); out.append((n, *g, h[0], h[2], won(p), worst(p))); print(f"{n:52} against SPY {line(g)} | won {won(p)} of 15, worst 12 months {worst(p):+.0f} | against the same split in ETFs {h[0]:+.1f} / {h[2]:+.1f}", flush=True)


T30 = {k: g6(in_sector(x, "XLK", 30, 90), ETF["XLK"]) for k, x in X.items()}; O10 = {k: g6(pool(k), B10) for k in X}
for a, w in ((1, "2012-18, judged on 2019-26"), (3, "2019-26, judged on 2012-18")):
    t, r = max(T30, key=lambda k: T30[k][a]), max(O10, key=lambda k: O10[k][a]); tell(f"A chosen on {w[:7]}: tech {t[:16]}, rest {r[:14]}", split([X[t]], [X[r]]))
bb = X["buybacks against price"]; tell("B tech climb + research, rest research + buybacks", split([S, RS], [RS, bb]))
hlp = lambda x: np.where(k20, pct(x) + .25 * Hn, np.nan); tell("C the same with managers and news", split([hlp(S), hlp(RS)], [hlp(RS), hlp(bb)])); C = split([hlp(S), hlp(RS)], [hlp(RS), hlp(bb)]); mg = lambda x: np.where(k20, x, np.nan); tell("C only the managers rule", split([mg(S), mg(RS)], [mg(RS), mg(bb)]))
tell("B, 15 in tech", split([S, RS], [RS, bb], 15)); tell("only tech picked, the rest in ETFs", mean([together([in_sector(S, e, 30, 90), in_sector(RS, e, 30, 90)]) if e == "XLK" else ETF[e] for e in E_], W_)); tell("tech in XLK, only the rest picked", mean([ETF[e] if e == "XLK" else together([in_sector(RS, e), in_sector(bb, e)]) for e in E_], W_))
tell("the split in ETFs", ETFS_); tell("the combo", BASE); tr = together([team(hlp(S)), team(hlp(RS))]); tell("combo + news + managers (third account)", tr); tell("half third account, half C", together([tr, C]))
q = [mean([in_sector(np.random.default_rng(i).random(M)[cj], e, 30, 90) if e == "XLK" else RND[i][e] for e in E_], W_) for i in range(200)]; q = np.array([g6(p, SP) for p in q]); print("random stocks, same split: 2012-18 middle %+.1f, best 5%% %+.1f | 2019-26 %+.1f, %+.1f | all score best 5%% %.1f" % (np.median(q[:, 0]), np.quantile(q[:, 0], .95), np.median(q[:, 2]), np.quantile(q[:, 2], .95), np.quantile(q[:, 5], .95)))
print("tech share now", sh[-1, 0].round(2), {e: v for e, v in zip(E_, sh[-1].round(2))})
pd.DataFrame(out, columns=["name", "old", "old_score", "new", "new_score", "all", "all_score", "etf_old", "etf_new", "won", "worst12"]).round(2).to_csv(os.path.join(HERE_, "match_split.csv"), index=False)
