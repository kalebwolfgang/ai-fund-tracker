"""The market's own split, with an extra bet on the industry that is winning, and a rule to pull back (Kaleb's idea, Dec 28, 2026, 9pm). SAVED TO GITHUB BEFORE ANY RUN.      GitHub > Actions > Research data > winner_bet        results: data/long/winner_bet.csv, winner_bet_after.csv
100 YEARS, so that "the biggest winner 4 quarters in a row" happens more than once or twice: the industry returns of Kenneth French's data library, July 1926 on. His terms: to be used as academics would, for statistics, charts and figures; the data itself may not be passed on. So this runs on GitHub, keeps the data in memory and saves only our results.
THE ACCOUNT. Every industry gets its share of the whole market's money. Every quarter the industry that did best over the last 3, 6 or 12 months gets 1.5 or 2 times its share; all the others give up the same part of theirs. 0.1% of what is traded because of the bet. Against the market itself (all industries at their share).
PULL BACK. none | after N quarters in a row as the winner (N = 2, 3, 4; Kaleb's is 4): back to its normal share, or down to half of it, until another one wins | or: the bet stays on an industry until it falls out of the best 30%, as the main account does with stocks.
ALSO: the same bet on the best three.
CHOOSE on 1927-1969, JUDGE on 1970-1999 and 2000-now. 12 industries are the main set; 10, 17, 30 and 49 to see if it depends on how you cut. LUCK: 1,000 accounts whose winner is drawn at random each quarter. A FIND = ahead of the market in all three spans AND better than 95 of 100 random ones in both judged spans.
AFTER A STREAK: what did an industry do against the market in the next quarter and year after winning 1, 2, 3, 4 or more quarters in a row?"""
import io
import os
import re
import zipfile

import numpy as np
import pandas as pd
import requests

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "long", ""); URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{}_Industry_Portfolios_CSV.zip"
UA = {"User-Agent": "ai-fund-tracker/1.0 (https://github.com/kalebwolfgang/ai-fund-tracker; research, one-time)"}
SPANS = (("1927-1969", 1927, 1969), ("1970-1999", 1970, 1999), ("2000-now", 2000, 2100), ("2012-now", 2012, 2100), ("all", 1927, 2100))


def load(n):
    z = zipfile.ZipFile(io.BytesIO(requests.get(URL.format(n), headers=UA, timeout=120).content)); t = z.read(z.namelist()[0]).decode("latin-1").splitlines(); out = {}
    for key in ("Average Value Weighted Returns -- Monthly", "Number of Firms in Portfolios", "Average Firm Size"):
        i = next(k for k, l in enumerate(t) if key.lower() in l.lower()); head = [c.strip() for c in t[i + 1].split(",")][1:]; rows = []
        for l in t[i + 2:]:
            c = [x.strip() for x in l.split(",")]
            if not re.fullmatch(r"\d{6}", c[0]):
                break
            rows.append([c[0]] + [float(x) for x in c[1:]])
        out[key[:9]] = pd.DataFrame(rows, columns=["m"] + head).set_index("m").where(lambda d: d > -99)
    r, k, s = out.values(); return r / 100, (k * s).reindex(r.index)


def play(r, cap, look, bet, pull=None, down=1., top=1, pick=None, hold=0):
    """Returns (monthly return of the account, of the market, [(quarter, winner, streak)])."""
    R, C = r.values, np.nan_to_num(cap.values); n = len(R); lr = np.log1p(np.nan_to_num(R)); cum = np.cumsum(lr, 0); a, m, w = np.zeros(n), np.zeros(n), None; log, streak, last, kept = [], 0, None, None
    for t in range(n):
        base = C[t] / C[t].sum()
        if t >= 12 and int(r.index[t][4:]) % 3 == 1:                                                         # January, April, July, October
            past = cum[t - 1] - (cum[t - 1 - look] if t - 1 - look >= 0 else 0); past = np.where(C[t] > 0, past, -9); order = np.argsort(-past); win = order[:top] if pick is None else [pick[t]]; one = int(win[0]); streak = streak + 1 if one == last else 1; last = one
            if hold:
                kept = kept if kept is not None and kept in order[:max(int(round(hold * len(order))), 1)] else one; win = [kept]
            log.append((t, one, streak)); f = np.ones(len(base)); f[win] = bet if pull is None or streak < pull else down
        elif w is None:
            f = np.ones(len(base))
        g = f * base; extra = (g - base)[f != 1].sum(); rest = base[f == 1].sum(); x = np.where(f != 1, g, base * (1 - extra / rest)); x = np.maximum(x, 0); x /= x.sum(); y = x - base
        cost = 0 if w is None else .001 * np.abs(y - w).sum(); w = y; rr = np.nan_to_num(R[t]); a[t] = (x * rr).sum() - cost; m[t] = (base * rr).sum()
    return a, m, log


