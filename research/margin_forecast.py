"""The gross margin a tech company expects for the next quarter, read out of its release by a script (Dec 29, 2026).      python margin_forecast.py       saves ../data/labels/margin_forecasts.csv (ticker, filed, margin)"""
import sys; sys.argv = ["x"]; from tech_numbers import *
P1 = r"(?i)gross (?:profit )?margins?(?: percentage| rate)?[^%$]{0,110}?\(?(\d\d(?:\.\d+)?) ?(?:%|percent)?(?: ?(?:to|and|-|–|—) ?(\d\d(?:\.\d+)?))? ?(?:%|percent)"
def margin(x):
    x = re.sub(r"\s+", " ", x.replace("|", " ")); best = []
    for m in re.finditer(P1, x):
        b, f = x[max(0, m.start() - 420):m.start()], m[0]
        if not re.search(LOOK, b[-420:] + f) or not re.search(QTR + r"|F?Q[1-4]", b): continue
        s = (2 if re.search(r"(?i)outlook|guidance", b) else 0) + (2 if re.search(r"(?i)expect|to be|approximately|plus or minus|±", b[-90:] + f + x[m.end():m.end() + 25]) else 0) - (3 if re.search(r"(?i)\b(?:was|were|compared|increased|decreased|improved)\b", f + b[-50:]) else 0) - (2 if re.search(YEAR, b[-90:]) and not re.search(QTR, b[-90:]) else 0); v = (float(m[1]) + float(m[2] or m[1])) / 2
        if 10 <= v <= 95: best.append((s, -m.start(), v))
    return max(best)[2] if best and max(best)[0] >= 3 else np.nan
if __name__ == "__main__" or True:
    out = []
    for t in sorted(set(pd.read_csv(ROOT + "/data/labels/tech.csv").ticker)):
        try: q = quarters(t)
        except Exception: continue
        for d, v in q.items():
            g = margin(v[0]); out.append((t, d, g)) if g == g else None
    o = pd.DataFrame(out, columns=["ticker", "filed", "margin"]); o.to_csv(ROOT + "/data/labels/margin_forecasts.csv", index=False); print(len(o), "forecasts,", o.ticker.nunique(), "companies"); o["step"] = o.groupby("ticker").margin.diff(); print("jumps of 5 or more:", (o.step >= 5).sum(), "of 10 or more:", (o.step >= 10).sum()); print(o[o.ticker == "MU"].tail(9).to_string(index=False)); print(o[o.step >= 5].sample(25, random_state=1).to_string(index=False)); print(o[o.ticker.isin(["NVDA"])].tail(16).to_string(index=False))
