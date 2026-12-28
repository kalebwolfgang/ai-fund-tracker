"""Points card, round 2 (Dec 28, 2026). SAVED TO GITHUB BEFORE ANY RUN. Written after round 1 (points.py), which showed: leaving out the dangerous stocks also leaves out the big winners (strength +5.7 a year in 2019-26 became -3.9),
but made "research against price" steadier (won 6 of 8 years for 5, worst 12 months -14 for -24, at 2 points less).       python points2.py card | one | two     results: points2.csv

GOOD SIDE. Wild stocks both crash and soar. So: among stocks EQUALLY wild (same fifth of last year's swings), whose big move (20%+ in a year) was up and whose was down? A card as in round 1, chosen only on answers finished by the end of 2018.
VERSIONS (1,000 biggest, 30 stocks a team, 2019 to 2026 shown first): A strength, worst 30% on the good side left out   B strength + good side, points added   C research against price, worst 30% left out   D research + good side
  E good side alone among the wildest 40%.       SIDE BY SIDE, equal money, evened out each quarter: F strength / research   G strength / research without danger   H F + E   I A / C   J strength / research without danger / E
CONTROLS: G with a random research company team in place of research (10 times); strength / QQQ.
LIVE ACCOUNT (other lab, 2020-26): with the worst 30% on the good side left out; the same with a random 30%; research without danger as a 4th team, and in the place of each team; a random team of research companies as 4th."""
import os
import sys
import numpy as np
import pandas as pd

HERE_ = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE_, "points2.csv"); CARD, CARD2 = "/tmp/points_card.npz", "/tmp/points_card2.npz"


def card():
    from conviction import CACHE, CELL, DATES, DAYS, LR, M, N, auc, files, ranks, returns
    cum = np.cumsum(np.log1p(returns()), 0, dtype=np.float64); ok = CELL[DAYS] >= 0
    wild = files("prices")["bumps, year"]; fifth = np.where(np.isfinite(wild), np.clip(np.nan_to_num(wild * 5), 0, 4.99).astype(int), -1)
    Y = np.full((len(DAYS), M), np.nan, np.float32)
    for i, t in enumerate(DAYS):
        if t + 253 < N:
            r = np.expm1(cum[t + 253] - cum[t + 1]); g = ok[i] & (LR[t + 1] != 0) & (np.abs(r) >= .2); Y[i, g] = r[g] > 0
    seen = np.array([d + 253 < N and DATES[min(d + 253, N - 1)] <= "2018-12-31" for d in DAYS])

    def score(P, when):
        s = []
        for t in np.where(when)[0]:
            for f in range(5):
                g = (fifth[t] == f) & np.isfinite(P[t]) & np.isfinite(Y[t])
                if g.sum() >= 40:
                    s.append(auc(P[t, g], Y[t, g]))
        return np.nanmean(s) * 100 if len(s) >= 100 else np.nan
    tot, w, says, text = np.zeros((len(DAYS), M), np.float32), np.zeros((len(DAYS), M), np.float32), [], []
    for b in ("prices", "results", "managers", "insiders"):
        F, one = files(b), {}
        for k, x in F.items():
            s = score(x, seen)
            if np.isfinite(s):
                one[k] = (max(s, 100 - s), 1 if s >= 50 else -1)
        f = lambda k_: F[k_] if one[k_][1] > 0 else 1 - F[k_]
        nm = lambda k_: ("" if one[k_][1] > 0 else "LOW ") + k_
        k = max(one, key=lambda z: one[z][0]); x, s, use = f(k), one[k][0], [nm(k)]
        two = {k2: score((x + f(k2)) / 2, seen) for k2 in sorted(one, key=lambda z: -one[z][0])[:12] if k2 != k}
        k2 = max(two, key=lambda z: np.nan_to_num(two[z]))
        if two[k2] > s + .3:
            x, s = (x + f(k2)) / 2, two[k2]; use.append(nm(k2))
        x = ranks(x); g = np.isfinite(x); tot += np.where(g, x, 0) * (s - 50); w += g * (s - 50); says.append(s - 50)
        text.append(f"good side: {b:9} {' + '.join(use):75} score to 2018 {s:.1f}")
    G = ranks(np.where(w >= sum(says) * .4, tot / np.maximum(w, 1e-9), np.nan))
    late = np.array([DATES[d] >= "2019" for d in DAYS])
    text.append(f"good side: THE WHOLE CARD, score to 2018 {score(G, seen):.1f}, UNSEEN 2019 on {score(G, late):.1f}")
    print("\n".join(text)); open(os.path.join(HERE_, "points2_card.txt"), "w").write("\n".join(text) + "\n")
    RS = files("results")["research against price"]
    np.savez(CARD2, good=G, wild=wild, research=RS, sales_research=np.isfinite(RS))


