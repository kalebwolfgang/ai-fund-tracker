"""The strongest form of the research idea, checked again (Dec 28, 2026). SAVED TO GITHUB BEFORE ANY RUN.
The idea: among the 500 biggest companies, the 30 that spend the most on research for what the whole company costs. "Only the biggest 500" was one of 18 checks in break_research.py, so part of its lead over the plain
idea can be luck. Here: is 500 an island, does it survive the same attacks, and does it hold in the other lab (honest.py: other prices, other pretend account), also next to the live teams?
   cd research && python research_big.py one     (this lab)      python research_big.py two     (the other lab)      results: research_big.csv
"""
import os
import sys
import numpy as np
import pandas as pd

HERE_ = os.path.dirname(os.path.abspath(__file__))
FILE, SCORE = os.path.join(HERE_, "research_big.csv"), "/tmp/research_score.npz"


def one():
    import long_ideas as L
    from long_ideas import T, V, U, N, M, gate, rk, run, grade, show, day, START, IND3, against, ETFS, DATES, CIK, CO, returns, SPY
    RD = np.where(T["research_and_development"] > 0, T["research_and_development"], np.nan)
    x = np.where(U, RD / V, np.nan).astype(np.float32)
    size = rk(V)
    big = np.where(size >= .5, x, np.nan)
    np.savez(SCORE, x=big, all=x, dates=DATES, cik=CIK, mv=V)
    rows = []

    def test(name, s, **k):
        p, a = run(s, START, **k)
        g = show(name, p, a)
        rows.append(dict(name=name, **{c: round(float(g[c]), 2) for c in ("old", "new", "all", "won", "score", "worst12", "drop")}))
        return p, a
    p, a = test("BIG 500, the idea", big)
    for e in ("QQQ", "IWF", "MTUM"):
        c = ETFS[e].values if e != "MTUM" else np.where(np.arange(N) >= day("2013-04-19"), ETFS[e].fillna(0).values, SPY)
        show(e + " (a real fund: just own tech / growth / strength)", np.r_[1, np.cumprod(1 + c[a + 1:])], a)
    for n in (200, 300, 400, 600, 700, 800):
        test(f"only the biggest {n}", np.where(size >= 1 - n / 1000, x, np.nan))
    for n in (15, 20, 40, 50):
        test(f"{n} stocks", big, n=n, keep=3 * n)
    test("looked at every quarter", big, step=63); test("looked at twice a year", big, step=126); test("twice the cost", big, cost=.003); test("known three months late", L.lag(big, 63))
    test("never more than 6 from one industry", big, sector_cap=6); test("against its own industry", np.where(size >= .5, against(x, IND3), np.nan)); test("without drug companies", np.where(np.isin(IND3, [283, 873]), np.nan, big))
    test("without computer chips, computers and software", np.where(np.isin(IND3, [357, 367, 366, 737]), np.nan, big))
    R, gain = returns(), np.zeros(M)
    for t in range(a, N - 1):
        if (t - a) % 21 == 0:
            o = np.argsort(-np.nan_to_num(big[t], nan=-1))[:30]
        gain[o] += (R[t + 1, o] - SPY[t + 1]) / 30
    best = np.argsort(-gain)
    print("made the most:", [(CO.symbol.iloc[j], round(100 * gain[j])) for j in best[:15]], "| cost the most:", [(CO.symbol.iloc[j], round(100 * gain[j])) for j in best[::-1][:8]], "| companies", int((gain != 0).sum()))
    for n in (5, 10, 20):
        s = big.copy(); s[:, best[:n]] = np.nan
        test(f"without its {n} luckiest companies", s)
    r = []
    for s in range(40):
        q, _ = run(np.where(np.isfinite(big) & (RD / T["revenue"] > .03), np.random.default_rng(s).random((1, M)).repeat(N, 0), np.nan), START)
        g = grade(q, a); r.append((g["old"], g["new"], g["all"], g["score"], g["won"]))
    r = np.array(r)
    print(f"40 x random companies that do research, biggest 500: middle {np.median(r[:, 0]):+.1f} / {np.median(r[:, 1]):+.1f} / {np.median(r[:, 2]):+.1f}, best {r[:, 2].max():+.1f}, best score {r[:, 3].max():+.1f}, most years won {r[:, 4].max():.0f}")
    rows.append(dict(name="random research companies, biggest 500 (middle of 40)", old=np.median(r[:, 0]).round(2), new=np.median(r[:, 1]).round(2), all=np.median(r[:, 2]).round(2), score=np.median(r[:, 3]).round(2)))
    pd.DataFrame(rows).to_csv(FILE, index=False)
    for d in ("2012-06-29", "2018-06-29", "2022-06-30", "2025-06-30", DATES[-1]):
        t = min(day(d), N - 1); o = np.argsort(-np.nan_to_num(big[t], nan=-1))[:30]
        print(d, " ".join(f"{CO.symbol.iloc[j]}:{x[t, j]:.0%}" for j in o))


