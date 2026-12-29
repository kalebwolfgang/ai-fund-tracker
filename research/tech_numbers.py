"""The three report numbers for the REST of the tech list, no words (Kaleb, Dec 29, 2026, 3:09pm).      python tech_numbers.py read [TICKER ...] | test       -> data/labels/report_numbers/*.csv, tech_numbers_test.csv
145 tech companies were unread; National Semiconductor has no texts here and is left out, 144 to go. Only numbers: sales and growth (the company's own figures at the SEC, else the release) and its own sales forecast for the next quarter (read from the release).
WHAT COUNTS, SAVED BEFORE ANY NUMBER WAS READ OR TESTED. Kaleb's recipe exactly as it is (kaleb_recipe.py: trend, news, funds, report mix; 10 of the 100 biggest tech companies of the day), only with report numbers for more companies:
  1 with ALL companies' numbers: score above 3.7 and in both halves at least as high as with the first 96 (2.5 and 2.4) = more reading helped
  2 with ONLY the new companies' numbers (the first 96 count as unread): score above the 2.9 of no reports, and in both halves not lower = the report part also works on companies it was not found on. This is the fair test.
  3 LUCK for 2: the new companies' numbers handed to each other, 100 times: the real ones must beat 95.
  The clean way as before: reports only decide WHICH read company gets a read company's place. The three numbers count equally, unknown = left out. Known from the day after the first close with the report in it, for 84 trading days. All results are told, good or bad.
READER. A sales forecast = an amount or range next to revenue / sales in a sentence that looks ahead, of the size of ONE quarter (0.6 to 1.6 times this quarter), not the year, not the forecast given last time. Or a percentage against this quarter or a year ago. A company with fewer than 8 forecasts has none. Checked by eye for every company with odd beats."""
import sys
MODE = sys.argv[1] if __name__ == "__main__" else ""
from tech_cards import *
OUT = ROOT + "/data/labels/report_numbers/"; os.makedirs(OUT, exist_ok=True)
AM = r"\$ ?(\d[\d,.]*\d|\d) ?(billion|million|B\b|M\b|bn\b|mm\b)?"; LOOK = r"(?i)outlook|guidance|expect|anticipat|forecast|estimat|project|target|in the range|to be between|will be|looking (?:ahead|forward)|currently see|goal"; YEAR = r"(?i)full[- ]?(?:fiscal )?year|fiscal year 20|fiscal 20\d\d (?:revenue|net|sales|to)|for (?:the )?(?:fiscal |calendar )?(?:year )?20\d\d\b|annual|for the year|fiscal year(?! 20\d\d (?:first|second|third|fourth))|twelve months|FY ?20?\d\d(?! ?Q)"
QTR = r"(?i)(?:first|second|third|fourth|next|current|march|june|september|december|coming|january|april|july|october|november|february|may|august)[- ](?:fiscal )?(?:20\d\d )?quarter|Q[1-4]|[1-4]Q|quarter (?:of|ending|ended)|three months ending"; OLD_ = r"(?i)previous|prior|compared (?:to|with)|versus|exceed|above (?:the|our)|within (?:the|our)|met |midpoint of (?:our|the)|high[- ]end|low[- ]end|was (?:between|in)|our guidance of|guidance range of|issued on|provided (?:on|in)"
EXTRA = {}          # special ways of one company: {ticker: function(text, past)}; filled below after reading


def forecast(ticker, x, past, last):
    """Sales it expects for the next quarter, in billions. past = quarters so far (this one last); last = what it said the time before."""
    if ticker in EXTRA:
        v = EXTRA[ticker](x, past)
        if v is not None: return v
    now = past[-1]
    if not now == now or not now > 0: return np.nan
    x = re.sub(r"\s+", " ", x.replace("|", " ")); best = []
    for m in re.finditer(r"(?i)\b(?:net )?(?:revenues?|sales)\b", x):
        back, fwd = x[max(0, m.start() - 330):m.start()], x[m.end():m.end() + 190]; k = re.search(AM + r"(?:,? ?(?:to|and|-|–|—|through) ?(?:approximately |about )?\$? ?(\d[\d,.]*\d|\d) ?(billion|million|B\b|M\b|bn\b|mm\b|percent|%)?)?(?:,? ?(?:plus or minus|\+ ?/ ?-|±|\+ or -))?", fwd)
        if not k: continue
        if re.search(r"(?i)\b(?:earnings|EPS|margin|expenses?|income|EBITDA|tax|cash)\b", fwd[:k.start()]): continue
        near = back[-330:] + m[0] + fwd[:k.end() + 60]; look = re.search(LOOK, back[-230:] + m[0] + fwd[:k.start()])
        if not look: continue
        unit = (k[2] or k[4] or "").lower(); a, b = num(k[1]), num(k[3]) if k[3] else np.nan; sc = 1 if unit[:1] == "b" else .001; a_ = a * (1 if (k[2] or "").lower()[:1] == "b" else sc); 
        if (k[4] or "") in ("percent", "%"): b = np.nan
        v = (a_ + b * sc) / 2 if b == b and .7 < b * sc / max(a_, 1e-9) < 1.5 else a_
        if not .6 < v / now < 1.6: continue
        if abs(v / now - 1) < .0006 and b != b: continue          # that is this quarter's own number
        if last == last and abs(v / last - 1) < .002: continue          # last time's forecast told again
        s = 0; s += 3 if b == b else 0; s += 2 if re.search(QTR, near[-420:]) else 0; s -= 4 if re.search(YEAR, back[-90:] + m[0] + fwd[:k.start()]) and not re.search(QTR, back[-90:] + m[0] + fwd[:k.start()]) else 0; s -= 3 if re.search(OLD_, back[-60:] + m[0] + fwd[:k.start()]) else 0; s += 1 if m.start() > len(x) * .03 else 0; s -= 3 if re.search(r"(?i)\b(?:was|were|totaled|increased|decreased|grew|declined|reported)\b", fwd[:k.start()]) else 0; s += 1 if re.search(r"(?i)outlook|guidance", back) else 0; best.append((s, -m.start(), v))
    best = [z for z in best if z[0] >= 2]
    if best: return max(best)[2]
    for m in re.finditer(r"(?i)\b(?:net )?(?:revenues?|sales)\b[^.$]{0,110}?(?:(up|increase|grow\w*|down|decrease|decline)[^.$%]{0,40})?(-?\d+(?:\.\d+)?) ?(?:%|percent)?(?: ?(?:to|and|-|–) ?(-?\d+(?:\.\d+)?))? ?(?:%|percent)[^.]{0,80}", x):
        z = x[max(0, m.start() - 160):m.end()]
        if not re.search(LOOK, x[max(0, m.start() - 160):m.start(2)]) or re.search(YEAR, x[max(0, m.start() - 90):m.end()]) or not re.search(QTR + "|(?i)sequential".replace("(?i)", ""), z): continue
        g = (float(m[2]) + float(m[3] or m[2])) / 2 * (-1 if re.match(r"(?i)down|decr|decl", m[1] or "") else 1)
        if re.search(r"(?i)sequential|(?:from|over|compared (?:to|with)) the (?:\w+ )?(?:quarter|prior quarter|previous)", z): v = now * (1 + g / 100)
        elif re.search(r"(?i)year[- ]over[- ]year|from (?:a|the) (?:same|year)|prior[- ]year|year[- ]ago|last year|compared (?:to|with)", z) and len(past) >= 4 and past[-4] == past[-4]: v = past[-4] * (1 + g / 100)
        else: continue
        if .6 < v / now < 1.6: return v
    return np.nan


