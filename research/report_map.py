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
P = pd.read_csv(D + "prices.csv.xz").pivot(index="day", columns="ticker", values="whole"); DAYS = P.index.values


def releases():
    d = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted(glob.glob(D + "text_*.csv.xz"))]).drop_duplicates(["accession", "filename"])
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


def returns(t, filed):
    i = reaction(t, filed); r = {"first_close": [DAYS[k] if k < len(DAYS) else "" for k in i]}
    for n, (a, b) in {"year_before": (-253, -1), "3m_before": (-64, -1), "jump": (-1, 0), "1m": (0, 21), "3m": (0, 63), "1y": (0, 252)}.items():
        r[n] = after(t, i, a, b); r[n + "_vs_spy"] = r[n] - after("SPY", i, a, b)
    return pd.DataFrame(r)
