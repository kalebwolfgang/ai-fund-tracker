"""The three report numbers for the REST of the tech list, no words (Kaleb, Dec 29, 2026, 3:09pm).      python tech_numbers.py read [TICKER ...] | test       -> data/labels/report_numbers/*.csv, tech_numbers_test.csv
145 tech companies were unread; National Semiconductor has no texts here and is left out, 144 to go. Only numbers: sales and growth (the company's own figures at the SEC, else the release) and its own sales forecast for the next quarter (read from the release).
WHAT COUNTS, SAVED BEFORE ANY NUMBER WAS READ OR TESTED. Kaleb's recipe exactly as it is (kaleb_recipe.py: trend, news, funds, report mix; 10 of the 100 biggest tech companies of the day), only with report numbers for more companies:
  1 with ALL companies' numbers: score above 3.7 and in both halves at least as high as with the first 96 (2.5 and 2.4) = more reading helped
  2 with ONLY the new companies' numbers (the first 96 count as unread): score above the 2.9 of no reports, and in both halves not lower = the report part also works on companies it was not found on. This is the fair test.
  3 LUCK for 2: the new companies' numbers handed to each other, 100 times: the real ones must beat 95.
  The clean way as before: reports only decide WHICH read company gets a read company's place. The three numbers count equally, unknown = left out. Known from the day after the first close with the report in it, for 84 trading days. All results are told, good or bad.
READER. A sales forecast = an amount or range next to revenue / sales in a sentence that looks ahead, of the size of ONE quarter (0.6 to 1.6 times this quarter), not the year, not the forecast given last time. Or a percentage against this quarter or a year ago. A company with fewer than 8 forecasts has none. Checked by eye for every company with odd beats."""
import sys
MODE = sys.argv[1] if __name__ == "__main__" and len(sys.argv) > 1 else ""
from tech_cards import *
def num(q):
    """'1,234.5' -> 1234.5; a misprint such as 1.009.3 counts as unknown."""
    try: return float(str(q).replace(",", "").rstrip("."))
    except ValueError: return float("nan")


OUT = ROOT + "/data/labels/report_numbers/"; os.makedirs(OUT, exist_ok=True)
AM = r"\$ ?(\d[\d,.]*\d|\d) ?(billion|million|B\b|M\b|bn\b|mm\b)?"; LOOK = r"(?i)outlook|guidance|expect|anticipat|forecast|estimat|project|target|in the range|to be between|will be|looking (?:ahead|forward)|currently see|goal"; YEAR = r"(?i)full[- ]?(?:fiscal )?year|fiscal year 20|fiscal 20\d\d (?:revenue|net|sales|to)|for (?:the )?(?:fiscal |calendar )?(?:year )?20\d\d\b|annual|for the year|fiscal year(?! 20\d\d (?:first|second|third|fourth))|twelve months|FY ?20?\d\d(?! ?Q)"
QTR = r"(?i)(?:first|second|third|fourth|next|current|march|june|september|december|coming|january|april|july|october|november|february|may|august)[- ](?:fiscal )?(?:20\d\d )?quarter|Q[1-4]|[1-4]Q|quarter (?:of|ending|ended)|three months ending"; OLD_ = r"(?i)previous|prior|compared (?:to|with)|versus|exceed|above (?:the|our)|within (?:the|our)|met |midpoint of (?:our|the)|high[- ]end|low[- ]end|was (?:between|in)|our guidance of|guidance range of|issued on|provided (?:on|in)"
EXTRA = {"AVT": lambda x, past: avnet(x), "QCOM": lambda x, past: qualcomm(x), "MSI": lambda x, past: motorola(x, past)}           # special ways of one company: {ticker: function(text, past)}; filled below after reading


def avnet(x):
    """Avnet gives its two halves (EM and TS), and only sometimes the whole."""
    x = re.sub(r"\s+", " ", x); g = lambda p: (lambda m: (num(m[1]) + num(m[2])) / 2 if m else np.nan)(re.search(p + r"[^$]{0,60}\$ ?([\d.]+) billion (?:to|and|-) \$ ?([\d.]+) billion", x)); t = g(r"(?i)(?:Avnet|consolidated|total|enterprise) (?:consolidated )?sales are"); e, s_ = g(r"EM sales are"), g(r"TS sales are"); return t if t == t else e + s_ if e == e and s_ == s_ else None


