"""A points card made of what each bucket does well (Kaleb's question, Dec 28, 2026). THE RULES AND THE LIST OF VERSIONS WERE SAVED TO GITHUB BEFORE ANY RUN.    python points.py card | one | two     results: points.csv
Plain ranks and weights, no learner, so it could run daily like collector/votes.py.

DANGER (0 = safest, 1 = most likely to fall 20%+ in a year): each bucket brings its best number for that, and a second one if it helps. Which ones is decided ONLY on answers that were finished by the end of 2018. A bucket's say = how far its
  score is above a coin flip in those years. Buckets: prices, results, managers, insiders. The share of the company sold short (FINRA, from 2018 on) is added with the say of the weakest of them: it has no years before 2019 to be judged on.
UPSIDE (1 = best): the same, for "did better than similar stocks a year later", among the 1,000 biggest.
VERSIONS, 1,000 biggest, 30 stocks, each tested on 2019 to 2026, which had no say in the card:
  1 upside alone   2 upside, not the 30% most dangerous   3 strength alone (our first team without its news)   4 strength, not the 30% most dangerous   5 strength + upside, not the 30% most dangerous   6 strength + upside - danger, all as points
  7 research against price, not the 30% most dangerous    8 safest 30 alone      Controls: 4 with a RANDOM 30% left out (10 times), 4 with 15% and 50% left out.
  THE LIVE ACCOUNT in the other lab (honest.py, 2020 to 2026): three teams as they are; the same with the 30% most dangerous left out (also 15%, 50%, and a random 30%); upside or safety as a 4th team.
BETTER means: more edge over SPY, or the same edge with a clearly smaller worst year, and more than the random leave-outs give."""
import os
import sys
import numpy as np
import pandas as pd

HERE_ = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE_, "points.csv"); CARD = "/tmp/points_card.npz"


def card():
    from conviction import CELL, CIK, DATES, DAYS, M, N, YEAR, auc, files, questions, ranks, value
    Q, V = questions(), value()[DAYS]
    order = (-np.where(CELL[DAYS] >= 0, np.nan_to_num(V), -1)).argsort(1).argsort(1)
    seen = np.array([d + 253 < N and DATES[min(d + 253, N - 1)] <= "2018-12-31" for d in DAYS])
    out, text = {}, []

    def score(P, Y, ok):
        s = []
        for t in np.where(seen)[0]:
            g = ok[t] & np.isfinite(P[t]) & np.isfinite(Y[t])
            if g.sum() >= 150:
                s.append(auc(P[t, g], Y[t, g]))
        return np.nanmean(s) * 100 if len(s) >= 24 else np.nan
    for nm, q, ok in (("danger", "drop 1y", CELL[DAYS] >= 0), ("upside", "beat 1y", (order < 1000) & (CELL[DAYS] >= 0))):
        tot, w = np.zeros((len(DAYS), M), np.float32), np.zeros((len(DAYS), M), np.float32)
        says = []
        for b in ("prices", "results", "managers", "insiders"):
            F = files(b)
            one = {}
            for k, x in F.items():
                s = score(x, Q[q], ok)
                if np.isfinite(s):
                    one[k] = (max(s, 100 - s), 1 if s >= 50 else -1)
            k = max(one, key=lambda z: one[z][0]); s, side = one[k]
            f = lambda k_: F[k_] if one[k_][1] > 0 else 1 - F[k_]
            x, use = f(k), [("" if side > 0 else "LOW ") + k]
            two = {k2: score((x + f(k2)) / 2, Q[q], ok) for k2 in sorted(one, key=lambda z: -one[z][0])[:14] if k2 != k}
            k2 = max(two, key=lambda z: np.nan_to_num(two[z]))
            if two[k2] > s + .3:
                x, s = (x + f(k2)) / 2, two[k2]; use.append(("" if one[k2][1] > 0 else "LOW ") + k2)
            x = ranks(x); say = s - 50; says.append(say)
            g = np.isfinite(x); tot += np.where(g, x, 0) * say; w += g * say
            text.append(f"{nm}: {b:9} {' + '.join(use):75} score to 2018 {s:.1f}, say {say:.1f}")
        if nm == "danger":
            x = files("against")["FINRA shorts, share of the company"]; g = np.isfinite(x); say = min(says)
            tot += np.where(g, x, 0) * say; w += g * say; text.append(f"{nm}: against   FINRA shorts, share of the company, say {say:.1f}")
        P = ranks(np.where(w >= sum(says) * .4, tot / np.maximum(w, 1e-9), np.nan)); out[nm] = P
        late = [auc(P[t, g], Q[q][t, g]) for t in range(len(DAYS)) if DATES[DAYS[t]] >= "2019" for g in [ok[t] & np.isfinite(P[t]) & np.isfinite(Q[q][t])] if g.sum() >= 150]
        text.append(f"{nm}: THE WHOLE CARD, score 2011-18 {score(P, Q[q], ok):.1f}, UNSEEN 2019 on {np.nanmean(late) * 100:.1f}")
    print("\n".join(text)); open(os.path.join(HERE_, "points_card.txt"), "w").write("\n".join(text) + "\n")
    np.savez(CARD, danger=out["danger"], upside=out["upside"], order=order, days=DAYS, dates=np.array(DATES), cik=np.array(CIK))


