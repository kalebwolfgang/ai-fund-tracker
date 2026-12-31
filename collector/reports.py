"""Reads new quarterly results of the tech companies by itself, for K7's report part and its forecast jumps (Kaleb, Dec 30, 2026). Plain Python, no AI.

WHERE FROM. The SEC's own site refuses our GitHub computers and that is respected. The texts come from an open copy: huggingface.co/datasets/ZipLime/sec-8k-events (Apache-2.0; every 8-K with its attachments, since Jan 2026, added to twice a day, usually the day after). It is built of small pieces that are only added to, so a day costs about 1 MB. Only numbers and links are kept here, not the texts.

WHAT. For each results release: the quarter's sales, the growth on a year ago, the company's own forecast for next quarter's sales, and what K7 makes of them (data/labels/k7_reports.csv). collector/k7.py takes them from Oct 1, 2026 on and wherever the numbers read for the test (data/labels/report_numbers_script and report_numbers, before that day) have a hole.
  forecast   the same reader as in the test (research/tech_numbers.py): 387 of 389 known forecasts of 2026 come out the same
  sales      from the income table. SURE = the table's own number for a year ago is the one we already have (391 of 397 right against the SEC's figures, tested on Jan to Sep 2026). Not sure and the text doesn't say the same: UNKNOWN, which counts as average in K7. A wrong number would be worse.
             The test's own way (first amount in the text) got 89% right; for Palantir's Nov 2, 2026 it took the US sales for all sales.

  data/labels/k7_reports.csv    one row per release
  data/status/reports.json      which pieces were read, the newest filing seen, companies whose sales couldn't be read
Run: python -m collector.reports        (every day)
"""
import csv
import datetime as dt
import glob
import io
import json
import os
import re
import sys
from collections import defaultdict
from zoneinfo import ZoneInfo

import numpy as np
import requests

from collector import common, market
from collector.health import trading_days

SOURCE = "ZipLime/sec-8k-events"
SITE = "https://huggingface.co"
P = lambda *a: os.path.join(common.DATA, *a)
OUT, STATE = P("labels", "k7_reports.csv"), P("status", "reports.json")
SINCE = "2026-10-01"
COLUMNS = ["name", "filed", "first_close", "revenue", "growth", "promise", "beat", "promised_growth", "sales_sure", "published", "url", "sales_line", "forecast_line"]          # the last two: the words it was read from (since Dec 30, 2026)
NEVER = {"LLL", "DDD", "MDRX", "NCR", "COMM"}            # their forecasts are not for the quarter (looked up by eye for the test)
NY = ZoneInfo("America/New_York")
STALE = 6                                                # trading days without any new filing in the open copy = it stopped


def num(q):
    """'1,234.5' -> 1234.5; a misprint such as 1.009.3 counts as unknown."""
    try: return float(str(q).replace(",", "").rstrip("."))
    except ValueError: return float("nan")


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
        apart = bool(k[3]) and k[0].count("$") == 2 and not re.search(r"\b(?:to|and|through)\b|[-–—]", k[0])          # two amounts next to each other, as in a table: only a range when they go up and neither is this quarter's own number (AMD, NetApp, Cadence, fall 2026)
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

def quarter_sales(x, past):
    """The quarter's sales in the text: the first amount next to the word that fits the quarters before it."""
    c = []
    for m in re.finditer(r"(?i)\b(?:revenues?|net sales|sales)\b[^.$]{0,110}\$ ?([\d,.]+\d) (billion|million)|\$ ?([\d,.]+\d) (billion|million) (?:of|in) (?:total |net )?(?:revenues?|sales)", x[:12000]): v = num(m[1] or m[3]) / (1 if (m[2] or m[4]).lower() == "billion" else 1000); c.append(v)
    p = [q for q in past[-4:] if q == q and q > 0]
    if p:
        ref = p[-1]; f = [v for v in c if .62 < v / ref < 1.6 or .7 < v / p[0] < 1.6]
        if f: return f[0]
    return c[0] if c else np.nan




UNIT = r"(?i)\bin (thousands|millions|billions)|\$000|\(000s?\b|\(?000'?s omitted"
LINE = r"(?i)^\W{0,3}(?:(total|consolidated)\s+)?(?:consolidated |company )?((?:net )?(?:operating )?(?:revenues?|sales)(?:,? net)?(?: and other(?: revenues?)?)?(?:,? net of [^|]{0,30})?|net revenues?|net sales)\b([^|\d]{0,60})\|(.*)$"


