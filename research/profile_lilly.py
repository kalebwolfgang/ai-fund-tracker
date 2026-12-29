"""Eli Lilly's profile. Quarterly reports only (its yearly guidance releases each December or January are left out). Read with the returns hidden; tone set by hand from headline and quote together. python profile_lilly.py [show]   -> data/labels/report_cards/LLY.csv
Its scale: outstanding, impressive, tremendous, highly successful (3), strong, robust (2), solid, pleased, "continued" (1), only patents running out or something other than the quarter (0).
The first report of 2006 (April) is missing from the open copy. It forecasts the year, not the next quarter, so the forecast clues can't be measured."""
from cards import *

SKIP = "2002-03-13 2003-03-12 2004-03-09 2006-10-19 2012-01-05 2012-08-09 2013-01-04 2014-01-07 2015-01-07 2016-01-05 2016-12-15 2017-12-13 2018-12-19 2019-12-17 2020-12-15 2021-12-15 2022-12-13 2025-01-14".split()
TONE = table("""2003-04 2|2003-07 2|2003-10 2|2004-01 3|2004-04 2|2004-07 2|2004-10 0|2005-01 1|2005-04 1|2005-07 1|2005-10 1|2006-01 1|2006-07 1|2006-10 2|2007-01 1|2007-04 2|2007-07 2|2007-10 2|2008-01 2|2008-04 1|2008-07 1|2008-10 1|2009-01 1|2009-04 2|2009-07 1|2009-10 1|2010-01 1|2010-04 2|2010-07 2|2010-10 1|2011-01 1|2011-04 1|2011-07 1|2011-10 1|2012-01 0|2012-04 1|2012-07 0|2012-10 1|2013-01 1|2013-04 1|2013-07 1|2013-10 1|2014-01 0|2014-04 0|2014-07 0|2014-10 0|2015-01 0|2015-04 0|2015-07 1|2015-10 2|2016-01 1|2016-04 1|2016-07 1|2016-10 1|2017-01 1|2017-04 2|2017-07 2|2017-10 2|2018-01 2|2018-04 2|2018-07 2|2018-11 2|2019-02 2|2019-04 1|2019-07 1|2019-10 2|2020-01 3|2020-04 2|2020-07 0|2020-10 1|2021-01 3|2021-04 1|2021-08 2|2021-10 2|2022-02 2|2022-04 1|2022-08 2|2022-11 1|2023-02 0|2023-04 1|2023-08 2|2023-11 2|2024-02 3|2024-04 1|2024-08 2|2024-10 2|2025-02 3|2025-05 1|2025-08 2|2025-10 2|2026-02 1|2026-04 2|2026-08 2|2026-10 2""")


def cards():
    t = {f: x for f, x in texts("LLY", 5000).items() if f not in SKIP}; e = releases()[1]; t["2006-10-19"] = re.sub(r"\s+", " ", e[(e.ticker == "LLY") & (e.filed == "2006-10-19") & (e.type == "EX-99.2")].text.iloc[0]); rows = []
    for f in sorted(t):
        x = t[f]; m = re.search(r"Total Revenue(?: [–—-] Reported)?[ $|]*([\d,.]+)[ $|]*([\d,.]+)|\bRevenue(?: [–—-] Reported)?[ $|]+([\d,.]{5,})[ $|]*([\d,.]{5,})", x) if f > "2009-06" else None; s = re.search(r"(?i)sales (increased|decreased)(?: a robust)? (\d+) percent", x); g = np.nan
        if m: a = [k for k in m.groups() if k]; g = 100 * (num(a[0]) / num(a[1]) - 1)
        elif s: g = num(s[2]) * (1 if s[1].lower() == "increased" else -1)
        if f == "2009-04-20": g = 5.0      # the first percentage in that text is another number
        h = re.search(r"(?:Lilly (?:Reports|reports|Announces|Delivers|Caps)|ROBUST|Strong)[^•]{0,240}", x); h = h[0][:200] if h else ""; q = quotes(x, 0, 14000, 2)
        rows.append(dict(filed=f, tone=TONE[f[:7]], growth=round(g, 1), hard=len(re.findall(HARD, q, re.I)), headline=bool(re.search(r"(?i)\bstrong (?!long)|robust|outstanding|double-digit|accelerating revenue", h[:170])), title=h[:110], quotes=q))
    return finish("LLY", pd.DataFrame(rows))


if __name__ == "__main__":
    x = cards(); save("LLY", x.drop(columns="title"))
    if "show" in sys.argv: show(x)
    else: print(len(x)); print(x[["filed", "growth", "tone", "hard", "headline", "title"]].to_string())
