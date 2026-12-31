"""STEP 2 of k9/PLAN.md: 29 changes to K7, one at a time.      cd research; PYTHONPATH=. python k9/changes.py      results: k9/changes.csv"""
exec(open("k9/base.py").read())
at = lambda x: np.where(ON, np.take_along_axis(x, cj, 1), np.nan)                     # stock by stock -> place by place
def wide(x, fill=False): o = np.full((len(D), M), fill); i, k = np.nonzero(ON); o[i, COL[i, k]] = x[i, k]; return o
IT_ = lambda n, back=0: np.where(ON, np.stack([big_[sb.ITEMS.index(n)][max(q - back, 0)][cj[i]] for i, q in enumerate(D)]), np.nan); pos_ = lambda x: np.where(x > 0, x, np.nan)
rows = []; B0 = build7(); b0 = row(B0); say("BASE K7, right news", b0); rows.append(("BASE", *b0)); NEW = {}
def go_(n, p, piece=False):
    r = row(p); NEW[n] = p
    ok = r[1] > b0[1] and r[5] > b0[5] and r[0] > b0[0] - .5 and r[4] > b0[4] - .5 and (r[0] > b0[0] or r[4] > b0[4]) and r[10] > b0[10] - 1
    v = ("NOT NEEDED" if r[1] > b0[1] - .2 and r[5] > b0[5] - .2 else "needed") if piece else ("PASSES, luck next" if ok else "no"); say(f"{n[:40]:40}", r); print(f"        {v}   score {r[1] - b0[1]:+.2f} / {r[5] - b0[5]:+.2f}, points {r[0] - b0[0]:+.1f} / {r[4] - b0[4]:+.1f}", flush=True); rows.append((n, *r)); return r
# ---------------------------------------------------------------- A votes by kind
tL = lists(C1[0], C2[0], s); FU_ = PT(P_["funds"]); RP_ = np.where(TT & OLD_ & np.isfinite(MIXR), MIXR, np.nan)
KINDS = {"market": [tL["team climb"], tL["climb"], tL["trend"]], "business": [tL["speeding"], tL["profit"], top(RP_, 10)], "innovation": [tL["team research"], tL["research"], tL["talk"]], "owners and fame": [top(FU_, 10), tL["news"]]}
nk_ = sum(np.any(np.stack(v), 0).astype(float) for v in KINDS.values()); vt_ = lambda v: np.where(TT & (v > 0), v + .5 * c(pct(s)), np.nan)
PL_ = {"market": ["climb", "trend"], "business": ["speeding", "profit"], "innovation": ["research", "talk"], "owners and fame": ["news"]}
def kindplace():
    out = []
    for k, v in PL_.items():
        x = [PT(SMALL[q]) for q in v] + ([PT(RP_)] if k == "business" else [FU_] if k == "owners and fame" else []); st = np.stack(x); kn = np.isfinite(st).any(2)[:, :, None]; out.append(np.where(kn, c(st), 0).sum(0) / np.maximum(kn.sum(0), 1))
    return np.where(TT, np.mean(out, 0), np.nan)
KP_ = kindplace(); go_("A1 a vote for every kind", build7(vt=vt_(nk_))); go_("A2 average place over the four kinds", build7(vt=KP_)); go_("A3 today's votes + one for every kind", build7(vt=vt_(vv_ + nk_)))
# ---------------------------------------------------------------- B one piece out
ALLP = ("climb", "research", "recipe", "votes")
for i, p in enumerate(ALLP): go_(f"B{i + 1} without {p}", build7(parts=tuple(q for q in ALLP if q != p)), True)
go_("B5 without the forecast jumps", build7(jumps=False), True); go_("B6 without the brakes", build7(brake=False), True); go_("B7 without the too far rule", build7(far=NO), True); go_("B8 winners set back every month", build7(run=False), True)
def pieces(news=True, owners=True, rep=True, small=None):
    cl, rs = climbs(news=.25 * news, weights=owners), climbs(RS, news=.25 * news, weights=owners); rc = recipe(tuple(k for k, y in (("trend", True), ("news", news), ("funds", owners)) if y), rep); sm = [k for k in SMALLK if k != "news" or news]; return dict(cl=cl, rs=rs, rc=rc, vt=votes(lists(cl, rs, rc, sm), rc))