def table_sales(x, ago=np.nan, before=np.nan):
    """(The quarter's sales in billions, the same quarter a year ago, sure?) from the income table. Sure = the table's own number for a year ago is the one we already have. ago, before: our sales a year ago and one quarter ago."""
    lines, unit, best = x.split("\n"), None, []
    head = re.search(UNIT, x); first = {"t": 1e-6, "m": 1e-3, "b": 1.0}[(head[1] or "t")[0].lower()] if head else None
    for i, l in enumerate(lines):
        u = re.search(UNIT, l)
        if u: unit = {"t": 1e-6, "m": 1e-3, "b": 1.0}[(u[1] or "t")[0].lower()]
        m = re.match(LINE, l); bare = None
        if not m and re.match(r"^[\s$|]*\(?[\d,.]{3,}", l) and any(re.match(r"(?i)^\W{0,3}(?:net )?(?:revenues?|sales)\W*$", z) for z in lines[max(0, i - 9):i]): bare = l          # a total without a name under the word Revenue
        if not m and not bare: continue
        if m and re.search(r"(?i)growth|cost|related|constant|adjusted|non-gaap|per |% of|as a percent|guidance|outlook|excluding|contribution|from|days|deferred|marketing", m[3]): continue
        n = [num(z) for z in re.findall(r"(?<![\d.])\d[\d,]*(?:\.\d+)?(?![\d]*\s*\|?\s*%)", m[4] if m else bare)]; n = [z for z in n if z == z and z > 0]
        if len(n) < 2: continue
        near = " ".join(lines[i + 1:i + 14]).lower(); s = 3 * bool(re.search(r"cost of|costs and expenses|operating expenses|gross (?:profit|margin)", near)) + 3 * bool(m and m[1]) + (bool(re.search(r"three months|quarter", " ".join(lines[max(0, i - 12):i]).lower()))) - (bare is not None)
        for k in {unit, first, 1e-6, 1e-3, 1.0} - {None}:
            v = [z * k for z in n]; own = 1 * (k == unit)
            if ago == ago:
                near_ = min(abs(z / ago - 1) for z in v)          # the closest one: this quarter can be almost the same as a year ago
                for a in range(len(v)):
                    if abs(v[a] / ago - 1) < min(.006, near_ + 1e-6):
                        c = [b for b in range(min(len(v), a + 4)) if b != a and abs(v[b] / ago - 1) > 1e-9 and not (before == before and abs(v[b] / before - 1) < .004 and a >= 2) and .15 < v[b] / v[a] < 9 and (before != before or .35 < v[b] / before < 3.5)]
                        if c: b = min(c, key=lambda b: (b > a, abs(b - a) if before == before else b)); best.append((20 + s + own - 2 * (b > a) - 2 * min(a, 2), -i, v[b], v[a]))
            if k == unit:
                y = re.findall(r"\b20[0-3]\d\b", " ".join(lines[max(0, i - 12):i]))[-4:]; old = len(y) >= 2 and int(y[0]) < int(y[1]); w = (v[1], v[0]) if old else (v[0], v[1])          # some put last year first
                if before != before or .55 < w[0] / before < 1.8: best.append((s, -i, *w))
    if not best: return np.nan, np.nan, False
    z = max(best); return (z[2], z[3], z[0] >= 15) if z[0] >= 3 else (np.nan, np.nan, False)


def clean(t):
    return re.sub(r"[ \t]+", " ", (t or "").replace("\u200b", "").replace("\xa0", " "))


def whole(x):
    """The full report of a quarter. In other words than most (Micron "4th Qtr.", Pure Storage "Third Quarter of Fiscal", added Dec 30, 2026) only when it is long and no early hint of the numbers."""
    return re.search(r"(?i)three months ended|quarter ended|quarters ended|months ended|thirteen weeks|13 weeks|fiscal quarter|Three Months", x) or len(x) > 12000 and not re.search(r"(?i)preliminary|business update", x[:1500]) and re.search(r"(?i)(?:1st|2nd|3rd|4th) Qtr|(?:first|second|third|fourth) (?:fiscal )?quarters? of (?:the )?(?:fiscal|20\d\d)|(?:first|second|third|fourth) quarter (?:fiscal )?20\d\d", x)