def qualcomm(x):
    """Its table shows the old quarter first and then the range it expects."""
    m = re.search(r"Estimates ?(?:\(?\d\)?)* ?Revenues? (?:\$ ?[\d.]+ ?B )?\$ ?([\d.]+) ?B? ?(?:-|–|to) ?\$ ?([\d.]+) ?B", re.sub(r"\s+", " ", x.replace("|", " "))); return (num(m[1]) + num(m[2])) / 2 if m else None


def motorola(x, past):
    """It only gives growth against the same quarter a year ago."""
    m = re.search(r"(?i)(?:first|second|third|fourth)[- ]quarter 20\d\d[^.]{0,140}?(?:revenue|sales)[^.]{0,60}?(growth|increase|up|decline|decrease|down)[^.\d]{0,40}(\d+(?:\.\d+)?)(?: ?(?:to|-|–|and) ?(\d+(?:\.\d+)?))? ?(?:percent|%)", re.sub(r"\s+", " ", x)); return past[-4] * (1 + (float(m[2]) + float(m[3] or m[2])) / 200 * (-1 if re.match("(?i)decl|decr|down", m[1]) else 1)) if m and len(past) >= 4 and past[-4] == past[-4] else None


def forecast(ticker, x, past, last):
    """Sales it expects for the next quarter, in billions. past = quarters so far (this one last); last = what it said the time before."""
    if ticker in EXTRA:
        v = EXTRA[ticker](x, past)
        if v is not None: return v
    now = past[-1]
    if not now == now or not now > 0: return np.nan
    x = re.sub(r"\s+", " ", x.replace("|", " ")); best = []
    for m in re.finditer(r"(?i)\b(?:net )?(?:revenues?|sales)\b", x):
        back, fwd = x[max(0, m.start() - 330):m.start()], x[m.end():m.end() + 190]; k = re.search(AM + r"(?:(?:,? ?(?:to|and|-|–|—|through) ?(?:approximately |about )?\$? ?| ?\$ ?)(\d[\d,.]*\d|\d) ?(billion|million|B\b|M\b|bn\b|mm\b|percent|%)?)?(?:,? ?(?:plus or minus|\+ ?/ ?-|±|\+ or -))?", fwd)
        if not k: continue
        if not k[3] and re.search(r"(?:plus or minus|\+ ?/ ?-|±|\+ or -)\s*$", k[0]) or not k[3] and re.search(r"(?i)(?:guidance|outlook|target) (?:is |of |for )|(?:is|are) expected to be|we expect", fwd[:k.start()]): k = [k[0], k[1], k[2], k[1], k[2]]; st = fwd.index(k[0]); en = st + len(k[0])
        else: st, en = k.start(), k.end(); k = [k[i] for i in range(5)]
        if re.search(r"(?i)\b(?:earnings|EPS|margin|expenses?|income|EBITDA|tax|cash)\b", fwd[:st]): continue
        apart = bool(k[3]) and k[0].count("$") == 2 and not re.search(r"\b(?:to|and|through)\b|[-–—]", k[0])          # FIXED Dec 30, 2026: two amounts next to each other, as in a table, are only a range when they go up and neither is this quarter's own number (AMD, NetApp, Cadence, fall 2026)
        three = re.match(r" ?\$ ?(\d[\d,.]*\d)", fwd[en:]) if apart else None
        near = back[-330:] + m[0] + fwd[:en + 60]; look = re.search(LOOK, back[-230:] + m[0] + fwd[:st])
        if not look: continue
        unit = (k[2] or k[4] or ("b" if re.search(r"(?i)in billions|\$B\b", back[-120:] + fwd[:st]) else "")).lower(); a, b = num(k[1]), num(k[3]) if k[3] else np.nan; sc = 1 if unit[:1] == "b" else .001; a_ = a * (1 if (k[2] or "").lower()[:1] == "b" else sc); 
        if (k[4] or "") in ("percent", "%"): b = np.nan
        if apart:
            b1, c1 = b * sc, num(three[1]) * sc if three else np.nan
            if a_ < b1 < c1 and abs((c1 - b1) / (b1 - a_) - 1) < .05: b = c1 / sc          # low, middle, high (NXP)
            elif not a_ > 0: continue
            elif abs(b1 / a_ - 1) < .0006 or a_ < b1 and re.search(r"(?i)low (?:mid\w* )?high[^$]*$", back[-60:]): pass          # the same number twice (with and without some items), or columns called low and high
            elif min(abs(a_ / now - 1), abs(b1 / now - 1)) < .0006: continue
            elif not a_ < b1:
                if not re.search(r"(?:Q[1-4] 20\d\d|[a-z]+ quarter 20\d\d) *$", back): continue
                b = a_ / sc          # "Q1 2016 Net Revenues $1,260 $800": with and without some items (Activision)
        v = (a_ + b * sc) / 2 if b == b and .7 < b * sc / max(a_, 1e-9) < 1.5 else a_
        if not .6 < v / now < 1.6: continue
        if abs(v / now - 1) < .0006 and b != b: continue          # that is this quarter's own number
        if b != b and (abs(v / now - 1) < .02 or not re.search(LOOK, back[-75:] + m[0] + fwd[:st])): continue          # a single amount must be a forecast in so many words
        s = 0; w3 = back[-26:].lower(); s += 4 if re.search(r"total\s*(?:gaap |net )?$", w3) else 1 if re.search(r"total|consolidated|enterprise|company", w3) else 0; s -= 2 if last == last and abs(v / last - 1) < .002 and re.search(OLD_, near) else 0; s -= 6 if re.search(r"subscription|recurring|dayforce|strategic|asc 605|non-gaap\s*$|product|licen[sc]e|services?|segment|cloud|software|components|solutions|hardware|maintenance|support|royalt\w*|international|wireless|core|float\w*|\bEM|\bTS|devices|systems|materials|excluding float", w3) and not re.search(r"total|consolidated", w3) else 0; s += 3 if b == b else 0; s += 2 if re.search(QTR, near[-420:]) else 0; s -= 4 if re.search(YEAR, back[-90:] + m[0] + fwd[:st]) and not re.search(QTR, back[-90:] + m[0] + fwd[:st]) else 0; s -= 3 if re.search(OLD_, back[-60:] + m[0] + fwd[:st]) else 0; s += 1 if m.start() > len(x) * .03 else 0; s -= 3 if re.search(r"(?i)\b(?:was|were|totaled|increased|decreased|grew|declined|reported)\b", fwd[:st]) else 0; s += 1 if re.search(r"(?i)outlook|guidance", back) else 0; best.append((s, -m.start(), v))
    best = [z for z in best if z[0] >= 2]
    if best and max(best)[0] > 3: return max(best)[2]
    for m in re.finditer(r"(?i)\b(?:net )?(?:revenues?|sales)\b[^.$]{0,110}?(?:(up|increase|grow\w*|down|decrease|decline)[^.$%]{0,40})?(-?\d+(?:\.\d+)?) ?(?:%|percent)?(?: ?(?:to|and|-|–) ?(-?\d+(?:\.\d+)?))? ?(?:%|percent)[^.]{0,80}", x):
        z = x[max(0, m.start() - 160):m.end()]
        if not re.search(LOOK, x[max(0, m.start() - 160):m.start(2)]) or re.search(YEAR, x[max(0, m.start() - 90):m.end()]) or not re.search(QTR + "|(?i)sequential".replace("(?i)", ""), z): continue
        g = (float(m[2]) + float(m[3] or m[2])) / 2 * (-1 if re.match(r"(?i)down|decr|decl", m[1] or "") else 1)
        if re.search(r"(?i)sequential|(?:from|over|compared (?:to|with)) the (?:\w+ )?(?:quarter|prior quarter|previous)", z): v = now * (1 + g / 100)
        elif re.search(r"(?i)year[- ]over[- ]year|from (?:a|the) (?:same|year)|prior[- ]year|year[- ]ago|last year|compared (?:to|with)", z) and len(past) >= 4 and past[-4] == past[-4]: v = past[-4] * (1 + g / 100)
        else: continue
        if .6 < v / now < 1.6: return v
    return max(best)[2] if best else np.nan