def one_():
    from conviction import DAYS, ETFS, M, N, account, day, files, grade
    z, y = np.load(CARD), np.load(CARD2); order = z["order"]; F = files("prices"); rows = []
    pct = lambda x: pd.DataFrame(np.where(order < 1000, x, np.nan)).rank(axis=1, pct=True).values
    half = lambda x: np.where(np.isfinite(x), x, .5)
    S = pct(np.nanmean(np.stack([F[k] for k in ("year without the last month", "last 6 months", "above its 200 days")]), 0)); RS = pct(y["research"]); G, W, D = half(pct(y["good"])), half(pct(y["wild"])), half(pct(z["danger"]))
    parts = (("unseen", "2019-01-02", N - 1), ("seen", "2012-01-03", day("2018-12-31")))

    def run_(x, off=(0, 7, 14)):
        full, p_ = np.full((N, M), np.nan, np.float32), pct(x)
        for i, t in enumerate(DAYS):
            full[t:DAYS[i + 1] if i + 1 < len(DAYS) else N] = p_[i]
        return {n: np.mean([account(full, day(a), off=o, end=e) for o in off], 0) for n, a, e in parts}

    def tell(name, P, quiet=False):
        g = {n: grade(P[n], day(a)) for n, a, e in parts}; u, s = g["unseen"], g["seen"]
        if not quiet:
            print(f"{name:58} 2019-26 {u['all']:+5.1f}, won {u['won']} of {u['years']}, score {u['score']:+.1f}, worst 12 months {u['worst12']:+.0f}, deepest fall {u['drop']:.0f}% | 2012-18 {s['all']:+5.1f}, won {s['won']} of {s['years']}, worst {s['worst12']:+.0f} | " + " ".join(f"{str(k)[2:]}:{v:+.0f}" for k, v in {**s["by"], **u["by"]}.items()), flush=True)
            rows.append(dict(lab="17 years", name=name, y2019_26=u["all"], won=u["won"], score=u["score"], worst12=u["worst12"], fall=u["drop"], y2012_18=s["all"], won_old=s["won"], worst12_old=s["worst12"]))
        return g

    def together(ps):
        out = {}
        for n in ("unseen", "seen"):
            r = np.array([np.r_[0, p[n][1:] / p[n][:-1] - 1] for p in ps]); w = np.ones(len(ps)) / len(ps); v = [1.]
            for t in range(1, r.shape[1]):
                w = w * (1 + r[:, t]); v.append(w.sum())
                if t % 63 == 0:
                    w = np.full(len(ps), w.sum() / len(ps))
            out[n] = np.array(v)
        return out
    P = {"strength": run_(S), "research": run_(RS), "research without danger": run_(np.where(D <= .7, RS, np.nan)), "A strength, good side only": run_(np.where(G > .3, S, np.nan)), "B strength + good side": run_(S + G), "C research, good side only": run_(np.where(G > .3, RS, np.nan)),
         "D research + good side": run_(RS + G), "E good side alone, wildest 40%": run_(np.where(W > .6, G, np.nan))}
    for k, p in P.items():
        tell(k, p)
    T = lambda *k: together([P[x] for x in k]); a, c, e, r = "A strength, good side only", "C research, good side only", "E good side alone, wildest 40%", "research without danger"
    tell("F strength / research", T("strength", "research")); tell("G strength / research without danger", T("strength", r)); tell("H strength / research / good side", T("strength", "research", e)); tell("I strength good side / research good side", T(a, c)); tell("J strength / research without danger / good side", T("strength", r, e))
    q = {n: np.r_[1, np.cumprod(1 + ETFS.QQQ.fillna(0).values[day(a_) + 1:e_ + 1])] for n, a_, e_ in parts}
    tell("control: QQQ alone", q); tell("control: strength / QQQ", together([P["strength"], q]))
    c_ = [tell("", together([P["strength"], run_(np.where(y["sales_research"], np.random.default_rng(i).random((1, M)), np.nan), off=(0, 10))]), True) for i in range(10)]
    print(f"control: strength / random research companies, 10 times: 2019-26 middle {np.median([g['unseen']['all'] for g in c_]):+.1f}, best {max(g['unseen']['all'] for g in c_):+.1f}, best score {max(g['unseen']['score'] for g in c_):+.1f} | 2012-18 middle {np.median([g['seen']['all'] for g in c_]):+.1f}")
    pd.DataFrame(rows).round(2).to_csv(FILE, index=False)