def one_():
    from conviction import DATES, DAYS, M, N, account, day, files, grade, show
    z = np.load(CARD); D, U_, order = z["danger"], z["upside"], z["order"]
    F, rows = files("prices"), []
    pct = lambda x: pd.DataFrame(np.where(order < 1000, x, np.nan)).rank(axis=1, pct=True).values
    S = pct(np.nanmean(np.stack([F[k] for k in ("year without the last month", "last 6 months", "above its 200 days")]), 0)); RS = pct(files("results")["research against price"])
    d, u = pct(D), pct(U_)
    d0, u0 = np.where(np.isfinite(d), d, .5), np.where(np.isfinite(u), u, .5)

    def go(name, x, dr=None, cut=.7, quiet=False):
        x = np.where((d0 if dr is None else dr) <= cut, x, np.nan) if cut < 1 else x
        full = np.full((N, M), np.nan, np.float32); p_ = pct(x)
        for i, t in enumerate(DAYS):
            full[t:DAYS[i + 1] if i + 1 < len(DAYS) else N] = p_[i]
        r = {}
        for part, a, e in (("seen 2012-18", "2012-01-03", "2018-12-31"), ("unseen 2019-26", "2019-01-02", None)):
            if quiet and part[0] == "s":
                continue
            a = day(a); p = np.mean([account(full, a, off=o, end=day(e) if e else None) for o in (0, 7, 14)], 0); g = grade(p, a); r[part] = g
        n = r["unseen 2019-26"]; s = r.get("seen 2012-18")
        if not quiet:
            print(f"{name:52} unseen 2019-26 {n['all']:+5.1f} a year, won {n['won']} of {n['years']}, score {n['score']:+.1f}, worst 12 months {n['worst12']:+.0f}, deepest fall {n['drop']:.0f}% | seen 2012-18 {s['all']:+5.1f} | " + " ".join(f"{str(k)[2:]}:{v:+.0f}" for k, v in n["by"].items()), flush=True)
            rows.append(dict(lab="17 years", name=name, unseen=n["all"], won=n["won"], score=n["score"], worst12=n["worst12"], fall=n["drop"], seen=s["all"]))
        return n
    go("1 upside alone", u, cut=1); go("2 upside, no danger", u); go("3 strength alone", S, cut=1); go("4 strength, no danger", S); go("5 strength + upside, no danger", S + u0); go("6 strength + upside - danger", S + u0 - d0, cut=1)
    go("7 research against price, no danger", RS); go("  research against price alone", RS, cut=1); go("8 safest 30 alone", -d, cut=1)
    go("4 with 15% left out", S, cut=.85); go("4 with 50% left out", S, cut=.5)
    r = [go("", S, dr=np.random.default_rng(i).random((1, M)).repeat(len(DAYS), 0), quiet=True) for i in range(10)]
    print(f"4 with a random 30% left out (10 times): middle {np.median([g['all'] for g in r]):+.1f}, best {max(g['all'] for g in r):+.1f}, worst 12 months middle {np.median([g['worst12'] for g in r]):+.0f}, deepest fall middle {np.median([g['drop'] for g in r]):.0f}%")
    rows.append(dict(lab="17 years", name="4 with a random 30% left out, middle of 10", unseen=np.median([g["all"] for g in r]), worst12=np.median([g["worst12"] for g in r]), fall=np.median([g["drop"] for g in r])))
    pd.DataFrame(rows).round(2).to_csv(FILE, index=False)