HEAD = r"(?i)\b(?:reports?|announces?|delivers?|posts?|achieves?|results|releases?|reported)\b"
def whole(x):
    """The full report of a quarter. In other words than most (Micron "4th Qtr.", Pure Storage "Third Quarter of Fiscal", added Dec 30, 2026) only when it is long and no early hint of the numbers."""
    return re.search(r"(?i)three months ended|quarter ended|quarters ended|months ended|thirteen weeks|13 weeks|fiscal quarter|Three Months", x) or len(x) > 12000 and not re.search(r"(?i)preliminary|business update", x[:1500]) and re.search(r"(?i)(?:1st|2nd|3rd|4th) Qtr|(?:first|second|third|fourth) (?:fiscal )?quarters? of (?:the )?(?:fiscal|20\d\d)|(?:first|second|third|fourth) quarter (?:fiscal )?20\d\d", x)


def quarters(ticker):
    """The first results release of every quarter: {day: (text, quarter's sales, a year ago)}."""
    t, s = results(ticker), sec(ticker); out = {}; used = set(); ends = sorted(s); prev = None
    for f in sorted(t):
        x = t[f]; h = x[:1800]
        if len(x) < 5000 or not re.search(HEAD, h) or not re.search(r"(?i)quarter|three months|fiscal year|full year|\bQ[1-4]\b", h) or not re.search(r"(?i)per (?:diluted )?share|net (?:income|loss)|earnings|operating (?:income|loss)", x) or not whole(x): continue
        e = [q for q in ends if 8 <= (pd.Timestamp(f) - q).days <= 95]; k = max(e) if e else None
        if k is not None and k in used or prev is not None and (pd.Timestamp(f) - pd.Timestamp(prev)).days < 45: continue
        used.add(k) if k is not None else None; prev = f; out[f] = (x, *(s[k] if k is not None else (np.nan, np.nan)))
    return out