def is_results(x):
    """A quarterly results release, not a warning or some other news (the test's own rule, and Micron's "4th Qtr.")."""
    h = x[:1800]
    return len(x) >= 5000 and re.search(HEAD, h) and re.search(r"(?i)quarter|three months|fiscal year|full year|\bQ[1-4]\b", h) and re.search(r"(?i)per (?:diluted )?share|net (?:income|loss)|earnings|operating (?:income|loss)", x) and whole(x)


def companies():
    """{company number at the SEC: name of its file}"""
    who = {r["ticker"]: r["ciks"].split() for r in market._read(P("labels", "tech.csv"))}
    who.update({"META": ["1326801"], "AVGO": ["1730168", "1441634"]})
    return {c.zfill(10): n for n, cs in who.items() for c in cs}


def f_(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return np.nan


def history(name):
    """The rows read for the test, up to SINCE."""
    for folder in ("report_numbers_script", "report_numbers"):
        p = P("labels", folder, name + ".csv")
        if os.path.exists(p):
            return [r for r in market._read(p) if r["filed"] < SINCE]
    return []


def first_close(at):
    """The first close with the report in it."""
    d = at.date().isoformat()
    after = trading_days(d, (at.date() + dt.timedelta(12)).isoformat())
    return d if after[0] == d and at.time() < dt.time(16) else next(x for x in after if x > d)


def holes(rows, day):
    """The sales of the quarters so far, with a hole for every quarter whose report is missing (Motorola's forecast is growth on a year ago)."""
    out, ends = [], [dt.date.fromisoformat(r["filed"]) for r in rows] + [day]
    for i, r in enumerate(rows):
        far = (ends[i + 1] - ends[i]).days
        out += [f_(r["revenue"])] + [np.nan] * (min(8, round(far / 91.3) - 1) if far > 135 else 0)
    return out


def read(name, texts, published, url, rows):
    """One release as a row. texts: its attachments; rows: what is known of the company, oldest first."""
    texts = sorted((clean(t) for t in texts), key=len, reverse=True)
    main = next((t for t in texts if is_results(t)), None)
    at = published.astimezone(NY)
    filed = at.date().isoformat()
    days = lambda r: (at.date() - dt.date.fromisoformat(r["filed"])).days
    if main is None or any(abs(days(r)) < 45 for r in rows):
        return None
    rows = [r for r in rows if days(r) > 0]
    past, year = holes(rows, at.date()), [r for r in rows if 330 <= days(r) <= 400 and f_(r["revenue"]) > 0]
    ago, before = f_(year[0]["revenue"]) if year else np.nan, past[-1] if past and days(rows[-1]) <= 125 else np.nan          # an old number would point at the wrong column
    got = [table_sales(t, ago, before) for t in [main] + [t for t in texts if t is not main]]          # the release itself first, then the extra tables
    said = quarter_sales(main[:30000], past)
    good = sorted((g for g in got if g[2]), key=lambda g: abs(g[1] / ago - 1) if ago == ago else 0) or [g for g in got if g[0] == g[0]] or [(np.nan, np.nan, False)]
    v, w, sure = next((g for g in good if said == said and abs(said / g[0] - 1) < .01), good[0])          # several tables fit: the one that says what the text says, else the one with the most exact number for a year ago (Cadence, Oct 2026)
    if not sure and not (v == v and said == said and abs(said / v - 1) < 0.03):
        v = np.nan
    told = [f_(r["promise"]) for r in rows]
    known = [x for x in told if x == x]
    new = not any(os.path.exists(P("labels", d, name + ".csv")) for d in ("report_numbers_script", "report_numbers"))          # a company nobody read for the test: its forecasts are written down, but only count once three of them came true within 15%
    came = [abs(f_(b["revenue"]) / f_(a["promise"]) - 1) < .15 for a, b in zip(rows, rows[1:] + [{"revenue": v}]) if f_(a["promise"]) > 0 and f_(b["revenue"]) > 0]
    trusted = not new or len(came) >= 3 and sum(came[-8:]) >= .8 * len(came[-8:])
    now = v if v == v else past[-1] if past else np.nan                         # only to know what size a forecast has
    promise = forecast(name, main[:30000], past + [now], known[-1] if known else np.nan) if name not in NEVER and (len(known) >= 7 or new) else np.nan
    row = {"name": name, "filed": filed, "first_close": first_close(at), "revenue": v, "promise": promise, "sales_sure": int(sure), "published": published.strftime("%Y-%m-%dT%H:%M:%SZ"), "url": url}
    row["growth"] = 100 * (v / w - 1) if sure and w > 0 else 100 * (v / ago - 1)
    row["beat"] = 100 * (v / told[-1] - 1) if trusted and rows and 60 <= days(rows[-1]) <= 125 else np.nan
    base = [f_(r["revenue"]) for r in rows if 240 <= days(r) <= 310]          # the quarter a year before the coming one, by its date: one report can be missing in between
    row["promised_growth"] = 100 * (promise / base[0] - 1) if trusted and base and base[0] > 0 else np.nan
    return {k: "" if isinstance(x, float) and not np.isfinite(x) else round(x, 4) if isinstance(x, float) else x for k, x in row.items()}


def line_with(texts, v, about):
    """The words around the amount v (in billions) in a release, as proof: the first place next to one of the words `about`, 200 letters at most."""
    if not v == v or not v > 0:
        return ""
    ways = {f"{v * k:,.{d}f}" for k, ds in ((1, (1, 2, 3)), (1e3, (0, 1, 2)), (1e6, (0,))) for d in ds if abs(float(f"{v * k:.{d}f}") / (v * k) - 1) < 6e-4}
    ways |= {w.replace(",", "") for w in ways} | {w.rstrip("0").rstrip(".") for w in ways if "." in w}
    for w in sorted(ways, key=len, reverse=True):
        if len(w.replace(",", "").replace(".", "")) < 2:
            continue
        for t in texts:
            for m in re.finditer(r"(?<![\d.,])" + re.escape(w) + r"(?![\d]|[.,]\d)", t):
                near = re.sub(r"[\s|]+", " ", t[max(0, m.start() - 130):m.end() + 60]).strip()
                if re.search(about, t[max(0, m.start() - 260):m.end() + 60]):
                    return near[:200]
    return ""


def lines_of(row, texts):
    """(line of the sales, line of the forecast). A forecast given as a range has no amount of its own: then the first range around it."""
    texts = sorted((clean(t) for t in texts), key=len, reverse=True)
    v, p = f_(row["revenue"]), f_(row["promise"])
    said = line_with(texts, p, LOOK)
    if not said and p > 0:
        for t in texts:
            for m in re.finditer(r"\$ ?([\d.,]*\d) ?(billion|million|B|M)?\b[^$]{0,30}(?:to|and|-|–|—|plus or minus|±)[^$\d]{0,12}\$? ?([\d.,]*\d) ?(billion|million|B|M|percent|%)?", t):
                unit = {"b": 1, "m": 1e-3}.get((m[2] or m[4] or "m")[0].lower(), 1e-3)
                a, b = num(m[1]) * unit, num(m[3]) * unit
                if (abs((a + b) / 2 / p - 1) < 2e-3 or abs(a / p - 1) < 1e-3) and re.search(LOOK, t[max(0, m.start() - 330):m.end()]):
                    return line_with(texts, v, r"(?i)revenue|sales"), re.sub(r"[\s|]+", " ", t[max(0, m.start() - 110):m.end() + 40]).strip()[:200]
    return line_with(texts, v, r"(?i)revenue|sales"), said


def add_lines():
    """The lines for the reports read before the columns were there (part of the weekly run; nothing to do once all have them). Reads the open copy again, slowly, and keeps what it has when the copy asks to stop."""
    import time
    rows, who = market._read(OUT), companies()
    todo = {r["url"]: r for r in rows if not r.get("sales_line") and not r.get("forecast_line") and (r["revenue"] or r["promise"])}
    if len(todo) < 25:                                         # a few have no such line: not worth reading everything again
        return
    try:
        for p in sorted(pieces(), reverse=True):
            for cik, at, url, texts in fetch(p, who)[0]:
                if url in todo:
                    r = todo.pop(url)
                    r["sales_line"], r["forecast_line"] = lines_of(r, texts)
            if not todo:
                break
            time.sleep(1.5)
    except requests.RequestException as e:
        print("stopped, the rest next time:", str(e)[:120])
    write(rows)
    print("still without a line:", sorted(f"{r['name']} {r['filed']}" for r in rows if r["revenue"] and not r.get("sales_line")), "| forecasts:", sorted(f"{r['name']} {r['filed']}" for r in rows if r["promise"] and not r.get("forecast_line")))


def write(rows):
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n", restval="")
        w.writeheader()
        w.writerows(rows)


def add(filings):
    """filings: [(company number, time published, link, [texts])]. Saves the new rows, returns them."""
    who, saved, new = companies(), market._read(OUT), []
    have = defaultdict(list)
    for r in saved:
        have[r["name"]].append(r)
    for cik, at, url, texts in sorted(filings, key=lambda x: x[1]):
        name = who.get(cik)
        if not name:
            continue
        r = read(name, texts, at, url, sorted(history(name) + have[name], key=lambda r: r["filed"]))
        if r:
            r["sales_line"], r["forecast_line"] = lines_of(r, texts)
            have[name].append(r)
            new.append(r)
    if new:
        rows = sorted((r for v in have.values() for r in v), key=lambda r: (r["filed"], r["name"]))
        write(rows)
    return new


def pieces():
    """{piece: its fingerprint} of the open copy right now."""
    r = requests.get(f"{SITE}/api/datasets/{SOURCE}/tree/main/data/exhibits", params={"limit": 1000}, headers={"User-Agent": UA}, timeout=60)
    r.raise_for_status()
    return {x["path"]: (x.get("lfs") or {}).get("oid") or x["oid"] for x in r.json() if x["path"].endswith(".parquet")}


UA = "ai-fund-tracker/1.0 (+https://github.com/kalebwolfgang/ai-fund-tracker)"


def fetch(path, who):
    """(our companies' results filings in one piece, the newest filing of anybody in it)"""
    import pyarrow.parquet as pq
    r = requests.get(f"{SITE}/datasets/{SOURCE}/resolve/main/{path}", headers={"User-Agent": UA}, timeout=180)
    r.raise_for_status()
    t = pq.read_table(io.BytesIO(r.content), columns=["cik", "accession_no", "exhibit_type", "linked_item_codes", "knowledge_date", "url", "text"]).to_pylist()
    out = defaultdict(lambda: [None, None, "", []])
    for x in t:
        if x["cik"].zfill(10) in who and str(x["exhibit_type"]).upper().startswith("EX-99") and "2.02" in str(x["linked_item_codes"]) and x["text"]:
            f = out[x["accession_no"]]
            f[0], f[1], f[2] = x["cik"].zfill(10), x["knowledge_date"], f[2] or x["url"]
            f[3].append(x["text"])
    return [tuple(f) for f in out.values()], max((x["knowledge_date"] for x in t), default=None)


def problems(day=None):
    """[text] for the alarm (collector/papercheck.py)."""
    try:
        with open(STATE, encoding="utf-8") as f:
            s = json.load(f)
    except (OSError, ValueError):
        return ["REPORTS: never read"]
    day = day or dt.date.today().isoformat()
    late = len(trading_days(s["newest_filing"][:10], day)) - 1
    return [f"REPORTS: the open copy of company filings has nothing new since {s['newest_filing'][:10]}"] if late > STALE else []


def main():
    try:
        with open(STATE, encoding="utf-8") as f:
            state = json.load(f)
    except (OSError, ValueError):
        state = {"pieces": {}, "newest_filing": "2026-01-01T00:00:00Z"}
    who, now, filings = companies(), pieces(), {}
    todo = [p for p, k in sorted(now.items()) if state["pieces"].get(p) != k]
    for p in todo:
        got, newest = fetch(p, who)
        for f in got:
            filings[f[0], f[1]] = f
        if newest:
            state["newest_filing"] = max(state["newest_filing"], newest.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        state["pieces"][p] = now[p]
    new = add(list(filings.values()))
    state["pieces"] = {p: k for p, k in state["pieces"].items() if p in now}
    state["read_at"] = common.COLLECTED_AT
    state["no_sales_read"] = sorted(f"{r['name']} {r['filed']}" for r in market._read(OUT) if r["revenue"] == "")
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1)
    print(f"reports: {len(todo)} new pieces, {len(filings)} results filings of ours in them, {len(new)} new rows: {', '.join(r['name'] for r in new) or 'none'}; newest filing in the open copy {state['newest_filing']}")


if __name__ == "__main__":
    add_lines() if sys.argv[1:2] == ["lines"] else main()