HEAD = r"(?i)\b(?:reports?|announces?|delivers?|posts?|achieves?|results|releases?|reported)\b"
def quarters(ticker):
    """The first results release of every quarter: {day: (text, quarter's sales, a year ago)}."""
    t, s = results(ticker), sec(ticker); out = {}; used = set(); ends = sorted(s); prev = None
    for f in sorted(t):
        x = t[f]; h = x[:1800]
        if len(x) < 5000 or not re.search(HEAD, h) or not re.search(r"(?i)quarter|three months|fiscal year|full year", h) or not re.search(r"(?i)per (?:diluted )?share|net (?:income|loss)|earnings|operating (?:income|loss)", x) or not re.search(r"(?i)three months ended|quarter ended|quarters ended|months ended|thirteen weeks|13 weeks|fiscal quarter|Three Months", x): continue
        e = [q for q in ends if 8 <= (pd.Timestamp(f) - q).days <= 95]; k = max(e) if e else None
        if k is not None and k in used or prev is not None and (pd.Timestamp(f) - pd.Timestamp(prev)).days < 45: continue
        used.add(k) if k is not None else None; prev = f; out[f] = (x, *(s[k] if k is not None else (np.nan, np.nan)))
    return out


def read(ticker):
    rows, past, last = [], [], np.nan
    for f, (x, a, b) in quarters(ticker).items():
        tx = money(x); now = a / 1e9 if a == a and a > 0 else tx; past.append(now); p = forecast(ticker, x, past, last); last = p if p == p else last; rows.append(dict(filed=f, revenue=now, growth=100 * (a / b - 1) if a == a and b and b > 0 else np.nan, promise=p))
    c = pd.DataFrame(rows)
    if not len(c): return c
    d = pd.to_datetime(c.filed)
    for i in c.index[c.growth.isna()]:
        z = [j for j in c.index if 330 <= (d[i] - d[j]).days <= 400]
        if z and c.revenue[z[0]] > 0: c.loc[i, "growth"] = 100 * (c.revenue[i] / c.revenue[z[0]] - 1)
    gap = (d - d.shift(1)).dt.days
    if c.promise.notna().sum() < 8: c["promise"] = np.nan
    c["beat"] = (100 * (c.revenue / c.promise.shift(1) - 1)).where(gap.between(60, 125)); c["promised_growth"] = 100 * (c.promise / c.revenue.shift(3) - 1); r = returns(ticker, c.filed.tolist()); c["first_close"] = r.first_close.values
    if ticker not in P or P[ticker].isna().all(): c["first_close"] = [DAYS[min(np.searchsorted(DAYS, f, side="right"), len(DAYS) - 1)] for f in c.filed]          # no prices here: the close of the day after
    return c


def rest_():
    t = pd.read_csv(ROOT + "/data/labels/tech.csv", dtype=str); b = set(pd.read_csv(ROOT + "/data/labels/tech_buckets.csv").ticker) | {"FB", "AVGO_1730168", "AVGO_1441634", "GOOG", "NSM"}; return [k for k in t.ticker if k not in b]


if MODE == "read":
    for t in sys.argv[2:] or rest_():
        c = read(t)
        if not len(c): print(t, "NOTHING"); continue
        c.round(4).to_csv(OUT + t + ".csv", index=False); b = c.beat.dropna(); g = c.growth; print(f"{t:6} {len(c):3} reports {c.filed.iloc[0][:7]} to {c.filed.iloc[-1][:7]} | forecasts {c.promise.notna().sum():3} | beat usual {b.median():+5.1f}, spread {b.std():5.1f}, odd {(b.sub(b.median()).abs() > 12).sum():2} | growth missing {g.isna().sum():2}, odd {(g.abs() > 100).sum():2} | sales {c.revenue.min():.3f} to {c.revenue.max():.3f}", flush=True)
