"""The bench of k9: K7 put together from its pieces, each of which can be changed or left out. exec(open("k9/base.py").read()) in research/, after autopsy.py and k9/mix.py. Checks itself: without a change it has to be K7 to the last cent."""
import contextlib, io, pickle as pk9
with contextlib.redirect_stdout(io.StringIO()):
    SRC7_ = open("k7_today.py").read(); exec(SRC7_[:SRC7_.index("K6_, K7_ = k6h(False)[0]")])
MX = pk9.load(open("/tmp/k9_mix.pkl", "rb")); MIXR, OLD_ = MX["mix"], MX["read"]; K7P = k6h(True, **K_)[0]
RAWC, RAWR = pct(S), pct(RS)                                  # the climb and research ranks before the helpers
SMALLK = "trend climb speeding profit research news talk".split(); PT = lambda x: pct(np.where(TT, x, np.nan))
CLK, RSK = 30, 90


def climbs(x=None, news=.25, weights=True, extra=None, out=None):
    """The score of a big team: rank + a quarter of the news rank, without the fifth with the least managers' money. extra: a small helper (0 to 1). out: stocks left out."""
    keep = (KEEP if weights else ON) & (True if out is None else ~out)
    return np.where(keep, pct(S if x is None else x) + news * Hn + (0 if extra is None else .25 * c(extra)), np.nan)


def recipe(parts=("trend", "news", "funds"), rep=True, out=None):
    global READ
    READ = OLD_; s0_ = rec(parts, rep=False); z = places(s0_, (s0_ * 3 + MIXR) / 4) if rep else s0_
    return z if out is None else np.where(out, np.nan, z)


def lists(cl, rs, rc, small=SMALLK, tr=None):
    """The ten lists of the votes, as 0 or 1."""
    o = {"team climb": top(cl, 30), "team research": top(rs, 30), "recipe": top(rc, 10)}
    o.update({k: top(tr[k] if tr and k in tr else SMALL[k], 10) for k in small}); return o


def votes(L, rc, out=None):
    v = sum(x.astype(float) for x in L.values()); z = np.where(TT & (v > 0), v + .5 * c(pct(rc)), np.nan)
    return z if out is None else np.where(out, np.nan, z)


def jumps_for(rc_heat): cool = np.repeat(~(rc_heat > 25)[:, None], ON.shape[1], 1); return cases(TT & FS_ & GM_ & cool)


def build7(cl=None, rs=None, rc=None, vt=None, far=None, jumps=True, brake=True, run=True, parts=("climb", "research", "recipe", "votes"), hot=None, J=None, rsfar=None):
    """The money of K7, day by day, from four scores (None = as they are)."""
    cl, rs, rc = C1[0] if cl is None else cl, C2[0] if rs is None else rs, s if rc is None else rc; vt = sv if vt is None else vt; far = FAR if far is None else far; k = K_ if run else {}
    ps = {}
    if "climb" in parts: ps["climb"] = acc(cl, 30, 90, far)
    if "research" in parts: ps["research"] = acc(rs, 30, 90, rsfar)
    for n, z in (("recipe", rc), ("votes", vt)):
        if n in parts:
            a = acch(z, far, **k); h = heat(z); ps[n] = a if not brake else wait(a, BI, h, .5) if hot is None else wait(a, BI, np.where(hot(z, h), 99., 0.), .5)
    big, tech = [ps[n] for n in ("climb", "research") if n in ps], [ps[n] for n in ("recipe", "votes") if n in ps]
    b = together([together(big), together(tech)]) if len(big) == 2 and len(tech) == 2 else together(list(ps.values()))
    if not jumps: return b
    L = J if J is not None else J0 if rc is s else jumps_for(heat(rc))
    return plate2(L, b, [.05] * len(L))


def near_(a, b): return float(np.abs(np.log(a) - np.log(b)).max())
