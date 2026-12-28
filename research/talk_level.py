"""After the saved tests of talk.py: the one number that passed, how much developers talk about a company, inside the account of all_in.py, with and without tech, next to QQQ (Dec 28, 2026).   python talk_level.py"""
from break_news import *
F=dict(np.load("/tmp/talk.npz")); H=news_(); plain=go(0*H); x=feature(F["dev level"].astype(np.float32)); sic=SIC[np.maximum(COL,0)]; te=np.isin(sic,(35,36,73))
print("tech share of stocks with numbers %.0f%%, of best tenth %.0f%%"%(100*te[np.isfinite(x)].mean(),100*te[np.nan_to_num(x)>.9].mean()))
for w in (.1,.25): tell(f"dev level as help {w}", go(np.where(np.isfinite(x),x,.5),w), plain)
tell("dev level third team", together([ST,RT,team(x)]), plain); tell("dev level alone", team(x), plain)
y=np.where(te,np.nan,x); tell("dev level alone, no tech", team(y), plain)
i=len(D)-1; print([meta["SYM"][j] for j in COL[i][np.argsort(-np.nan_to_num(x[i],nan=-1))[:20]]])
q = pd.read_csv(os.path.join(HERE_, "..", "data", "long", "funds_1999.csv")); q = q[q.etf == "QQQ"].set_index("day"); lv = ((q.close + q.dividend.fillna(0)) / q.close.shift(1)).fillna(1).cumprod().reindex(DATES).ffill().values[A0:]; tell("QQQ", lv / lv[0], plain)
rn = [grade(team(np.where(np.isfinite(x), np.random.default_rng(i).random(M)[np.maximum(COL, 0)], np.nan)), *SPANS[3]) for i in range(100)]; rn = np.array(rn); print("100 random teams of the talked-about companies: middle %+.1f, best 5%% %+.1f, best score 5%% %.1f" % (np.median(rn[:, 0]), np.quantile(rn[:, 0], .95), np.quantile(rn[:, 1], .95)))
