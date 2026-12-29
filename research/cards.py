"""Report cards, the same way for every company (Dec 29, 2026).

FIXED BEFORE LOOKING at the returns of Microsoft, Nvidia, Amazon, Broadcom, Meta, Tesla, Eli Lilly or Berkshire. The clues come from Apple and Alphabet, so those two don't count as proof.
Each is the company against ITS OWN recent past, never later reports:
  words weaker   the word for the quarter is below the average of its last 4 reports   -> guess: BETTER next year (as with Google)
  worry          trouble is blamed or mentioned after two reports without                -> business slows; stock: no guess
  headline weaker the headline no longer claims strength, after mostly doing so in the last 4 -> business slows; stock: no guess
  thin beat      sales beat its own forecast by less than half the usual (last 8)        -> business slows; stock: no guess
  forecast drop  its forecast means 10+ points less growth than it just had              -> business slows; stock: no guess
  slower         sales growth 5+ points below its last 4                                 -> stock: no guess
Tone, set by hand from reading with the returns hidden: 3 its best words (outstanding, thrilled, incredible, record of all records), 2 strong or great, 1 solid, healthy, pleased, only a piece praised, 0 no word, or bad news admitted.
"""
import sys
from report_map import *

num = lambda s: float(str(s).replace(",", "").rstrip(".")); R = ["jump_vs_spy", "3m_vs_spy", "1y_vs_spy"]
HARD = r"challeng|difficult|despite|in spite of|downturn|recession|headwind|uncertain|slowdown|slowed|tough|weakness|weaker|disappoint|adversity|volatil|\bsoft(?:er|ness)?\b|deteriorat|decline in the|impacted by|not immune|macroeconomic|economic (?:environment|conditions|climate)|navigat"


def texts(t, least=5000, skip=r"XBRL|Conference Call|STOCK PLAN|STOCK OPTION PLAN"):
    d, e = releases(); a = e[(e.ticker == t) & (e.n > least) & ~e.text.str[:300].str.contains(skip)].sort_values(["filed", "type"]).drop_duplicates("filed"); return {f: re.sub(r"\s+", " ", x) for f, x in zip(a.filed, a.text)}


def quotes(x, start=0, stop=12000, most=6):
    q = [z for z in re.findall(r"[“\"]([^“”\"]{40,1500})[”\"]", x[start:stop]) if not re.search(r"Discussion and Analysis|Risk Factors|forward-looking|Reconciliation|As Adjusted|Accounting Guidance", z)]; return " ".join(q[:most])


def table(s):
    """'2003-04-15 1|...' -> {day: number}"""
    return {a: float(b) for a, b in (z.split() for z in s.replace("\n", "|").split("|") if z.strip())}


def finish(t, c):
    """c needs: filed, tone, growth, hard, headline (True = claims strength); if it gives forecasts: revenue, promise (sales it expects for the NEXT quarter, middle)."""
    c = c.reset_index(drop=True); past = lambda s, n, k: s.shift(1).rolling(n, min_periods=k); c["tone_usual"] = past(c.tone, 4, 3).mean(); c["growth_usual"] = past(c.growth, 4, 3).mean().round(1); f = pd.DataFrame(index=c.index); na = lambda x, ok: x.where(ok)
    f["words weaker"] = na(c.tone < c.tone_usual, c.tone_usual.notna()); f["worry"] = na((c.hard > 0) & (past(c.hard, 2, 2).max() == 0), past(c.hard, 2, 2).max().notna()); h = c.headline.astype(float); f["headline weaker"] = na((h == 0) & (past(h, 4, 3).mean() >= .5), past(h, 4, 3).mean().notna()); f["slower"] = na(c.growth - c.growth_usual <= -5, c.growth_usual.notna() & c.growth.notna())
    if "promise" in c:
        c["beat"] = 100 * (c.revenue / c.promise.shift(1) - 1); c["usual_beat"] = past(c.beat, 8, 4).median(); f["thin beat"] = na(c.beat < c.usual_beat / 2, c.usual_beat.notna() & c.beat.notna()); c["promised_growth"] = 100 * (c.promise / c.revenue.shift(3) - 1); f["forecast drop"] = na(c.promised_growth <= c.growth - 10, c.promised_growth.notna() & c.growth.notna())
    c["next4"] = c.growth.shift(-4) - c.growth; r = returns(t, c.filed.tolist()).round(2); return pd.concat([c.round(2), f.astype(object), r], axis=1)


def show(x, extra=()):
    """How each clue did: the reports with it against those without."""
    x["half"] = np.where(x.filed < "2015-06", "early", "late"); print(len(x), "reports", x.filed.iloc[0], x.filed.iloc[-1]); print(x[R].mean().round(1).to_dict(), "| medians", x[R].median().round(1).to_dict())
    for n in ["words weaker", "worry", "headline weaker", "thin beat", "forecast drop", "slower", *extra]:
        if n not in x: continue
        for w, g in (("all", x), ("early", x[x.half == "early"]), ("late", x[x.half == "late"])):
            a, b = g[g[n] == True], g[g[n] == False]; m = lambda s, k: "  nan" if s[k].notna().sum() == 0 else f"{s[k].mean():+6.1f}"
            print(f"{n if w == 'all' else '':14s} {w:6s} with {len(a):3d} without {len(b):3d} | day {m(a, R[0])} {m(b, R[0])} | 3m {m(a, R[1])} {m(b, R[1])} | 1y {m(a, R[2])} {m(b, R[2])} | ahead after 1y {100 * (a[R[2]].dropna() > 0).mean():3.0f}% {100 * (b[R[2]].dropna() > 0).mean():3.0f}% | growth a year on {m(a, 'next4')} {m(b, 'next4')}")
    b = x.dropna(subset=[R[2]]).sort_values(R[2]); k = max(8, len(b) // 6)
    for n, g in (("worst", b.head(k)), ("best", b.tail(k))): print(n, k, g[["growth", "tone", "hard", "headline", "year_before_vs_spy", "jump_vs_spy", "1y_vs_spy"]].astype(float).mean().round(2).to_dict(), g.filed.str[:7].tolist())


def save(t, x):
    os.makedirs(ROOT + "/data/labels/report_cards", exist_ok=True); x.drop(columns=[k for k in ("half", "quotes") if k in x]).to_csv(ROOT + f"/data/labels/report_cards/{t}.csv", index=False)