def two():
    import company_results
    import honest
    from honest import rank, account, live_teams, yearly, by_year, OLD, MID, END, STOCKS, DATES, N, M, BUYABLE, borrow, random_team
    z = np.load(SCORE)
    own, col = company_results.owners(), {s: j for j, s in enumerate(STOCKS)}
    at = np.clip(np.searchsorted(z["dates"], DATES, side="right") - 1, 0, None)
    big, every = np.full((N, M), np.nan, np.float32), np.full((N, M), np.nan, np.float32)
    dn = np.array(DATES)
    for j, c in enumerate(z["cik"]):
        for s, a, b in own.get(str(c), []) + own.get(str(c).zfill(10), []):
            if s in col:
                on = (dn >= a) & (dn <= b)
                for out, src in ((big, z["x"][:, j]), (every, z["all"][:, j])):
                    v = src[at]
                    out[on, col[s]] = np.where(np.isfinite(v[on]), v[on], out[on, col[s]])
    print("known in both labs on a usual day:", int(np.isfinite(big[N // 2]).sum()), "of the lab's", int(np.isfinite(z["x"][at[N // 2]]).sum()))
    RB = rank(np.where(np.isfinite(big), big, -9)); RA = rank(np.where(np.isfinite(every), every, -9))
    res = {}
    for seed in range(3):
        borrow(seed)
        S, F, G = live_teams()
        todo = {"live account (3 teams)": [S, F, G], "research, biggest 500, alone": [RB], "research, biggest 1,000, alone": [RA], "strength alone": [S], "live + research as a 4th team": [S, F, G, RB], "research instead of strength": [RB, F, G], "research instead of fame": [S, RB, G],
                "research instead of managers": [S, F, RB], "research + strength": [RB, S], "research + managers": [RB, G]}
        for i in range(4):
            todo[f"live + random research companies {i + 1}"] = [S, F, G, rank(np.where(np.isfinite(big), np.random.default_rng(10 * seed + i).random((1, M)), -9))]
        for k, t in todo.items():
            res.setdefault(k, []).append(account(t))
    out = pd.read_csv(FILE)
    for k, ps in res.items():
        f = lambda *s: float(np.mean([yearly(p, *s) for p in ps]))
        rel = [np.log(p) - np.log(np.r_[1, np.cumprod(1 + honest.SPY[honest.START + 1:honest.START + len(p)])]) for p in ps]
        w = np.mean([np.exp((q[252:] - q[:-252]).min()) - 1 for q in rel]) * 100
        y = f((MID[0], END)); o = f(OLD); al = f()
        print(f"{k:36} 2020-23 {o:+5.1f} | 2024-26 {y:+5.1f} | all {al:+5.1f} | worst 12 months {w:+.0f} | {by_year(ps[0])}", flush=True)
        out = pd.concat([out, pd.DataFrame([dict(name="OTHER LAB: " + k, old=round(o, 2), new=round(y, 2), all=round(al, 2), worst12=round(w, 1))])])
    out.to_csv(FILE, index=False)


if __name__ == "__main__":
    {"one": one, "two": two}[sys.argv[1]]()
