"""The sales a company outside tech expects, read out of its results release by a script (Dec 29, 2026).      python other_forecast.py look      tries it on the big companies whose texts are already here
Outside tech most give the FULL YEAR, not the next quarter: "2024 revenue of $42.4 to $43.6 billion", or growth: "net sales to increase 4 to 6 percent". Two readings: year_amount (billions) and year_growth (per cent)."""
import glob, re, sys
import numpy as np, pandas as pd
LOOK = r"(?i)outlook|guidance|expect|anticipat|forecast|estimat|project|target|reaffirm|raises?|raising|narrow|updat"; YR = r"(?i)full[- ]?(?:fiscal[- ]?)?year|fiscal (?:year )?(?:20)?\d\d|for (?:the )?(?:fiscal |calendar )?(?:year )?20\d\d|20\d\d (?:revenue|net sales|sales|guidance|outlook|financial|full)|annual|for the year|FY ?(?:20)?\d\d|twelve months|\b(?:in|to|the|its|our) 20\d\d\b"
WORDS = {"low-single": 2, "mid-single": 5, "high-single": 8, "low-double": 11, "double-digit": 11, "mid-double": 15, "low-teens": 12, "mid-teens": 15, "high-teens": 18, "low-twent": 22, "mid-twent": 25}
NO = r"(?i)\b(?:was|were|totaled|increased|decreased|grew|declined|reported|rose|fell|compared)\b"; W = r"(?i)\b(?:total |net |organic |reported |comparable |operational |worldwide |consolidated |adjusted |core )*(?:revenues?|sales)\b"
def f(x): return float(x.replace(",", ""))
def read(x):
    x = re.sub(r"\s+", " ", x.replace("|", " ")); A, G = [], []
    for m in re.finditer(W, x):
        b, w = x[max(0, m.start() - 260):m.start()], x[m.end():m.end() + 170]
        if not re.search(LOOK, b[-200:] + m[0] + w[:60]) or not re.search(YR, b[-200:] + m[0] + w[:90]): continue
        s = (2 if re.search(r"(?i)outlook|guidance|expects?|anticipates?", b[-120:]) else 0) + (1 if re.search(YR, b[-80:] + w[:50]) else 0) - (2 if re.search(r"(?i)segment|organic|comparable|same[- ]store|product|service", m[0] + b[-22:]) else 0) - (2 if re.search(r"(?i)quarter", b[-60:] + w[:60]) else 0)
        k = re.search(r"\$ ?(\d[\d,.]*\d|\d) ?(billion|million|B\b|M\b)?(?: ?(?:to|and|-|–|—) ?(?:approximately )?\$? ?(\d[\d,.]*\d|\d) ?(billion|million|B\b|M\b)?)?", w)
        if k and not re.search(NO, w[:k.start()]) and not re.search(r"(?i)margin|earnings|income|cash|EPS|tax", w[:k.start()]):
            u = (k[2] or k[4] or "").lower()[:1]
            if u in ("b", "m"): v = [f(k[1])] + ([f(k[3])] if k[3] else []); v = np.mean(v) if len(v) == 1 or .7 < v[1] / max(v[0], 1e-9) < 1.5 else v[0]; A.append((s + (2 if k[3] else 0), -m.start(), v * (1 if u == "b" else .001)))
        g = re.search(r"(?:(increase|grow\w*|up|decline|decrease|down|low|mid|high)\b[^.%$]{0,50}?)?(-?\d{1,2}(?:\.\d+)?) ?(?:%|percent)?(?: ?(?:to|and|-|–|—) ?(-?\d{1,2}(?:\.\d+)?))? ?(?:%|percent)", w)
        q = re.search(r"(?i)\b(low|mid|high)(?:er|dle)?(?: ?(?:to|-) ?(low|mid|high))?[- ](single|double|teens|twent)|\b(double)[- ]digit", w[:110])
        if q and not re.search(NO, w[:q.start()]) and not re.search(r"(?i)margin|earnings|income|cash|EPS|tax", w[:q.start()]) and not (g and g.start() < q.start()):
            v = np.mean([WORDS.get(f"{z.lower()}-{q[3].lower()}", np.nan) for z in (q[1], q[2]) if z]) if q[3] else 11.; g2 = re.search(r"(?i)declin|decreas|\bdown", w[:q.start()] + w[q.end():q.end() + 25]); G.append((s, -m.start(), v * (-1 if g2 else 1))) if v == v else None
        if g and not re.search(NO, w[:g.start()]) and not re.search(r"(?i)margin|earnings|income|cash|EPS|tax|\$", w[:g.start()]) and (g[1] or re.search(r"(?i)growth|increase", w[:60] + b[-30:])): G.append((s + (1 if g[3] else 0), -m.start(), (f(g[2]) + f(g[3] or g[2])) / 2 * (-1 if re.match(r"(?i)decl|decr|down", g[1] or "") else 1)))
    return (max(A)[2] if A and max(A)[0] >= 2 else np.nan), (max(G)[2] if G and max(G)[0] >= 2 else np.nan)
if __name__ == "__main__" and sys.argv[1:] == ["look"]:
    d = pd.concat([pd.read_csv(p) for p in sorted(glob.glob("../data/long/reports/text_2*.csv.xz"))]); d = d[d.type.astype(str).str.upper().str.startswith("EX-99") & (d.filed >= "2011")]; tech = set(pd.read_csv("../data/labels/tech.csv").ticker); d = d[~d.ticker.isin(tech)].sort_values(["ticker", "filed", "type"]).drop_duplicates("accession"); d = d[d.text.str.len() > 5000]; z = [read(t) for t in d.text]; d["amount"], d["growth"] = [a for a, b in z], [b for a, b in z]; g = d.groupby("ticker").agg(releases=("text", "size"), amount=("amount", lambda s: int(s.notna().sum())), growth=("growth", lambda s: int(s.notna().sum())), either=("amount", lambda s: int((s.notna() | d.loc[s.index, "growth"].notna()).sum()))); print(len(d), "releases of", d.ticker.nunique(), "companies; with a full-year forecast", int((d.amount.notna() | d.growth.notna()).sum())); print(g.T.to_string())
    for t in ("LLY", "UNH", "JNJ", "HD", "WMT", "ABBV", "PG"): q = d[(d.ticker == t) & (d.filed >= "2023")]; print(t, [(a, None if b != b else round(b, 1), None if c != c else c) for a, b, c in zip(q.filed, q.amount, q.growth)][:9])
