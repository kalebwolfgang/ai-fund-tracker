"""P/E and volume in K7 (Kaleb, Dec 30, 2026, 10:37pm: "should we look at p/e ratio? or volume? i feel like daily tracking volume could be something" and "pe is more so for value and seeing deals relative").      python k9/pe_volume.py      written down before the run, every version told
P/E is used upside down, profit of a year / what the company costs, so that a loss is simply the worst. A DEAL = cheap against the other companies of its own industry (the industry ETF it belongs to; for tech stocks among the 100: the other tech stocks). Also: cheap against its own last 3 years, and cheap for how fast its sales grow.
VOLUME = dollars traded, daily. Only from 2018 on and nearly only for companies that still exist, so it is unknown (= average) before; judged on 2019-22 and 2023-26. RISING = the last 21 days against the last 252. BUYERS = share of the dollars of 63 days traded on days the stock beat SPY. QUIET = the opposite of rising. DAILY: a stock we own is sold at once after a day with 3 times its usual dollars and a fall of 5% or more against SPY.
Where: a small helper (a quarter as much say, like news) in Climb, in Research; a fifth part of the Recipe; an eleventh list for the Votes; all of them; and leaving out the fifth with the worst.
PASSES like the rest of k9: better score in both halves, more points in one and at most 0.5 less in the other, worst 12 months at most 1 deeper."""
S_ = open("k9/cut.py").read(); exec(S_[:S_.index('if __name__ == "__main__":')])
at = lambda x: np.where(ON, np.take_along_axis(x, cj, 1), np.nan); pos_ = lambda x: np.where(x > 0, x, np.nan)
IT_ = lambda n, back=0: np.where(ON, np.stack([big_[sb.ITEMS.index(n)][max(q - back, 0)][cj[i]] for i, q in enumerate(D)]), np.nan)
VA = np.load("/tmp/allin/value.npy", mmap_mode="r"); val_ = lambda b=0: pos_(np.where(ON, np.stack([VA[max(q - b, 0)][cj[i]] for i, q in enumerate(D)]), np.nan))
o9_ = open("own_etf.py").read(); exec(o9_[o9_.index("def sector(s):"):o9_.index("def finer(")]); IND_ = np.array([sector(int(q)) for q in np.array(meta["SIC"])]); G_ = np.unique(IND_, return_inverse=True)[1]; GP = np.where(ON, G_[cj], -1)
def among(x, g=GP):
    """place 0 to 1 among the companies of the same industry that day"""
    out = np.full(x.shape, np.nan)
    for k in range(g.max() + 1): z = pct(np.where(g == k, x, np.nan)); out = np.where(g == k, z, out)
    return out
EY = IT_("net_income") / val_(); H3 = np.nanmean(np.stack([IT_("net_income", b) / val_(b) for b in (252, 504, 756)]), 0); gr_ = IT_("revenue") / pos_(IT_("revenue", 252)) - 1
PE = {"cheap": pct(EY), "a deal in its industry": among(EY), "cheap for its own past": pct(np.where(np.isfinite(H3), EY - H3, np.nan)), "a deal for its growth": pct(np.nan_to_num(among(EY), nan=.5) + np.nan_to_num(pct(gr_), nan=.5)), "dear (the opposite)": 1 - among(EY)}
import io, lzma
zv = np.load(io.BytesIO(lzma.open("data/prices.npz.xz").read()), allow_pickle=True); ds, st = [str(x)[:10] for x in zv["dates"]], {str(x): i for i, x in enumerate(zv["stocks"])}; LDV = zv["log_dollars"]; print("dollars traded:", LDV.dtype, "days", ds[0], ds[-1])
sys.path.insert(0, "."); import kit; DOL = np.asarray(kit.DOLLARS, np.float64); assert DOL.shape == LDV.shape
dpos = {d: i for i, d in enumerate(ds)}; NEWN = {"FB": "META", "SQ": "XYZ"}; colv = np.array([st.get(NEWN.get(str(x), str(x)), -1) for x in SY]); living = np.array([bool(q) for q in (np.asarray(meta["KS"]) == np.asarray(meta["KS"]))])
W_ = np.full((N, M), np.nan, np.float32); have_ = np.flatnonzero(colv >= 0)
for t in range(N):
    i = dpos.get(DATES[t])
    if i is not None: W_[t, have_] = DOL[i, colv[have_]]
W_ = np.where(W_ > 0, W_, np.nan)
# is it the same stock? its returns have to agree with ours
rv = np.zeros((N, M), np.float32); rv[:] = np.nan
for t in range(N):
    i = dpos.get(DATES[t])
    if i is not None: rv[t, have_] = np.expm1(zv["log_return"][i, colv[have_]])
t0_ = int(np.searchsorted(DATES, "2018-02-01")); same = np.zeros(M, bool)
for j in have_:
    a, b = R[t0_:N, j], rv[t0_:N, j]; k = np.isfinite(b) & (np.asarray(a) != 0); same[j] = k.sum() > 60 and np.corrcoef(np.asarray(a)[k], b[k])[0, 1] > .8
