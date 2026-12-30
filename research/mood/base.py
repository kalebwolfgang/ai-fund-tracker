"""Everything the VIX and fear/greed tests share (PLAN.md).   exec'd from research/"""
import sys; sys.path.insert(0, "."); SRCM = open("k7_today.py").read(); exec(SRCM[:SRCM.index("K6_, K7_ = k6h(False)[0]")])
NQ_ = N - A0; DT = DATES[A0:]; X7 = np.searchsorted(DT, "2019-01-01")
def ser(path, col, d="day"):
    z = pd.read_csv(path); z = z.drop_duplicates(z.columns[0], keep="last").set_index(z.columns[0])[col].astype(float); return z.reindex(sorted(set(z.index) | set(DATES))).ffill().reindex(DATES).values
VIX, V3M, FG = ser("/tmp/mood/datasets_vix-daily.csv", "CLOSE"), ser("../data/outside/vix3m.csv", "close"), ser("/tmp/mood/whit3rabbit_fear-greed.csv", "Fear Greed")
vix_long = pd.read_csv("/tmp/mood/datasets_vix-daily.csv").set_index("DATE").CLOSE
def place3(x, long=None, w=756):
    """Its place, 0 to 1, among its own last 3 years, only days before and that day."""
    s_ = pd.Series(x) if long is None else long; r = s_.rolling(w, min_periods=250).rank(pct=True); return r.values if long is None else r.reindex(sorted(set(r.index) | set(DATES))).ffill().reindex(DATES).values
VP = place3(None, vix_long); RV = pd.Series(np.log1p(SPY)).rolling(21).std().values * 252 ** .5 * 100; GAPP = place3(VIX - RV); S_ = pd.Series
def signals(hi=.8, lo=.2, jump=.2, fear=25, greed=75, back=25, drop=20):
    mx = S_(VIX).rolling(21).max().values
    return {"V1 high": VP > hi, "V2 jump": VIX > (1 + jump) * S_(VIX).rolling(20).mean().values, "V3 scared now": VIX > V3M * (1 + (jump - .2) / 4), "V4 sleepy": VP < lo, "V5 calming down": (S_(VP > hi).rolling(21).max().values > 0) & (VIX < (1 - back / 100) * mx), "V6 cheap fear": GAPP < lo,
            "F1 extreme fear": FG < fear, "F2 extreme greed": FG > greed, "F3 fear is fading": (S_(FG < fear).rolling(21).max().values > 0) & (FG > fear + 10), "F4 mood falls": FG - np.r_[np.full(10, np.nan), FG[:-10]] < -drop}
fr = pd.read_csv("../data/outside/fed_rate.csv"); fr = fr.set_index(fr.columns[0])[fr.columns[1]].astype(float); CASHR = fr.reindex(sorted(set(fr.index) | set(DATES))).ffill().reindex(DATES).fillna(0).values[A0:] / 100 / 252
r_1 = lambda p: np.r_[0, p[1:] / p[:-1] - 1]
RECN, VOTN = acch(s, FAR, **K_), acch(sv, FAR, **K_); TCK = together([acc(C1[0], 30, 90, FAR), acc(C2[0], 30, 90)])
RECB, VOTB = wait(RECN, BI, h_, .5), wait(VOTN, BI, hv_, .5); SPR = SPY[A0:N].copy(); SPR[0] = 0
def held(on, speed, lag=1):
    """0 or 1 (or thirds) for every day: does it count for that day's return. on: known at that day's close. lag 1 = traded at the next close, counts from the day after that."""
    x = np.nan_to_num(np.asarray(on, float))[A0:]; x = np.r_[np.zeros(1 + lag), x[:-1 - lag]]
    if speed == "daily": return x
    out = 0
    for z in (0, 7, 14): t = np.arange(NQ_); l = ((t - z) // 21) * 21 + z; out = out + np.where(l >= 0, x[np.maximum(l, 0)], 0)
    return out / 3
def move(a, b, w, cost=.003):
    """Returns of a with the share w of it in b."""
    return (1 - w) * a + w * b - cost * np.abs(np.diff(np.r_[w[0], w]))
def curve(third, tech, share=.5):
    return plate2(J0, together([third, tech]) if np.isscalar(share) else np.cumprod(1 + (1 - share) * r_1(third) + share * r_1(tech) - .003 * np.abs(np.diff(np.r_[share[0], share]))), [.05] * len(J0))
TECHB = together([RECB, VOTB]); K7C = curve(TCK, TECHB)
