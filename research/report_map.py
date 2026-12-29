"""Every quarterly results release of the 50 largest companies, next to its % return (Dec 29, 2026).

  python report_map.py            all companies  -> data/labels/report_returns.csv
  from report_map import *        REL (one row a release, text included), P (closes with dividends), reaction(), after()

The jump = the first close after the news against the last close before it. Which day that is comes from each company's own habit
(before the open, after the close, or paperwork a day late): of its 9 releases around that time, the day with the usual biggest move.
After = from that first close on, so you could really have bought then: 1 month (21 trading days), 3 months (63), 1 year (252).
"""
import glob, os, re
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); D = os.path.join(ROOT, "data", "long", "reports", "")
P = pd.concat([pd.read_csv(D + f, usecols=["day", "ticker", "whole"]) for f in ("prices.csv.xz", "prices_tech.csv.xz", "prices_more.csv.xz", "prices_gone.csv.xz") if os.path.exists(D + f)]).drop_duplicates(["day", "ticker"]).pivot(index="day", columns="ticker", values="whole"); P = P[P.SPY.notna()] if "SPY" in P else P; DAYS = P.index.values


KEPT = None


def releases():
    global KEPT
    if KEPT is None: KEPT = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for p in ("text_*", "tech_*") for f in sorted(glob.glob(D + p + ".csv.xz"))]).drop_duplicates(["accession", "filename"])      # the 50 largest first, so their full texts stay
    d = KEPT
    e = d[d.type.str.upper().str.startswith("EX-99")].copy(); e["n"] = e.text.str.len(); return d, e


def reaction(t, filed):
    """The row number of the first close that knew the news, for each filing day."""
    x = np.log(P[t].values); m = np.abs(np.r_[np.nan, np.diff(x)] - np.r_[np.nan, np.diff(np.log(P["SPY"].values))]); i = np.searchsorted(DAYS, filed)
    M = np.array([[m[k + j] if 0 <= k + j < len(m) else np.nan for j in (-1, 0, 1)] for k in i]); o = []
    for n, k in enumerate(i):
        w = M[max(0, n - 4):n + 5]; w = w[~np.isnan(w).any(1)]; o.append(k + (int(np.argmax(np.median(w, axis=0))) - 1 if len(w) >= 3 else 0))
    return np.array(o)


def after(t, i, a, b):
    """% from close i+a to close i+b."""
    x = P[t].values; g = lambda k: x[k] if 0 <= k < len(x) else np.nan
    return np.array([100 * (g(k + b) / g(k + a) - 1) for k in i])


EARLY = {("GOOGL", "2012-10-18"): 0}          # sent out by accident at lunchtime, "PENDING LARRY QUOTE" and all: the same day's close already knew


def returns(t, filed):
    if t not in P: P[t] = np.nan          # no prices (yet): the card stays, its returns are empty
    i = reaction(t, filed); i = np.array([np.searchsorted(DAYS, f) + EARLY[(t, f)] if (t, f) in EARLY else k for k, f in zip(i, filed)]); r = {"first_close": [DAYS[k] if k < len(DAYS) else "" for k in i]}
    for n, (a, b) in {"year_before": (-253, -1), "3m_before": (-64, -1), "jump": (-1, 0), "1m": (0, 21), "3m": (0, 63), "1y": (0, 252)}.items():
        r[n] = after(t, i, a, b); r[n + "_vs_spy"] = r[n] - after("SPY", i, a, b)
    return pd.DataFrame(r)


def quarterly(e):
    """One row a results release: the attachment that announces the quarter; warnings and corrections in between are left out."""
    x = e.copy(); h = x.text.str[:2500]; x["ok"] = h.str.contains(r"(?i)quarter|three months|fiscal year|full.year") & h.str.contains(r"(?i)results|earnings|net income|revenue|sales|profit") & (x.n > 3000) & ~x.text.str[:300].str.contains(r"(?i)slide|presentation materials|supplement(?:al)? (?:information|data|financial)|non-gaap reconciliation|restate")
    x = x[x.ok].sort_values(["ticker", "filed", "type"]).drop_duplicates("accession"); keep = []
    for t, g in x.groupby("ticker"):
        last = None
        for i, f in zip(g.index, pd.to_datetime(g.filed)):
            if last is None or (f - last).days > 45: keep.append(i); last = f
    return x.loc[keep]


if __name__ == "__main__":
    d, e = releases(); e = e.reset_index(drop=True); q = quarterly(e); out = []
    for t, g in q.groupby("ticker"):
        g = g.sort_values("filed"); r = returns(t, g.filed.tolist()); r.insert(0, "filed", g.filed.values); r.insert(0, "ticker", t); out.append(r)
    m = pd.concat(out).round(1); m = m[m.jump.notna()]; m.to_csv(os.path.join(ROOT, "data", "labels", "report_returns.csv"), index=False)
    print(len(m), "reports"); print(m.groupby("ticker").agg(n=("filed", "size"), first=("filed", "min"), last=("filed", "max"), typical_jump=("jump_vs_spy", lambda s: round(s.abs().median(), 1)), up=("jump_vs_spy", lambda s: round(100 * (s > 0).mean()))).to_string())
