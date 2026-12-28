"""The single best way each bucket lines up with how stocks do later (Dec 28, 2026). THE METHOD WAS SAVED TO GITHUB BEFORE THE RUN.     results: best_way.csv
Every number of the bucket x 5 time spans is tried on the OLDER half of its history only. The one with the strongest link there (SURE of 2.5 or more) wins. Then up to two more numbers of the same bucket are added, only if they make the
older half's link at least 5% stronger. The winner is then measured once on the NEWER half, which had no say (its first year is left out, because returns of the older half reach into it).
LINK, SURE and "similar stocks" as in all_buckets.py. FIFTHS = later return of the best fifth less the worst fifth. Done twice: all 4,000 stocks, and the 800 biggest only (where the best way may be another one).
NEWS also gets its headlines read for the first time: a plain list of good and bad words, on the only headlines saved with their text (2026). Too short for two halves of years, so it is split into January to June and July on."""
from all_buckets import *

Y1, Y0 = np.stack([LATER[i][DAYS] for i in range(5)]), size_later()
SN, SH = list(SPANS), list(SPANS.values())


def pr(y, ok):
    return pd.DataFrame(np.where(ok, y, np.nan)).rank(axis=1, pct=True).values


def corr(x, y, need=150):
    g = np.isfinite(x) & np.isfinite(y)
    n = g.sum(1)
    a, b = np.where(g, x, 0), np.where(g, y, 0)
    a, b = np.where(g, a - (a.sum(1) / np.maximum(n, 1))[:, None], 0), np.where(g, b - (b.sum(1) / np.maximum(n, 1))[:, None], 0)
    s = np.sqrt((a * a).sum(1) * (b * b).sum(1))
    return np.where((n >= need) & (s > 0), (a * b).sum(1) / np.where(s > 0, s, 1), np.nan)


def fifths(x, y):
    r = pd.DataFrame(np.where(np.isfinite(y), x, np.nan)).rank(axis=1, pct=True).values
    top, low = np.where(r > .8, y, np.nan), np.where(r <= .2, y, np.nan)
    return np.where(np.isfinite(r).sum(1) >= 100, np.nanmean(top, 1) - np.nanmean(low, 1), np.nan)


rows = []
for who, ok in (("all 4,000", CELL[DAYS] >= 0), ("800 biggest", BIG)):
    R1, R0 = [pr(y, ok) for y in Y1], [pr(y, ok) for y in Y0]
    for b in BUCKETS:
        F = {k: np.where(ok, x, np.nan) for k, x in files(b).items()}
        R, Y = (R0, Y0) if b == "prices" else (R1, Y1)
        first = {}
        cand = []
        for k, x in F.items():
            for i in range(5):
                c = corr(x, R[i])
                t = np.where(np.isfinite(c))[0]
                if len(t) < 40:
                    continue
                first.setdefault("cut", []).append((t[0], t[-1]))
                cand.append((k, i, c))
        lo, hi = min(a for a, _ in first["cut"]), max(z for _, z in first["cut"])
        cut = (lo + hi) // 2                                  # the same day for the whole bucket
        tried = []
        for k, i, c in cand:
            m, s = tval(c[:cut], SH[i])
            if np.isfinite(s):
                tried.append((abs(m) if abs(s) >= 2.5 else 0, k, i, m, s))
        if not tried or max(tried)[0] == 0:
            print(f"{who:12} {b:9} nothing had SURE of 2.5 in the older half ({len(tried)} ways)")
            rows.append(dict(who=who, bucket=b, way="none", ways=len(tried)))
            continue
        _, k, i, m, s = max(tried)
        use, side = [k], [np.sign(m)]
        flip = lambda x, q: x if q > 0 else 1 - x
        mixof = lambda ks, qs: np.where(np.isfinite(F[ks[0]]), np.mean([np.nan_to_num(flip(F[a], q), nan=.5) for a, q in zip(ks, qs)], 0), np.nan)
        now_ = abs(m)
        for _ in range(2):
            more = []
            for k2 in F:
                if k2 in use:
                    continue
                q = np.sign(tval(corr(F[k2], R[i])[:cut], SH[i])[0])
                if np.isfinite(q) and q:
                    more.append((tval(corr(mixof(use + [k2], side + [q]), R[i])[:cut], SH[i])[0], k2, q))
            if not more or max(more)[0] < now_ * 1.05:
                break
            now_, k2, q = max(more); use.append(k2); side.append(q)
        a0 = cut + 12
        for nm, x in (("best single", flip(F[use[0]], side[0])), ("best mix", mixof(use, side))):
            if nm == "best mix" and len(use) == 1:
                continue
            c = corr(x, R[i]); f = fifths(x, Y[i])
            o, n, z = tval(c[:cut], SH[i]), tval(c[a0:], SH[i]), tval(f[a0:], SH[i])
            zo = tval(f[:cut], SH[i])
            by = [np.nanmean(c[(YEAR[DAYS] == y) & (np.arange(len(DAYS)) >= a0)]) for y in range(2011, 2027) if np.isfinite(c[(YEAR[DAYS] == y) & (np.arange(len(DAYS)) >= a0)]).any()]
            name = " + ".join(("" if q > 0 else "LOW ") + a for a, q in zip(use[:1] if nm == "best single" else use, side))
            rows.append(dict(who=who, bucket=b, kind=nm, way=name, span=SN[i], ways=len(tried), old_link=o[0], old_sure=o[1], new_link=n[0], new_sure=n[1], better_of_two=50 + 100 * np.arcsin(n[0]) / np.pi, fifths_old=zo[0] * 100, fifths_new=z[0] * 100, fifths_sure=z[1], years_right=sum(v > 0 for v in by), years=len(by), unseen_from=DATES[DAYS[a0]][:7]))
            print(f"{who:12} {b:9} {nm:11} of {len(tried):3}: {name} -> {SN[i]} | older {o[0]:+.3f} ({o[1]:+.1f}) | UNSEEN from {DATES[DAYS[a0]][:7]}: {n[0]:+.3f} ({n[1]:+.1f}), better of two {50 + 100 * np.arcsin(n[0]) / np.pi:.1f}, right in {sum(v > 0 for v in by)} of {len(by)} years | best less worst fifth: older {zo[0]:+.1%}, unseen {z[0]:+.1%} ({z[1]:+.1f})", flush=True)
pd.DataFrame(rows).round(4).to_csv(os.path.join(HERE, "best_way.csv"), index=False)
