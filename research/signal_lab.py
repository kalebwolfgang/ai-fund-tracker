"""One yardstick for every bucket of data (Dec 28, 2026): after a signal, how did the stock do against similar stocks, 1 week to 1 year later?      LAB=wide is set here: the 4,000 biggest US companies of each day over $2.

SIMILAR = same tenth by size and same fifth by last year's climb, on the same day. So a signal gets no credit for "it was small" or "it was already climbing".
FRESH PRICES ONLY (added after the first insider run, before any other bucket): small companies don't have a price every day in this source. A signal counts only if there was a new price on the day of buying, else a jump that
came before the buy could look like a gain. The same for the stocks it is compared with.
TIMING. The news counts from the first close after it was public; the stock is bought at the close after that. The same signal on the same stock counts once in 21 trading days. One stock's gain is capped at +300%.
SURE = the average of the monthly averages / its wobble (a t-value; months that share days are allowed for). With hundreds of numbers looked at, 2 means nothing. So the same table is made with random similar stocks in
place of the real ones, and the best number those give is what luck can do.
A SIGNAL COUNTS when it points the same way in 2010-18 and 2019-26 with SURE of 2 or more in each, and its SURE over all years beats the best of the random tables.
"""
import os
os.environ["LAB"] = "wide"
from lab import *

SPANS = {"1 week": 5, "1 month": 21, "3 months": 63, "6 months": 126, "1 year": 252}
SIZES = {"all": (0, 9), "biggest 800": (8, 9), "next 1,600": (4, 7), "smallest 1,600": (0, 3)}      # by tenths: 0 = the smallest 400


@saved
def cells():
    """Each stock's size tenth (0 to 9) and climb fifth on each day, as one number; -1 = can't be bought."""
    U, V, cum = universe(), value(), np.cumsum(LR, 0, dtype=np.float64)
    out = np.full((N, M), -1, np.int16)
    for t in range(252, N):
        o = np.where(U[t])[0]
        if len(o) < 500:
            continue
        s = np.argsort(np.argsort(V[t, o])) * 10 // len(o)
        c = (cum[t - 21] - cum[t - 252])[o]
        out[t, o] = s * 5 + np.argsort(np.argsort(c)) * 5 // len(o)
    return out


CELL = cells()
MONTH = np.array([int(d[:4]) * 12 + int(d[5:7]) - 1 for d in DATES])
HALF = 2019 * 12


@saved
def _later():
    """Return from the close after day t over each span, less the average of its cell."""
    cum = np.cumsum(np.log1p(returns()), 0, dtype=np.float64)
    out = np.full((len(SPANS), N, M), np.nan, np.float32)
    for i, h in enumerate(SPANS.values()):
        for t in range(252, N - 1 - h):
            r = np.minimum(np.expm1(cum[t + 1 + h] - cum[t + 1]), 3)
            c = CELL[t]
            ok = (c >= 0) & (LR[t + 1] != 0)
            m = np.bincount(c[ok], r[ok], 50) / np.maximum(np.bincount(c[ok], minlength=50), 1)
            out[i, t, ok] = r[ok] - m[c[ok]]
    np.save(CACHE.replace(".pkl", "_later.npy"), out)
    return 1


def later():
    _later()
    return np.load(CACHE.replace(".pkl", "_later.npy"), mmap_mode="r")


LATER = later()


def once(t, j, gap=21):
    """Keeps the first of the same stock's signals in every 21 days."""
    o = np.lexsort((t, j))
    t, j, keep, last = t[o], j[o], np.zeros(len(t), bool), {}
    for i in range(len(t)):
        if t[i] - last.get(j[i], -999) >= gap:
            keep[i] = True
            last[j[i]] = t[i]
    return t[keep], j[keep]


def sure(x, mon, h):
    """Mean of monthly means, and that over its standard error with overlapping months allowed for."""
    k, inv = np.unique(mon, return_inverse=True)
    n = np.bincount(inv)
    m = (np.bincount(inv, x) / n)[n >= 3]
    if len(m) < 60:             # with fewer months the wobble can't be judged (24 at first: one tiny group then set the luck line at 8.2)
        return np.nan, np.nan
    e, L = m - m.mean(), max(h // 21, 1)
    v = (e @ e + 2 * sum((1 - q / (L + 1)) * (e[q:] @ e[:-q]) for q in range(1, L + 1))) / len(m)
    return m.mean(), m.mean() / np.sqrt(max(v, 1e-12) / len(m))


def judge(name, t, j, rng=None, sizes=SIZES):
    """All spans and sizes for one signal. t, j: day and stock of every time it fired. rng: random similar stocks instead."""
    ok = (t >= 252) & (t < N - 6)
    t, j = t[ok], j[ok]
    ok = CELL[t, j] >= 0
    t, j = once(t[ok], j[ok])
    c = CELL[t, j]
    if rng is not None:
        j = np.array([rng.choice(np.where(CELL[a] == b)[0]) for a, b in zip(t, c)], int)
    rows = []
    for sn, (lo, hi) in sizes.items():
        s = (c // 5 >= lo) & (c // 5 <= hi)
        for i, (hn, h) in enumerate(SPANS.items()):
            x = LATER[i, t[s], j[s]].astype(float)
            g = np.isfinite(x)
            x, mon = x[g], MONTH[t[s][g]]
            if len(x) < 100:
                continue
            m, z = sure(x, mon, h)
            a, za = sure(x[mon < HALF], mon[mon < HALF], h)
            b, zb = sure(x[mon >= HALF], mon[mon >= HALF], h)
            rows.append(dict(signal=name, size=sn, span=hn, times=len(x), extra=m * 100, sure=z, old=a * 100, old_sure=za, new=b * 100, new_sure=zb, won=(x > 0).mean() * 100))
    return pd.DataFrame(rows)


def bucket(signals, file, draws=10):
    """Judges every signal, sets the luck line with random stocks, saves and prints."""
    real = pd.concat([judge(k, *v) for k, v in signals.items()], ignore_index=True)
    top = []
    for d in range(draws):
        g = np.random.default_rng(d)
        r = pd.concat([judge(k, *v, rng=g) for k, v in signals.items()], ignore_index=True)
        top.append(r.sure.abs().max())
    line = max(top)
    same = (np.sign(real.old) == np.sign(real.new)) & (real.old_sure.abs() >= 2) & (real.new_sure.abs() >= 2)
    real["counts"] = same & (real.sure.abs() > line)
    real.round(2).to_csv(os.path.join(HERE, file), index=False)
    print(f"{len(signals)} signals, {len(real)} numbers. Best SURE from random stocks, {draws} tables: {np.round(sorted(top), 1)}. The line: {line:.1f}\n")
    for size in SIZES:
        q = real[real["size"] == size]
        print(size.upper(), "| extra % against similar stocks (SURE), * = counts")
        for k in signals:
            z = q[q.signal == k].set_index("span")
            if len(z):
                print(f"  {k:52} {int(z.times.iloc[0]):6}  " + "  ".join(f"{h}: {z.extra[h]:+5.1f} ({z.sure[h]:+.1f}){'*' if z.counts[h] else ' '}" for h in SPANS if h in z.index))
        print()
    return real