go_("B9 without news anywhere", build7(**pieces(news=False)), True); go_("B10 without managers and funds", build7(**pieces(owners=False)), True); go_("B11 without the reports in the recipe", build7(**pieces(rep=False)), True)
# ---------------------------------------------------------------- C too far, unless the business grew too
own3 = at(np.stack([(CL[q] - CL[max(q - 756, 0)]) * 100 for q in D])); rv0, rv3 = pos_(IT_("revenue")), pos_(IT_("revenue", 756)); gs = np.log(rv0 / rv3) * 100; far_ = at(FAR.astype(float)) > 0
VA = np.load("/tmp/allin/value.npy", mmap_mode="r"); va0, va3 = (pos_(np.where(ON, np.stack([VA[max(q - b, 0)][cj[i]] for i, q in enumerate(D)]), np.nan)) for b in (0, 756)); exp_ = np.log((va0 / rv0) / (va3 / rv3)) * 100
C1x = far_ & ~(gs >= .5 * own3); C2x = np.where(np.isfinite(exp_), exp_ >= np.log(3) * 100, far_).astype(bool); C3x = far_ & C2x
print("too far now", f"{far_[TT].mean():.1%} of tech | C1 {C1x[TT].mean():.1%} C2 {C2x[TT].mean():.1%} C3 {C3x[TT].mean():.1%} | sales of 3 years known for {np.isfinite(gs)[TT].mean():.0%} of tech, of the too far {np.isfinite(gs)[TT & far_].mean():.0%}")
for n, x in (("C1 far, unless sales explain half", C1x), ("C2 3 times dearer for its sales", C2x), ("C3 far and 3 times dearer", C3x)): go_(n, build7(far=wide(x)))
# ---------------------------------------------------------------- D a steadier climb
SDY = at(np.stack([np.clip(R[max(q - 251, 0):q + 1].std(0), .004, 1) for q in D])); L126 = at(UP); L252 = at(np.stack([(CL[max(q - 21, 0)] - CL[max(q - 252, 0)] - LS[max(q - 21, 0)] + LS[max(q - 252, 0)]) * 100 for q in D])); okS = np.isfinite(S)
ahead = at(np.mean([np.stack([(CL[max(q - 21 * k, 0)] - CL[max(q - 21 * (k + 1), 0)] - LS[max(q - 21 * k, 0)] + LS[max(q - 21 * (k + 1), 0)]) > 0 for q in D]) for k in range(12)], 0)); S1 = np.where(okS, pct(L126 / SDY) + pct(L252 / SDY), np.nan); ST_ = pct(np.where(okS, ahead + 1e-6 * L126, np.nan))
ie_ = pd.read_csv("../data/long/industry_etfs.csv.xz"); E3 = {e: np.cumsum(np.log1p(((z.close + z.dividend.fillna(0)) / z.close.shift(1) - 1).reindex(DATES).fillna(0).values)) for e, z in ((e, g_.set_index("day").sort_index()) for e, g_ in ie_.groupby("etf"))}
sec_ = np.array([sector(int(q)) for q in np.array(meta["SIC"])]); own126 = at(np.stack([(CL[q] - CL[max(q - 126, 0)] - np.array([E3[e][q] - E3[e][max(q - 126, 0)] if e in E3 else LS[q] - LS[max(q - 126, 0)] for e in sec_])) * 100 for q in D])); print("industries with an ETF", sorted(E3)[:14])
go_("D1 climb for its swings", build7(cl=climbs(S1))); go_("D2 climb and months ahead, half each", build7(cl=climbs(np.where(okS, pct(S) + ST_, np.nan)))); go_("D3 steadiness as a helper", build7(cl=climbs(extra=ST_))); go_("D4 ahead of its own industry, helper", build7(cl=climbs(extra=pct(own126))))
# ---------------------------------------------------------------- E research that pays
rd0, rd1 = pos_(IT_("research_and_development")), pos_(IT_("research_and_development", 252)); rva_ = pos_(IT_("revenue_ago")); gr, gsa = np.log(rd0 / rd1), np.log(rv0 / rva_); has = np.isfinite(RS)
h_help = lambda x: pct(np.where(has, x, np.nan)); go_("E1 sales faster than research, helper", build7(rs=climbs(RS, extra=h_help(gsa - gr)))); go_("E2 profit up, helper", build7(rs=climbs(RS, extra=h_help(rel("operating profit up, against assets"))))); go_("E3 research growing, helper", build7(rs=climbs(RS, extra=h_help(gr))))
# ---------------------------------------------------------------- F health
def healthy(out): cl = climbs(out=out); rc = recipe(out=out); return build7(cl=cl, rc=rc, vt=votes(lists(cl, C2[0], rc), rc, out=out))
F1x, F2x = c(rel("more shares than a year ago")) > .8, c(rel("cash on assets")) < .2; go_("F1 without the most new shares", healthy(F1x)); go_("F2 without the least cash", healthy(F2x))
# ---------------------------------------------------------------- G another brake
TA_ = np.where(TT, at(ab[D].astype(float)), np.nan); br_ = np.nanmean(TA_, 1); sv63 = pd.Series(SPY).rolling(63).std().values; wild_ = (sv63 > pd.Series(sv63).rolling(756, min_periods=252).median().values)[D]
hist = lambda h: h > pd.Series(h).rolling(252, min_periods=84).quantile(.8).shift(1).fillna(99).values
for n, f in (("G1 hot and few tech stocks climbing", lambda z, h: (h > 25) & (br_ < .5)), ("G2 hot and SPY restless", lambda z, h: (h > 25) & wild_), ("G3 hot against its own 3 years", lambda z, h: hist(h) & (h > 0))): print(f"   on {f(None, h_).mean():.0%} of the time (now {(h_ > 25).mean():.0%})"); go_(n, build7(hot=f))
pd.DataFrame(rows, columns=["change"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall"]).round(2).to_csv("k9/changes.csv", index=False)
