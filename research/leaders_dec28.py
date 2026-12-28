"""Round 6 (Dec 28, 2026): trying to break "leaders of their own niche" from round 4, and mixing the ideas that passed. Honest data. SAVED TO GITHUB BEFORE ANY RUN,
but after seeing round 4, so good numbers here are partly hindsight.

LEADERS: half of the score is how far a stock beat its own niche over 6 months, half how far it beat SPY over a year, skipping the last month.
Questions: does it need exactly 6 months or this size of niche (it shouldn't)? Does the niche matter, or would any group do (random groups) or just SPY? Does it hold on
other start days, at twice the cost, and without its luckiest stocks?     cd research && python leaders_dec28.py      results: leaders_dec28.csv
"""
import niches_dec28 as four
from niches_dec28 import *

four.FILE = os.path.join(HERE, "leaders_dec28.csv")
four.DRAWS = 2
V = honest.kit.VERSIONS
X3 = []
for block in range(1, 4):
    while len(V) % 12 != block * 3 % 12:
        V.append(dict(V[0]))
    for v in V[:24]:
        X3.append(len(V))
        V.append(dict(v))
span = lambda k: REL - np.r_[np.full((k, M), np.nan), REL[:-k]]


@functools.lru_cache(3)
def group_mean(k, size, seed=None):
    """How far each stock's niche beat SPY over k days (average of its members)."""
    x, out = span(k), np.full((N, M), np.nan, np.float32)
    g = np.random.default_rng(seed)
    for a in range(START, N, 63):
        b, ok = min(a + 63, N), np.where(BUYABLE[a])[0]
        if seed is None:
            y = np.add.reduceat(np.clip(honest.kit._rel[a - 378:a + 1, ok], -.15, .15), np.arange(0, 379, 3), axis=0)
            z = (y - y.mean(0)) / (y.std(0) + 1e-9)
            d = np.sqrt((1 - np.clip(z.T @ z / len(z), -1, 1)) / 2)
            np.fill_diagonal(d, 0)
            lab = fcluster(linkage(squareform(d, checks=False), "ward"), max(len(ok) // size, 20), "maxclust")
        else:
            lab = g.integers(0, len(ok) // size, len(ok))
        for i in np.unique(lab):
            m = ok[lab == i]
            if len(m) >= 3:
                out[a:b, m] = np.nanmean(x[a:b][:, m], 1)[:, None]
    return out


def lead(k=126, size=14, seed=None, w=.5):
    return pick((1 - w) * r01(span(k) - group_mean(k, size, seed)) + w * r01(year()))


four.IDEAS = {
    "leaders, as in round 4": lambda: account([lead()]),
    "leaders, on other start days (x3)": lambda: account([lead()], versions=X3),
    "strength, on other start days (x3)": lambda: account([L()[0]], versions=X3),
    "leaders at twice the cost": lambda: account([lead()], cost=.003),
    "strength at twice the cost": lambda: account([L()[0]], cost=.003),
    "leaders over 3 months": lambda: account([lead(63)]), "leaders over 9 months": lambda: account([lead(189)]),
    "leaders, niches of 8": lambda: account([lead(size=8)]), "leaders, niches of 30": lambda: account([lead(size=30)]),
    "leaders, only against their niche (no year part)": lambda: account([lead(w=0.)]),
    "leaders, only the year part": lambda: account([lead(w=1.)]),
    "leaders against SPY instead of their niche": lambda: account([pick(.5 * r01(span(126)) + .5 * r01(year()))]),
    **{f"random groups instead of niches {s + 1}": (lambda s=s: account([lead(seed=s)])) for s in range(4)},
    "MIX leaders + managers": lambda: account([lead(), L()[2]]),
    "MIX leaders + strength": lambda: account([lead(), L()[0]]),
    "MIX leaders + strength + managers": lambda: account([lead(), L()[0], L()[2]]),
    "MIX leaders + fame + managers (leaders replace strength)": lambda: account([lead(), L()[1], L()[2]]),
    "MIX leaders + strength + managers, other start days (x3)": lambda: account([lead(), L()[0], L()[2]], versions=X3),
}

if __name__ == "__main__":
    four.main()
