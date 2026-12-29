"""The winner bet of gather/winner_bet.py with what you can really buy: the 11 industry ETFs at the market's split since 2012, against SPY (Dec 28, 2026). SAVED TO GITHUB BEFORE ANY RUN.     python winner_bet_etfs.py      results: winner_bet_etfs.csv
Every 63 trading days the ETF that did best over the last 3, 6 or 12 months gets 1.5 or 2 times its share. Same pull-back rules. Also with our own picks in each industry (rules B and C of match_split.py) in place of the ETFs, the winner still decided by the ETFs."""
import contextlib
import io
with contextlib.redirect_stdout(io.StringIO()):
    from match_split import *
lev = np.log(np.stack([ETF[e] for e in E_])); PRE = {e: np.cumsum(np.log1p(er[e].values)) for e in E_}; PRE = np.stack([PRE[e] for e in E_]); rows = []
hB = {e: together([in_sector(S, e, 30, 90), in_sector(RS, e, 30, 90)]) if e == "XLK" else together([in_sector(RS, e), in_sector(bb, e)]) for e in E_}
hC = {e: together([in_sector(hlp(S), e, 30, 90), in_sector(hlp(RS), e, 30, 90)]) if e == "XLK" else together([in_sector(hlp(RS), e), in_sector(hlp(bb), e)]) for e in E_}


def bets(look, bet, pull, down, hold, off=0):
    f = np.ones((len(E_), N - A0 - 1)); last, streak, kept, log = None, 0, None, []
    for i in range(off, N - A0 - 1, 63):
        t = A0 + i; past = PRE[:, t] - PRE[:, t - look]; o = np.argsort(-past); one = o[0]; streak = streak + 1 if one == last else 1; last = one; win = one
        if hold:
            kept = kept if kept is not None and kept in o[:3] else one; win = kept
        f[:, i:i + 63] = 1; f[win, i:i + 63] = bet if pull is None or streak < pull else down; log.append((DATES[t], E_[one], streak))
    base = W_; g = f * base; on = f != 1; extra = ((g - base) * on).sum(0); rest = (base * ~on).sum(0); return np.where(on, g, base * (1 - extra / rest)), log


for nm, H in (("ETFs", ETF), ("our picks B", hB), ("our picks C", hC)):
    P = [H[e] for e in E_]; tell(f"{nm}: no bet", mean(P, W_))
    for L, w in ((63, "3m"), (126, "6m"), (252, "12m")):
        for b in (1.5, 2.):
            for pull, down, hold, t in ((None, 1, 0, "no pull back"), (4, 1., 0, "after 4 back to 1x"), (4, .5, 0, "after 4 to half"), (None, 1, 1, "until out of best 3")):
                ps = [mean(P, bets(L, b, pull, down, hold, o)[0]) for o in (0, 21, 42)]; tell(f"{nm}: {w}, {b}x, {t}"[:52], together(ps))
_, log = bets(63, 2, None, 1, 0); print("winners by quarter:", [(d[:7], e, s) for d, e, s in log if s >= 2]); print("last 8:", log[-8:]); _, log = bets(252, 2, None, 1, 0); print("by the year, streaks of 4 or more:", [(d[:7], e, s) for d, e, s in log if s >= 4])
pd.DataFrame(out, columns=["name", "old", "old_score", "new", "new_score", "all", "all_score", "etf_old", "etf_new", "won", "worst12"]).round(2).to_csv(os.path.join(HERE_, "winner_bet_etfs.csv"), index=False)
