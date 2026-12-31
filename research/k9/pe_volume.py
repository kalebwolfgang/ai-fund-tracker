"""P/E and volume in K7 (Kaleb, Dec 30, 2026, 10:37pm: "should we look at p/e ratio? or volume? i feel like daily tracking volume could be something" and "pe is more so for value and seeing deals relative").      python k9/pe_volume.py      written down before the run, every version told
P/E is used upside down, profit of a year / what the company costs, so that a loss is simply the worst. A DEAL = cheap against the other companies of its own industry (the industry ETF it belongs to; for tech stocks among the 100: the other tech stocks). Also: cheap against its own last 3 years, and cheap for how fast its sales grow.
VOLUME = dollars traded, daily. Only from 2018 on and nearly only for companies that still exist, so it is unknown (= average) before; judged on 2019-22 and 2023-26. RISING = the last 21 days against the last 252. BUYERS = share of the dollars of 63 days traded on days the stock beat SPY. QUIET = the opposite of rising. DAILY: a stock we own is sold at once after a day with 3 times its usual dollars and a fall of 5% or more against SPY.
Where: a small helper (a quarter as much say, like news) in Climb, in Research; a fifth part of the Recipe; an eleventh list for the Votes; all of them; and leaving out the fifth with the worst.
PASSES like the rest of k9: better score in both halves, more points in one and at most 0.5 less in the other, worst 12 months at most 1 deeper."""
S_ = open("k9/cut.py").read(); exec(S_[:S_.index('if __name__ == "__main__":')])
at = lambda x: np.where(ON, np.take_along_axis(x, cj, 1), np.nan); pos_ = lambda x: np.where(x > 0, x, np.nan)
IT_ = lambda n, back=0: np.where(ON, np.stack([big_[sb.ITEMS.index(n)][max(q - back, 0)][cj[i]] for i, q in enumerate(D)]), np.nan)
VA9 = np.load("/tmp/allin/value.npy", mmap_mode="r"); va9 = lambda b=0: pos_(np.where(ON, np.stack([VA9[max(q - b, 0)][cj[i]] for i, q in enumerate(D)]), np.nan))
o9_ = open("own_etf.py").read(); exec(o9_[o9_.index("def sector(s):"):o9_.index("def finer(")]); IND9 = np.array([sector(int(q)) for q in np.array(meta["SIC"])]); GG9 = np.unique(IND9, return_inverse=True)[1]; GP9 = np.where(ON, GG9[cj], -1)
def am9(x, g=GP9):
    """place 0 to 1 am9 the companies of the sm9 industry that day"""
    out = np.full(x.shape, np.nan)
    for k in range(g.max() + 1): z = pct(np.where(g == k, x, np.nan)); out = np.where(g == k, z, out)
    return out
EY9 = IT_("net_income") / va9(); HE9 = np.nanmean(np.stack([IT_("net_income", b) / va9(b) for b in (252, 504, 756)]), 0); gr9 = IT_("revenue") / pos_(IT_("revenue", 252)) - 1
PE9 = {"cheap": pct(EY9), "a deal in its industry": am9(EY9), "cheap for its own past": pct(np.where(np.isfinite(HE9), EY9 - HE9, np.nan)), "a deal for its growth": pct(np.nan_to_num(am9(EY9), nan=.5) + np.nan_to_num(pct(gr9), nan=.5)), "dear (the opposite)": 1 - am9(EY9)}
import io, lzma
zv = np.load(io.BytesIO(lzma.open("data/prices.npz.xz").read()), allow_pickle=True); ds9, st9 = [str(x)[:10] for x in zv["dates"]], {str(x): i for i, x in enumerate(zv["stocks"])}; LDV = zv["log_dollars"]; print("dollars traded:", LDV.dtype, "days", ds9[0], ds9[-1])
sys.path.insert(0, "."); import kit; DOL = np.asarray(kit.DOLLARS, np.float64); assert DOL.shape == LDV.shape
dp9 = {d: i for i, d in enumerate(ds9)}; NEWN = {"FB": "META", "SQ": "XYZ"}; co9 = np.array([st9.get(NEWN.get(str(x), str(x)), -1) for x in SY]); living = np.array([bool(q) for q in (np.asarray(meta["KS"]) == np.asarray(meta["KS"]))])
WV9 = np.full((N, M), np.nan, np.float32); hv9 = np.flatnonzero(co9 >= 0)
for t in range(N):
    i = dp9.get(DATES[t])
    if i is not None: WV9[t, hv9] = DOL[i, co9[hv9]]
WV9 = np.where(WV9 > 0, WV9, np.nan)
# is it the sm9 stock? its returns have to agree with ours
rv9 = np.zeros((N, M), np.float32); rv9[:] = np.nan
for t in range(N):
    i = dp9.get(DATES[t])
    if i is not None: rv9[t, hv9] = np.expm1(zv["log_return"][i, co9[hv9]] / 2e4)
t0_ = int(np.searchsorted(DATES, "2018-02-01")); sm9 = np.zeros(M, bool)
for j in hv9:
    a, b = np.log1p(np.nan_to_num(R[t0_:N, j])), np.log1p(np.nan_to_num(rv9[t0_:N, j])); q9 = len(a) // 21 * 21; a, b = a[:q9].reshape(-1, 21).sum(1), b[:q9].reshape(-1, 21).sum(1); k = (np.abs(a) > 1e-6) & (np.abs(b) > 1e-6); sm9[j] = k.sum() >= 6 and np.corrcoef(a[k], b[k])[0, 1] > .8          # month by month: our prices from the SEC don't have every day