def two_():
    import company_results
    import honest
    from honest import rank, account, live_teams, yearly, by_year, OLD, MID, END, STOCKS, DATES, N, M, borrow
    z = np.load(CARD); ld = z["dates"][z["days"]]
    own, col = company_results.owners(), {s: j for j, s in enumerate(STOCKS)}
    at = np.clip(np.searchsorted(ld, DATES, side="right") - 1, 0, None); dn = np.array(DATES)
    A = {k: np.full((N, M), np.nan, np.float32) for k in ("danger", "upside")}
    for j, c in enumerate(z["cik"]):
        for s, a, b in own.get(str(c), []) + own.get(str(c).zfill(10), []):
            if s in col:
                on = (dn >= a) & (dn <= b)
                for k in A:
                    v = CACHE_[k][:, j]
                    v = v[at]; A[k][on, col[s]] = np.where(np.isfinite(v[on]), v[on], A[k][on, col[s]])
    B = honest.kit.BUYABLE
    d = pd.DataFrame(np.where(B, A["danger"], np.nan)).rank(axis=1, pct=True).values; d0 = np.where(np.isfinite(d), d, .5)
    print("danger known for", round(float(np.isfinite(d[honest.START:]).sum() / B[honest.START:].sum()), 2), "of what can be bought")
    res = {}
    for seed in range(3):
        borrow(seed); T3 = live_teams()
        no = lambda t, x, c: [np.where(x > c, -1, q) for q in t]
        todo = {"live account": T3, "live, no danger (30% out)": no(T3, d0, .7), "live, 15% out": no(T3, d0, .85), "live, 50% out": no(T3, d0, .5), "live + upside as a 4th team": T3 + [rank(np.where(np.isfinite(A["upside"]), A["upside"], -9))], "live + safest as a 4th team": T3 + [rank(np.where(np.isfinite(d), -d, -9))],
                "strength alone": [T3[0]], "strength alone, no danger (30% out)": no([T3[0]], d0, .7)}
        for i in range(3):
            todo[f"live, random 30% out ({i + 1})"] = no(T3, np.random.default_rng(10 * seed + i).random((1, M)).repeat(N, 0), .7)
        for k, t in todo.items():
            res.setdefault(k, []).append(account(t))
    out = pd.read_csv(FILE); add = []
    for k, ps in res.items():
        f = lambda *s: float(np.mean([yearly(p, *s) for p in ps]))
        sp = lambda p: np.r_[1, np.cumprod(1 + honest.SPY[honest.START + 1:honest.START + len(p)])]
        w = np.mean([np.exp((q[252:] - q[:-252]).min()) - 1 for q in [np.log(p) - np.log(sp(p)) for p in ps]]) * 100
        fall = np.mean([(p / np.maximum.accumulate(p) - 1).min() for p in ps]) * 100
        o, y, al = f(OLD), f((MID[0], END)), f()
        print(f"{k:38} 2020-23 {o:+5.1f} | 2024-26 {y:+5.1f} | all {al:+5.1f} | worst 12 months {w:+.0f} | deepest fall {fall:.0f}% | " + " ".join(f"{a[2:]}:{b[0] - b[1]:+.0f}" for a, b in by_year(ps[0]).items()), flush=True)
        add.append(dict(lab="live account's", name=k, unseen=round(al, 2), worst12=round(w, 1), fall=round(fall, 1), y2020_23=round(o, 2), y2024_26=round(y, 2)))
    pd.concat([out[out.lab != "live account's"], pd.DataFrame(add)]).to_csv(FILE, index=False)


if __name__ == "__main__":
    if sys.argv[1] == "two":
        CACHE_ = {k: np.load(CARD)[k] for k in ("danger", "upside")}
    {"card": card, "one": one_, "two": two_}[sys.argv[1]]()
