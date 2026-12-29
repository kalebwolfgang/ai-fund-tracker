"""The first bucket test (Kaleb's idea: does the whole area move together?). Plan: two_part_score.md, "The first bucket test". 8 versions, no more.   python bucket_test.py
Small choices the plan left open, FIXED BEFORE THE FIRST RUN (Dec 29, 2026):
 - a signal needs at least 2 companies of the bucket that reported in the 45 days before (never the same day); it is their plain average, with one company never counting for more than 10 points of beat or 20 points of growth
 - "around at the time" = the bucket has 4 or more companies with a report in the last 150 days, the one we guess included
 - beat = sales against its own forecast, less its usual (middle of its last 8, at least 4). Speed = sales growth less the growth in its report before
 - stock (question 3): from the first close after the latest of those others to the first close after its own report, against XLK
 - bucket (question 4): once a month, on the last trading day; the average of the bucket's companies over the next 63 trading days, against XLK
 - right = the signal and what came next have the same sign. Random: the companies are dealt into buckets of the same sizes 200 times and everything is done again."""
from side_by_side import *

LAB = pd.read_csv(ROOT + "/data/labels/tech_buckets.csv").set_index("ticker").bucket; rng = np.random.default_rng(7)
x = load(); x = x[x.ticker.isin(LAB.index)].sort_values(["ticker", "filed"]).reset_index(drop=True); g = x.groupby("ticker"); x["beat"] = x.beat.where(x.beat.abs() <= 30)
x["extra"] = x.beat - g.beat.transform(lambda s: s.shift(1).rolling(8, min_periods=4).median()); d = pd.to_datetime(x.filed); gap = (d - d.groupby(x.ticker).shift(1)).dt.days; x["speed"] = (x.growth - g.growth.shift(1)).where(gap.between(45, 200)); x = x.sort_values("filed").reset_index(drop=True)
T = {k: i for i, k in enumerate(LAB.index)}; tk = x.ticker.map(T).to_numpy(); day = (pd.to_datetime(x.filed) - pd.Timestamp("2000-01-01")).dt.days.to_numpy(); fc = np.searchsorted(DAYS, x.first_close.fillna("9999").astype(str)); names, B0 = np.unique(LAB.values, return_inverse=True)
e = pd.read_csv(ROOT + "/data/long/industry_etfs.csv.xz"); e = e[e.etf == "XLK"].set_index("day"); r = (e.close + e.dividend.fillna(0)) / e.close.shift(1); XLK = pd.Series(r.fillna(1).cumprod()).reindex(DAYS).to_numpy(); PX = np.stack([P[k].to_numpy(float) if k in P else np.full(len(DAYS), np.nan) for k in LAB.index])
V = {"beat": x.extra.clip(-10, 10).to_numpy(float), "speed": x.speed.clip(-20, 20).to_numpy(float)}; N = len(x)
i, j = np.nonzero((day[:, None] > day[None, :]) & (day[:, None] - day[None, :] <= 45) & (tk[:, None] != tk[None, :])); near = np.zeros((N, len(T)), bool); a, b = np.nonzero((day[:, None] >= day[None, :]) & (day[:, None] - day[None, :] <= 150)); near[a, tk[b]] = True
ME = np.array([k for k in range(len(DAYS) - 1) if DAYS[k][:7] != DAYS[k + 1][:7] and DAYS[k] >= "2010-03"]); mday = (pd.to_datetime([DAYS[k] for k in ME]) - pd.Timestamp("2000-01-01")).days.to_numpy()
mi, mj = np.nonzero((fc[None, :] <= ME[:, None]) & (mday[:, None] - day[None, :] <= 45)); mnear = np.zeros((len(ME), len(T)), bool); a, b = np.nonzero((fc[None, :] <= ME[:, None]) & (mday[:, None] - day[None, :] <= 150)); mnear[a, tk[b]] = True
at = lambda M, k: np.where((k >= 0) & (k < len(DAYS)), M[np.clip(k, 0, len(DAYS) - 1)], np.nan); FWD = np.stack([[at(PX[t], np.array([k + 63]))[0] / PX[t][k] - 1 for t in range(len(T))] for k in ME]); FX = np.array([at(XLK, np.array([k + 63]))[0] / XLK[k] - 1 for k in ME])