SALES, GROWTH, NONE = {("FEYE", "2021-08"): .248, ("DXC", "2017-05"): 1.91, ("TTWO", "2014-05"): .195}, {}, {"LLL", "DDD", "MDRX", "NCR"} | {("COMM", f"{y}-{m:02}") for y in range(2020, 2027) for m in range(1, 13)}          # looked up in the release by eye: the quarter's sales in billions, its growth, and forecasts that are not the quarter's


def quarter_sales(x, past):
    """The quarter's sales in the text: the first amount next to the word that fits the quarters before it."""
    c = []
    for m in re.finditer(r"(?i)\b(?:revenues?|net sales|sales)\b[^.$]{0,110}\$ ?([\d,.]+\d) (billion|million)|\$ ?([\d,.]+\d) (billion|million) (?:of|in) (?:total |net )?(?:revenues?|sales)", x[:12000]): v = num(m[1] or m[3]) / (1 if (m[2] or m[4]).lower() == "billion" else 1000); c.append(v)
    p = [q for q in past[-4:] if q == q and q > 0]
    if p:
        ref = p[-1]; f = [v for v in c if .62 < v / ref < 1.6 or .7 < v / p[0] < 1.6]
        if f: return f[0]
    return c[0] if c else np.nan


def read(ticker):
    rows, past, last, seen = [], [], np.nan, None
    for f, (x, a, b) in quarters(ticker).items():
        far = (pd.Timestamp(f) - pd.Timestamp(seen)).days if seen else 91; past += [np.nan] * (min(8, round(far / 91.3) - 1) if far > 135 else 0); seen = f          # FIXED Dec 30, 2026: a missing quarter leaves a hole
        tx = quarter_sales(x, past); now = SALES.get((ticker, f[:7]), a / 1e9 if a == a and a > 0 else tx); now = tx if (ticker, f[:7]) not in SALES and past and past[-1] == past[-1] and tx == tx and now / past[-1] < .3 and .6 < tx / past[-1] < 1.7 else now; past.append(now); p = forecast(ticker, x, past, last); last = p if p == p else last; rows.append(dict(filed=f, revenue=now, growth=100 * (a / b - 1) if a == a and b and b > 0 else np.nan, promise=p))
    c = pd.DataFrame(rows)
    if not len(c): return c
    d = pd.to_datetime(c.filed)
    for i in c.index[c.growth.isna()]:
        z = [j for j in c.index if 330 <= (d[i] - d[j]).days <= 400]
        if z and c.revenue[z[0]] > 0: c.loc[i, "growth"] = 100 * (c.revenue[i] / c.revenue[z[0]] - 1)
    for i in c.index:
        k = (ticker, c.filed[i][:7]); c.loc[i, "growth"] = GROWTH.get(k, c.growth[i]); c.loc[i, "promise"] = np.nan if k in NONE or ticker in NONE else c.promise[i]
    gap = (d - d.shift(1)).dt.days
    if c.promise.notna().sum() < 8: c["promise"] = np.nan
    c["beat"] = (100 * (c.revenue / c.promise.shift(1) - 1)).where(gap.between(60, 125)); c["promised_growth"] = [100 * (c.promise[i] / z[0] - 1) if (z := [c.revenue[j] for j in c.index if 240 <= (d[i] - d[j]).days <= 310 and c.revenue[j] > 0]) else np.nan for i in c.index]; r = returns(ticker, c.filed.tolist()); c["first_close"] = r.first_close.values
    if ticker not in P or P[ticker].isna().all(): c["first_close"] = [DAYS[min(np.searchsorted(DAYS, f, side="right"), len(DAYS) - 1)] for f in c.filed]          # no prices here: the close of the day after
    return c