def grade(a, m, yr, y0, y1):
    z = (yr >= y0) & (yr <= y1); q = 12 / z.sum(); e = (np.prod(1 + a[z]) ** q - np.prod(1 + m[z]) ** q) * 100; d = (np.log1p(a) - np.log1p(m))[z]; k = len(d) // 3; s = d[:k * 3].reshape(k, 3).sum(1); y = pd.Series(d).rolling(12).sum().min() * 100
    return e, s.mean() * 4 / (s.std() * 2) * (len(d) / 12) ** .5, y


if __name__ == "__main__":
    rows, after = [], []
    for n in (12, 10, 17, 30, 49):
        r, cap = load(n); yr = np.array([int(x[:4]) for x in r.index]); print(n, "industries", r.index[0], r.index[-1], list(r.columns)[:12], flush=True)
        versions = [(L, b, p, d, 1, 0) for L in (3, 6, 12) for b in (1.5, 2.) for p, d in ((None, 1.), (2, 1.), (3, 1.), (4, 1.), (4, .5))] + [(L, b, None, 1., 3, 0) for L in (3, 6, 12) for b in (1.5, 2.)] + [(L, b, None, 1., 1, .3) for L in (3, 6, 12) for b in (1.5, 2.)]
        for L, b, p, d, top, hold in versions:
            a, m, log = play(r, cap, L, b, p, d, top, None, hold); rows.append((n, L, b, "until out of the best 30%" if hold else "none" if p is None else f"after {p} in a row to {d}x", top, *[round(v, 2) for s in SPANS for v in grade(a, m, yr, *s[1:])]))
        for L in (3, 6, 12):                                                                                  # after a streak
            _, m, log = play(r, cap, L, 1.); lr, lm = np.log1p(np.nan_to_num(r.values)), np.log1p(m)
            for s in (1, 2, 3, 4, 5):
                ev = [(t, j) for t, j, k in log if (k == s if s < 5 else k >= 4)]; q = [lr[t:t + 3, j].sum() - lm[t:t + 3].sum() for t, j in ev if t + 3 <= len(lr)]; y = [lr[t:t + 12, j].sum() - lm[t:t + 12].sum() for t, j in ev if t + 12 <= len(lr)]
                if q:
                    after.append((n, L, str(s) if s < 5 else "4 or more", len(q), round(np.mean(q) * 100, 2), round(np.mean(np.array(q) > 0) * 100), round(np.mean(y) * 100, 2) if y else None, round(np.mean(np.array(y) > 0) * 100) if y else None, round(np.std(q) / len(q) ** .5 * 100, 2)))
        if n == 12:
            rng = np.random.default_rng(1); q = np.array([[v for s in SPANS for v in grade(*play(r, cap, 3, 2., pick=rng.integers(0, r.shape[1], len(r)))[:2], yr, *s[1:])] for _ in range(1000)]); rows.append((n, 0, 2., "RANDOM middle", 1, *np.median(q, 0).round(2))); rows.append((n, 0, 2., "RANDOM best 5%", 1, *np.quantile(q, .95, axis=0).round(2)))
    c = ["industries", "months_back", "bet", "pull_back", "top"] + [f"{k}_{s[0]}" for s in SPANS for k in ("points", "score", "worst12")]
    x = pd.DataFrame(rows, columns=c); x.to_csv(OUT + "winner_bet.csv", index=False); y = pd.DataFrame(after, columns=["industries", "months_back", "wins_in_a_row", "times", "next_quarter", "next_quarter_ahead_pct", "next_year", "next_year_ahead_pct", "give_or_take"]); y.to_csv(OUT + "winner_bet_after.csv", index=False)
    print(x[x.industries == 12].to_string()); print(y[y.industries == 12].to_string())
