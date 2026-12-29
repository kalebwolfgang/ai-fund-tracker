"""Why didn't the other 144 help? (Dec 29, 2026, after the saved test of tech_numbers.py; only to understand, not a new try.)      python tech_numbers_why.py
 a exact scores of the saved test   b how many of the ten places go to new companies   c the first 96 once more, but read by the script instead of by hand: does the good result survive?   d the first 96 cut by size: do the numbers help among the 50 biggest or the rest of the list?"""
import sys
sys.argv = [sys.argv[0], "test"]; S9 = open("tech_numbers.py").read(); i = S9.index('if MODE == "test":'); body = S9[i:].split("\n"); exec(S9[:i]); READ_ = read; Q_ = quarters
SCR = {}
for t_ in pd.read_csv(ROOT + "/data/labels/tech_buckets.csv").ticker:
    try: c_ = READ_({"META": "META", "AVGO": "AVGO"}.get(t_, t_)); SCR[t_] = c_ if len(c_) else None
    except Exception as e_: print(t_, "failed", str(e_)[:60])
hand = {}
for t_, z in SCR.items():
    p_ = ROOT + f"/data/labels/report_cards/{t_}.csv"
    if z is None or not os.path.exists(p_): continue
    h_ = pd.read_csv(p_); m_ = h_.merge(z, on="filed", suffixes=("_h", "_s"))
    if "promise_h" in m_: hand[t_] = m_[["promise_h", "promise_s", "growth_h", "growth_s"]]
H_ = pd.concat(hand.values()); b_ = H_.dropna(subset=["promise_h", "promise_s"]); print(f"hand and script on the same reports: {len(H_)}, both have a forecast {len(b_)}, the same within 1%: {(abs(b_.promise_s / b_.promise_h - 1) < .01).mean():.0%}; hand only {(H_.promise_h.notna() & H_.promise_s.isna()).sum()}, script only {(H_.promise_h.isna() & H_.promise_s.notna()).sum()} | growth within 1 point {(abs(H_.growth_h - H_.growth_s) < 1).mean():.0%}")
k_ = next(n for n, q in enumerate(body) if q.strip().startswith("s0 = rec(rep=False)")); exec("\n".join(q[4:] for q in body[1:k_]))
def mix_(who, raw_): f = {k: pct(np.where(who, raw_[k][D[:, None], cj], np.nan)) for k in raw_}; return c(pct(np.nanmean(np.stack(list(f.values())), 0)))
s0 = rec(rep=False)
def dish_(who, raw_):
    global READ
    READ = who; return places(s0, (s0 * 3 + mix_(who, raw_)) / 4)
NW = NEW & ~OLD
for n, w in (("no reports", None), ("first 96", OLD), ("ALL", ALL), ("ONLY NEW", NW)):
    s_ = s0 if w is None else dish_(w, raw); g = g6(ten(s_)); q = np.argsort(-np.where(np.isfinite(s_), s_, -9), 1)[:, :10]; print(f"a {n:12} {[round(float(v), 2) for v in g]} | b places of new companies in the ten: {np.take_along_axis(NW, q, 1).mean():.0%}")
r2_ = {k: np.full((N, M), np.nan, np.float32) for k in raw}
for n, z in SCR.items():
    if z is None: continue
    js = np.flatnonzero(np.isin(ck, [q.lstrip("0") for q in t.get(n, "").split()])); z = z.reset_index(drop=True); b = z.beat.where(z.beat.abs() <= 30); bb, ss, aa = b - b.shift(1).rolling(8, min_periods=4).median(), z.growth - z.growth.shift(1), z.promised_growth - z.growth; r_ = np.searchsorted(DATES, z.first_close.fillna("9999").astype(str).values) + 1
    for i_, a in enumerate(r_):
        e = min(a + 84, r_[i_ + 1] if i_ + 1 < len(r_) else N, N)
        if a < N: r2_["beat"][a:e, js], r2_["speed"][a:e, js], r2_["asks"][a:e, js] = bb[i_], ss[i_], aa[i_]
print("c first 96 read by the script:", line(g6(ten(dish_(OLD, r2_)))), "| worst", round(w12(ten(dish_(OLD, r2_)))))
rk_ = pd.DataFrame(-np.where(TT, V_, np.nan)).rank(axis=1).values
for n, w in (("among the 50 biggest", ALL & (rk_ <= 50)), ("among the 51st to 100th", ALL & (rk_ > 50)), ("hand-read, 50 biggest", OLD & (rk_ <= 50)), ("hand-read, 51st to 100th", OLD & (rk_ > 50))): p = ten(dish_(w, raw)); print(f"d numbers used only {n:26}", line(g6(p)), "| worst", round(w12(p)))
