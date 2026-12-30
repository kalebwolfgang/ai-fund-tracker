"""Sales, growth and the company's own forecast out of old results releases (2003 to 2012), with the reader of tech_numbers.py; no SEC numbers exist for most of these years, so sales come from the text.      python old_reports.py FILE.csv.xz OUT.csv.gz"""
import sys; A_ = sys.argv[1:]; sys.argv = [sys.argv[0]]
from tech_numbers import *
T_ = pd.read_csv(A_[0], dtype={"filed": str}); T_["text"] = T_.text.fillna(""); out = []; bad = 0
for tk, g in T_.groupby("ticker"):
    past, last, prev, rows = [], np.nan, None, []
    for f, h in g.sort_values("filed").groupby("filed"):
        x = max(h.text, key=len); k = x[:1800]
        if len(x) < 4000 or not re.search(HEAD, k) or not re.search(r"(?i)quarter|three months|fiscal year|full year", k) or not re.search(r"(?i)per (?:diluted )?share|net (?:income|loss)|earnings", x): continue
        if prev is not None and (pd.Timestamp(f) - pd.Timestamp(prev)).days < 45: continue
        try: now = quarter_sales(x, past)
        except Exception: now = np.nan
        if past and past[-1] == past[-1] and now == now and not .45 < now / past[-1] < 2.2: now = np.nan; bad += 1
        prev = f; past.append(now)
        try: p = forecast("", x, past, last)
        except Exception: p = np.nan
        last = p if p == p else last; rows.append(dict(ticker=tk, filed=f, revenue=now, promise=p))
    c = pd.DataFrame(rows)
    if len(c) < 4: continue
    d = pd.to_datetime(c.filed); yr = [next((c.revenue[j] for j in range(i) if 330 <= (d[i] - d[j]).days <= 400), np.nan) for i in range(len(c))]; nx = [next((c.revenue[j] for j in range(i) if 240 <= (d[i] - d[j]).days <= 310), np.nan) for i in range(len(c))]; gap = (d - d.shift(1)).dt.days
    c["growth"] = 100 * (c.revenue / np.array(yr) - 1); c["promised_growth"] = 100 * (c.promise / np.array(nx) - 1)
    if c.promise.notna().sum() < 6: c["promise"] = c["promised_growth"] = np.nan
    c["beat"] = (100 * (c.revenue / c.promise.shift(1) - 1)).where(gap.between(60, 125)); out.append(c)
o = pd.concat(out); o.to_csv(A_[1], index=False); print("companies", o.ticker.nunique(), "reports", len(o), "with sales", o.revenue.notna().sum(), "growth", o.growth.notna().sum(), "forecast", o.promise.notna().sum(), "beat", o.beat.notna().sum(), "thrown out as odd", bad); print(o.groupby(o.filed.str[:4])[["revenue", "growth", "promise", "beat"]].count().to_string())