WV9[:, ~sm9] = np.nan; print("companies with volume", int(sm9.sum()), "| known am9 our stocks, by year", {y: f"{np.isfinite(at(WV9[D]))[[i for i, q in enumerate(D) if DATES[q][:4] == y]][ON[[i for i, q in enumerate(D) if DATES[q][:4] == y]]].mean():.0%}" for y in ("2018", "2020", "2022", "2024", "2026")})
cs9 = np.nancumsum(WV9, 0); cn9 = np.cumsum(np.isfinite(WV9), 0); mn9 = lambda q, n: np.where(cn9[q] - cn9[max(q - n, 0)] >= n * .7, (cs9[q] - cs9[max(q - n, 0)]) / np.maximum(cn9[q] - cn9[max(q - n, 0)], 1), np.nan)
rl9 = np.asarray(R[:N]) - np.asarray(SPY[:N])[:, None]; up9 = np.nancumsum(np.where(rl9 > 0, WV9, 0), 0)
RI9 = at(np.stack([mn9(q, 21) / mn9(q, 252) for q in D])); BU9 = at(np.stack([np.where(np.isfinite(mn9(q, 63)), (up9[q] - up9[max(q - 63, 0)]) / np.maximum(cs9[q] - cs9[max(q - 63, 0)], 1), np.nan) for q in D]))
VO9 = {"volume rising": pct(RI9), "buyers' volume": pct(BU9), "quiet": 1 - pct(RI9)}
i94 = int(np.searchsorted(DATES[A0:N], "2023-01-01")); i93 = int(np.searchsorted(DATES[A0:N], "2019-01-01")); sg9 = lambda p, a, b: ((p[b] / p[a]) ** (252 / (b - a)) - (SP[b] / SP[a]) ** (252 / (b - a))) * 100
bs9 = row(K7P); rw9 = []
def tell_(n, p, vol=False):
    r = row(p); ok = r[1] > bs9[1] and r[5] > bs9[5] and max(r[0] - bs9[0], r[4] - bs9[4]) > 0 and min(r[0] - bs9[0], r[4] - bs9[4]) >= -.5 and r[10] >= bs9[10] - 1
    a, b = sg9(p, i93, i94), sg9(p, i94, len(p) - 1); A, B = sg9(K7P, i93, i94), sg9(K7P, i94, len(p) - 1)
    if vol: ok = r[5] > bs9[5] and a > A - .5 and b > B - .5 and max(a - A, b - B) > 0 and r[6] >= bs9[6] - 1
    rw9.append((n, *r, a, b)); print(f"{n[:58]:58} {r[8]:+5.1f} ({r[0]:+5.1f} {r[4]:+5.1f}) score {r[9]:.2f} ({r[1]:.2f} {r[5]:.2f}) worst {r[10]:5.1f} | 2019-22 {a:+5.1f} 2023-26 {b:+5.1f} {'PASSES' if ok else ''}", flush=True); return ok
tell_("K7 as it is", K7P); gd9 = []
def tests(n, h, vol):
    hs = np.where(np.isfinite(h), h, .5); sl9 = pct(np.where(TT, h, np.nan)); P_["new"] = np.where(TT, sl9, np.nan); cl, rs_ = climbs(extra=h), climbs(RS, extra=h); rc = recipe(("trend", "news", "funds", "new")); L10 = lists(C1[0], C2[0], s); L11 = {**L10, "new": top(np.where(TT, sl9, np.nan), 10)}; vt = votes(L11, s)
    out_ = np.where(np.isfinite(h), h <= .2, False)
    V = {"helper in Climb": dict(cl=cl), "helper in Research": dict(rs=rs_), "a fifth part of the Recipe": dict(rc=rc), "an eleventh list for the Votes": dict(vt=vt), "everywhere": dict(cl=cl, rs=rs_, rc=rc, vt=votes({**lists(cl, rs_, rc), "new": L11["new"]}, rc)), "worst fifth left out of Climb": dict(cl=climbs(out=out_)), "worst fifth left out of the tech parts": dict(rc=recipe(out=out_), vt=np.where(out_, np.nan, sv))}
    for k, v in V.items():
        if tell_(f"{n}: {k}", build7(**v), vol): gd9.append((n, k, v))
for n, h in PE9.items(): tests(n, h, False)
for n, h in VO9.items(): tests(n, h, True)
# daily: a crash on heavy volume is sold at once
us9 = np.stack([mn9(max(q - 1, 0), 63) for q in range(N)]).astype(np.float32); CR9 = (WV9 > 3 * us9) & (rl9 < -.05); mm9 = np.zeros((len(D), M), bool)
for i, q in enumerate(D): mm9[i] = CR9[max(q - 2, 0):q + 1].any(0)
for ag, w in ((1, "next best"), (0, "SPY till the check")): tell_(f"daily: fall of 5% on 3 times the volume is sold, {w}", play({k: mm9 for k in LISTS_}, ag), True)
# P/E as a part of its own
for n in ("cheap", "a deal in its industry", "a deal for its growth"):
    a = acc(np.where(ON, PE9[n], np.nan), 30, 90, NO); r = row(a); print(f"alone, the 30 best by '{n}': {r[8]:+.1f} a year ({r[0]:+.1f} {r[4]:+.1f}) score {r[9]:.2f}"); tell_(f"{n}: a tenth of K7's money in its 30 best", together([K7P] * 9 + [a]))
print("PASSED:", [(a, b) for a, b, _ in gd9])
if len(gd9) > 1:
    v = {}; [v.update(x) for _, _, x in gd9]; tell_("all that passed, together", build7(**v), True)
pd.DataFrame(rw9, columns=["what"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall", "y2019_22", "y2023_26"]).round(2).to_csv("k9/pe_volume.csv", index=False)