def avg(rows, vals, n, least=2):
    ok = np.isfinite(vals); c = np.bincount(rows[ok], minlength=n); s = np.bincount(rows[ok], vals[ok], minlength=n); return np.where(c >= least, s / np.maximum(c, 1), np.nan)


def run(B, outside=False):
    """{(signal, question): (signal values, what came next, dates)} for one dealing of the companies into buckets."""
    out = {}; same = B[tk[i]] == B[tk[j]]; around = np.array([near[n, B == B[tk[n]]].sum() for n in range(N)]) >= 4; k = ~same if outside else same; I, J = i[k], j[k]; start = np.zeros(N, int); np.maximum.at(start, i[same], fc[j[same]])
    ok3 = (start > 0) & (start < fc) & (fc < len(DAYS)); s3 = np.where(ok3, start, 0); f3 = np.where(ok3, np.minimum(fc, len(DAYS) - 1), 0); move = np.where(ok3, PX[tk, f3] / PX[tk, s3] - XLK[f3] / XLK[s3], np.nan)
    for s, v in V.items():
        z = np.where(around, avg(I, v[J], N), np.nan)
        for q, y in (("1 beats by more than usual", V["beat"]), ("2 growth speeds up", V["speed"]), ("3 its stock until its report", move)): out[s, q] = (z, y, x.filed.to_numpy())
        Z, Y, D = [], [], []
        for b in np.unique(B):
            m = B == b; al = (mnear[:, m]).sum(1) >= 4; kk = (B[tk[mj]] != b) if outside else (B[tk[mj]] == b); sg = avg(mi[kk], v[mj[kk]], len(ME)); F = np.where(mnear[:, m], FWD[:, m], np.nan); cnt = np.isfinite(F).sum(1); y = np.where(cnt >= 3, np.nansum(F, 1) / np.maximum(cnt, 1), np.nan) - FX
            Z.append(np.where(al, sg, np.nan)); Y.append(y); D.append(np.array([DAYS[q] for q in ME]))
        out[s, "4 the bucket's next 3 months"] = (np.concatenate(Z), np.concatenate(Y), np.concatenate(D))
    return out


def right(z, y, keep=None):
    k = np.isfinite(z) & np.isfinite(y) & (z != 0) & (y != 0); k = k if keep is None else k & keep; return (100 * np.mean((z[k] > 0) == (y[k] > 0)) if k.sum() >= 20 else np.nan), int(k.sum())


if __name__ == "__main__":
    real, outs = run(B0), run(B0, True); deals = [run(rng.permutation(B0)) for _ in range(200)]; print(len(T), "tech companies,", N, "reports,", x.filed.min(), "to", x.filed.max(), "| XLK from", DAYS[np.flatnonzero(np.isfinite(XLK))[0]], "\n")
    for key, (z, y, dd) in real.items():
        p, n = right(z, y); k = np.isfinite(z); zo, yo, _ = outs[key]; po, no = right(zo, yo, k); e_, l_ = right(z, y, dd < "2015-06"), right(z, y, dd >= "2015-06"); s = np.array([right(*q[key][:2])[0] for q in deals]); beat = 100 * np.nanmean(s < p); w = np.isfinite(z) & np.isfinite(y); c = pd.Series(z[w]).corr(pd.Series(y[w]), method="spearman")
        up = 100 * np.mean(y[w & (z != 0)] > 0); ok = (p > po, beat > 95, (e_[0] > 50) == (l_[0] > 50)); print(f"{key[0]:5s} -> {key[1]:30s} right {p:.1f}% of {n} | outside the bucket {po:.1f}% | random buckets {np.nanmean(s):.1f}%, better than {beat:.0f} of 100 | before mid 2015 {e_[0]:.1f}% of {e_[1]}, since {l_[0]:.1f}% of {l_[1]} | link {c:+.2f} | 'yes' happens {up:.0f}% | tests passed {sum(ok)} of 3")
