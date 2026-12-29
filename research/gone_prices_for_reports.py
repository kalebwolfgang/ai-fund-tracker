"""Prices for the tech companies Yahoo no longer has (bought, failed, renamed), out of the 17-year lab (the SEC's failed-delivery files, dividends included).   python gone_prices_for_reports.py  -> data/long/reports/prices_gone.csv.xz
Good to about a day: between two of its prices the lab stands still, so the first day's jump of these companies can be a day late. The year after is fine. When a company is bought, its line ends; a year that is not over by then counts as missing."""
from lab import *
from lab import _col
t = pd.read_csv(os.path.join(HERE, "..", "data", "labels", "tech.csv"), dtype=str); D_ = os.path.join(HERE, "..", "data", "long", "reports", ""); have = set(pd.read_csv(D_ + "prices.csv.xz").ticker) | (set(pd.read_csv(D_ + "prices_tech.csv.xz").ticker) if os.path.exists(D_ + "prices_tech.csv.xz") else set()); R_ = returns(); out = []
have |= set(pd.read_csv(D_ + "prices_more.csv.xz").ticker) if os.path.exists(D_ + "prices_more.csv.xz") else set()
for r in t.itertuples():
    if r.ticker in have or r.ticker in ("FB", "GOOG", "AVGO_1730168", "AVGO_1441634"): continue
    for c in r.ciks.split():
        js = _col.get(c.zfill(10), _col.get(c, []))
        if not js: continue
        j = max(js, key=lambda j: np.isfinite(PRICE[:, j]).sum()); ok = np.isfinite(PRICE[:, j]); w = np.cumprod(1 + np.nan_to_num(R_[:, j])); out.append(pd.DataFrame({"day": np.array(DATES)[ok], "ticker": r.ticker, "whole": (100 * w[ok] / w[ok][0]).round(4)}))
p = pd.concat(out); p.to_csv(D_ + "prices_gone.csv.xz", index=False); print(p.ticker.nunique(), "companies"); print(p.groupby("ticker").day.agg(["min", "max"]).loc[[k for k in ("EMC", "VMW", "YHOO", "ATVI", "BRCM") if k in set(p.ticker)]])
