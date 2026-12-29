"""Second look at the one sign that stood out in sector_moves.py: new shares. Is it timing, or just the same areas (real estate, utilities) all the time? Written after seeing the result, so it can only weaken it."""
from sector_moves import *
np.seterr(all="ignore"); import warnings; warnings.filterwarnings("ignore"); S = signs(); P = places(S); f = np.array([fwd(t, 252) for t in T0]); Y = np.array([int(DATES[t][:4]) for t in T0]); i = list(SIGN).index("new shares"); w = worst(P[:, i])
print("how often each area is among its 3 worst:", {NAME[e]: f"{100 * w[:, k].mean():.0f}%" for k, e in enumerate(E_)})
own = f - np.nanmean(f, 0); print("gap with each area's own average taken away:", {n: round(gap(w, own, r)[0], 1) for n, r in (("all", Y > 0), ("2012-18", Y < 2019), ("2019-26", Y >= 2019))})
for e in ("VNQ", "XLU", "XLK"): k = [q for q in range(11) if E_[q] != e]; print("without", NAME[e], round(gap(pd.DataFrame(P[:, i][:, k]).rank(axis=1).values <= 3, f[:, k], Y > 0)[0], 1))