def two_():
    import company_results
    import honest
    from honest import rank, account, live_teams, yearly, by_year, OLD, MID, END, STOCKS, DATES, N, M, borrow
    z, y = np.load(CARD), np.load(CARD2); order = z["order"]
    big = lambda x: np.where(order < 1000, x, np.nan).astype(np.float32)
    src = {"danger": big(z["danger"]), "good": big(y["good"]), "research": big(y["research"])}
    ld = z["dates"][z["days"]]; own, col = company_results.owners(), {s: j for j, s in enumerate(STOCKS)}
    at, dn = np.clip(np.searchsorted(ld, DATES, side="right") - 1, 0, None), np.array(DATES)
    A = {k: np.full((N, M), np.nan, np.float32) for k in src}
    for j, c in enumerate(z["cik"]):
        for s, a, b in own.get(str(c), []) + own.get(str(c).zfill(10), []):
            if s in col:
                on = (dn >= a) & (dn <= b)
                for k in A:
                    v = src[k][at, j]; A[k][on, col[s]] = np.where(np.isfinite(v[on]), v[on], A[k][on, col[s]])
    pr = lambda x: np.nan_to_num(pd.DataFrame(np.where(honest.kit.BUYABLE, x, np.nan)).rank(axis=1, pct=True).values, nan=.5)
    d, g = pr(A["danger"]), pr(A["good"]); no = lambda t, bad: [np.where(bad, -1, q) for q in t]
    RT = rank(np.where(np.isfinite(A["research"]) & (d <= .7), A["research"], -9))
    res = {}
    for seed in range(2):
        borrow(seed); L = live_teams()
        todo = {"live account": L, "live, no danger (30% out)": no(L, d > .7), "live, good side only (30% out)": no(L, g < .3), "live + research without danger (4th)": L + [RT], "research w.d. instead of strength": [RT, L[1], L[2]], "research w.d. instead of fame": [L[0], RT, L[2]], "research w.d. instead of managers": [L[0], L[1], RT],
                "strength / research w.d.": [L[0], RT], "research without danger alone": [RT]}
        for i in range(3):
            q = np.random.default_rng(10 * seed + i).random((1, M))
            todo[f"control: live, random 30% out {i + 1}"] = no(L, q.repeat(N, 0) < .3); todo[f"control: live + random research (4th) {i + 1}"] = L + [rank(np.where(np.isfinite(A["research"]), q, -9))]
        for k, t in todo.items():
            res.setdefault(k, []).append(account(t))
    add = []
    for k, ps in res.items():
        f = lambda *s: float(np.mean([yearly(p, *s) for p in ps]))
        sp = lambda p: np.r_[1, np.cumprod(1 + honest.SPY[honest.START + 1:honest.START + len(p)])]
        w = np.mean([np.exp((q[252:] - q[:-252]).min()) - 1 for q in [np.log(p) - np.log(sp(p)) for p in ps]]) * 100
        fall = np.mean([(p / np.maximum.accumulate(p) - 1).min() for p in ps]) * 100
        o, y_, al = f(OLD), f((MID[0], END)), f()
        print(f"{k:42} 2020-23 {o:+5.1f} | 2024-26 {y_:+5.1f} | all {al:+5.1f} | worst 12 months {w:+.0f} | deepest fall {fall:.0f}% | " + " ".join(f"{a[2:]}:{b[0] - b[1]:+.0f}" for a, b in by_year(ps[0]).items()), flush=True)
        add.append(dict(lab="live account's", name=k, y2020_26=round(al, 2), worst12=round(w, 1), fall=round(fall, 1), y2020_23=round(o, 2), y2024_26=round(y_, 2)))
    out = pd.read_csv(FILE) if os.path.exists(FILE) else pd.DataFrame(columns=["lab"])
    pd.concat([out[out.lab != "live account's"], pd.DataFrame(add)]).to_csv(FILE, index=False)


if __name__ == "__main__":
    {"card": card, "one": one_, "two": two_}[sys.argv[1]]()