def rest_():
    t = pd.read_csv(ROOT + "/data/labels/tech.csv", dtype=str); b = set(pd.read_csv(ROOT + "/data/labels/tech_buckets.csv").ticker) | {"FB", "AVGO_1730168", "AVGO_1441634", "GOOG", "NSM"}; return [k for k in t.ticker if k not in b]


if MODE == "read":
    for t in sys.argv[2:] or rest_():
        c = read(t)
        if not len(c): print(t, "NOTHING"); continue
        c.round(4).to_csv(OUT + t + ".csv", index=False); b = c.beat.dropna(); g = c.growth; print(f"{t:6} {len(c):3} reports {c.filed.iloc[0][:7]} to {c.filed.iloc[-1][:7]} | forecasts {c.promise.notna().sum():3} | beat usual {b.median():+5.1f}, spread {b.std():5.1f}, odd {(b.sub(b.median()).abs() > 12).sum():2} | growth missing {g.isna().sum():2}, odd {(g.abs() > 100).sum():2} | sales {c.revenue.min():.3f} to {c.revenue.max():.3f}", flush=True)

if MODE == "test":
    sys.argv = [sys.argv[0], "none"]; K9 = open("kitchen.py").read(); exec(K9[:K9.index('if STEP_ == "reports":')]); OUT = ROOT + "/data/labels/report_numbers/"
    t = pd.read_csv(ROOT + "/data/labels/tech.csv", dtype=str).set_index("ticker").ciks; ck = np.array(CIK_); raw = {k: np.full((N, M), np.nan, np.float32) for k in ("beat", "speed", "asks")}; new = np.zeros(M, bool); miss = []; n_ = 0
    for p in sorted(glob.glob(OUT + "*.csv")):
        n = os.path.basename(p)[:-4]; z = pd.read_csv(p); js = np.flatnonzero(np.isin(ck, [q.lstrip("0") for q in t[n].split()]))
        if not len(js): miss.append(n); continue
        b = z.beat.where(z.beat.abs() <= 30); z["b"] = b - b.shift(1).rolling(8, min_periods=4).median(); z["s"] = z.growth - z.growth.shift(1); z["a"] = z.promised_growth - z.growth; new[js] = True; n_ += len(z); r_ = np.searchsorted(DATES, z.first_close.fillna("9999").astype(str).values) + 1
        for i, a in enumerate(r_):
            e = min(a + 84, r_[i + 1] if i + 1 < len(r_) else N, N)
            if a < N: raw["beat"][a:e, js], raw["speed"][a:e, js], raw["asks"][a:e, js] = z.b[i], z.s[i], z.a[i]
    print("new companies:", len(glob.glob(OUT + "*.csv")), "reports:", n_, "| not in the lab:", miss); OLD = READ.copy(); NEW = ON & new[cj]; ALL = OLD | NEW; g_ = lambda k: np.where(NEW, raw[k][D[:, None], cj], np.nan)
    # the first 96's raw numbers again, so that everybody is ranked in one row
    from side_by_side import load
    x = load(); lab = pd.read_csv(ROOT + "/data/labels/tech_buckets.csv").ticker; x = x[x.ticker.isin(lab)].sort_values(["ticker", "filed"]); t["META"], t["AVGO"] = "1326801", "1730168 1441634"
    for n, z in x.groupby("ticker"):
        z = z.reset_index(drop=True); js = np.flatnonzero(np.isin(ck, [q.lstrip("0") for q in t.get(n, "").split()])); b = z.beat.where(z.beat.abs() <= 30); bb, ss, aa = b - b.shift(1).rolling(8, min_periods=4).median(), z.growth - z.growth.shift(1), z.promised_growth - z.growth; r_ = np.searchsorted(DATES, z.first_close.fillna("9999").astype(str).values) + 1
        for i, a in enumerate(r_):
            e = min(a + 84, r_[i + 1] if i + 1 < len(r_) else N, N)
            if a < N: raw["beat"][a:e, js], raw["speed"][a:e, js], raw["asks"][a:e, js] = bb[i], ss[i], aa[i]
    def mix_(who): f = {k: pct(np.where(who, raw[k][D[:, None], cj], np.nan)) for k in raw}; return c(pct(np.nanmean(np.stack(list(f.values())), 0)))
    s0 = rec(rep=False); T_ = go2()["T"]
    def dish_(who, h=None):
        global READ
        READ = who; return places(s0, (s0 * 3 + (mix_(who) if h is None else h)) / 4)
    cov = lambda w: f"{(TT & w).sum() / TT.sum():.0%}"; kn = lambda w: f"{(TT & w & np.isfinite(raw['speed'][D[:, None], cj])).sum() / TT.sum():.0%}"; print("share of the tech list read: first 96", cov(OLD), "| with the new ones", cov(ALL), "(numbers known on the day", kn(ALL) + ")"); S_ = {"no reports": s0, "first 96": dish_(OLD), "ALL": dish_(ALL), "ONLY NEW": dish_(NEW & ~OLD)}; R4 = {k: ten(v) for k, v in S_.items()}; tell("numbers", R4); tell("numbers", {k + " + third account": together([T_, p]) for k, p in R4.items()}); g2 = g6(R4["ONLY NEW"]); NW = NEW & ~OLD; hn = mix_(NW); a = []
    for q in range(100):
        js = np.unique(cj[NW]); to = np.arange(M); to[js] = np.random.default_rng(q).permutation(js); w = np.full((len(D), M), np.nan, np.float32); ii, kk = np.nonzero(NW); w[ii, cj[ii, kk]] = hn[ii, kk]; a.append(g6(ten(dish_(NW, c(np.take_along_axis(w[:, to], cj, 1))))))
    a = np.array(a); print("LUCK, new numbers handed to other new companies: middle", line(np.median(a, 0)), "| the real ones beat", [f"{np.mean(a[:, k] < g2[k]):.0%}" for k in range(6)])
    for k in raw: raw_ = {q: v for q, v in raw.items()}; f = pct(np.where(ALL, raw[k][D[:, None], cj], np.nan)); print("  only", k, "| all companies", line(g6(ten(dish_(ALL, c(f))))), "| only new", line(g6(ten(dish_(NW, c(pct(np.where(NW, raw[k][D[:, None], cj], np.nan))))))))
    pd.DataFrame(ROWS, columns=["test", "account", "old", "old_score", "new", "new_score", "all", "all_score", "won", "worst12"]).round(2).to_csv("tech_numbers_test.csv", index=False)