W_[:, ~same] = np.nan; print("companies with volume", int(same.sum()), "| known among our stocks, by year", {y: f"{np.isfinite(at(W_[D]))[[i for i, q in enumerate(D) if DATES[q][:4] == y]][ON[[i for i, q in enumerate(D) if DATES[q][:4] == y]]].mean():.0%}" for y in ("2018", "2020", "2022", "2024", "2026")})
cs0 = np.nancumsum(W_, 0); cn0 = np.cumsum(np.isfinite(W_), 0); mean_ = lambda q, n: np.where(cn0[q] - cn0[max(q - n, 0)] >= n * .7, (cs0[q] - cs0[max(q - n, 0)]) / np.maximum(cn0[q] - cn0[max(q - n, 0)], 1), np.nan)
rel = np.asarray(R[:N]) - np.asarray(SPY[:N])[:, None]; up0 = np.nancumsum(np.where(rel > 0, W_, 0), 0)
RIS = at(np.stack([mean_(q, 21) / mean_(q, 252) for q in D])); BUY = at(np.stack([np.where(np.isfinite(mean_(q, 63)), (up0[q] - up0[max(q - 63, 0)]) / np.maximum(cs0[q] - cs0[max(q - 63, 0)], 1), np.nan) for q in D]))
VO = {"volume rising": pct(RIS), "buyers' volume": pct(BUY), "quiet": 1 - pct(RIS)}
i4 = int(np.searchsorted(DATES[A0:N], "2023-01-01")); i3 = int(np.searchsorted(DATES[A0:N], "2019-01-01")); seg_ = lambda p, a, b: ((p[b] / p[a]) ** (252 / (b - a)) - (SP[b] / SP[a]) ** (252 / (b - a))) * 100
base = row(K7P); rows = []
def tell_(n, p, vol=False):
    r = row(p); ok = r[1] > base[1] and r[5] > base[5] and max(r[0] - base[0], r[4] - base[4]) > 0 and min(r[0] - base[0], r[4] - base[4]) >= -.5 and r[10] >= base[10] - 1
    a, b = seg_(p, i3, i4), seg_(p, i4, len(p) - 1); A, B = seg_(K7P, i3, i4), seg_(K7P, i4, len(p) - 1)
    if vol: ok = r[5] > base[5] and a > A - .5 and b > B - .5 and max(a - A, b - B) > 0 and r[6] >= base[6] - 1
    rows.append((n, *r, a, b)); print(f"{n[:58]:58} {r[8]:+5.1f} ({r[0]:+5.1f} {r[4]:+5.1f}) score {r[9]:.2f} ({r[1]:.2f} {r[5]:.2f}) worst {r[10]:5.1f} | 2019-22 {a:+5.1f} 2023-26 {b:+5.1f} {'PASSES' if ok else ''}", flush=True); return ok
tell_("K7 as it is", K7P); good = []; J_ = lambda z: jumps_for(heat(z))
def tests(n, h, vol):
    hs = np.where(np.isfinite(h), h, .5); small = pct(np.where(TT, h, np.nan)); P_["new"] = np.where(TT, small, np.nan); cl, rs_ = climbs(extra=h), climbs(RS, extra=h); rc = recipe(("trend", "news", "funds", "new")); L10 = lists(C1[0], C2[0], s); L11 = {**L10, "new": top(np.where(TT, small, np.nan), 10)}; vt = votes(L11, s)
    out_ = np.where(np.isfinite(h), h <= .2, False)
    V = {"helper in Climb": dict(cl=cl), "helper in Research": dict(rs=rs_), "a fifth part of the Recipe": dict(rc=rc), "an eleventh list for the Votes": dict(vt=vt), "everywhere": dict(cl=cl, rs=rs_, rc=rc, vt=votes({**lists(cl, rs_, rc), "new": L11["new"]}, rc)), "worst fifth left out of Climb": dict(cl=climbs(out=out_)), "worst fifth left out of the tech parts": dict(rc=recipe(out=out_), vt=np.where(out_, np.nan, sv))}
    for k, v in V.items():
        if tell_(f"{n}: {k}", build7(**v), vol): good.append((n, k, v))
for n, h in PE.items(): tests(n, h, False)
for n, h in VO.items(): tests(n, h, True)
# daily: a crash on heavy volume is sold at once
usual = np.stack([mean_(max(q - 1, 0), 63) for q in range(N)]).astype(np.float32); CR = (W_ > 3 * usual) & (rel < -.05); m = np.zeros((len(D), M), bool)
for i, q in enumerate(D): m[i] = CR[max(q - 2, 0):q + 1].any(0)
for ag, w in ((1, "next best"), (0, "SPY till the check")): tell_(f"daily: fall of 5% on 3 times the volume is sold, {w}", play({k: m for k in LISTS_}, ag), True)
# P/E as a part of its own
for n in ("cheap", "a deal in its industry", "a deal for its growth"):
    a = acc(np.where(ON, PE[n], np.nan), 30, 90, NO); r = row(a); print(f"alone, the 30 best by '{n}': {r[8]:+.1f} a year ({r[0]:+.1f} {r[4]:+.1f}) score {r[9]:.2f}"); tell_(f"{n}: a tenth of K7's money in its 30 best", together([K7P] * 9 + [a]))
print("PASSED:", [(a, b) for a, b, _ in good])
if len(good) > 1:
    v = {}; [v.update(x) for _, _, x in good]; tell_("all that passed, together", build7(**v), True)
pd.DataFrame(rows, columns=["what"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall", "y2019_22", "y2023_26"]).round(2).to_csv("k9/pe_volume.csv", index=False)
