"""Nvidia's profile. 95 reports read with the returns hidden; tone set by hand. python profile_nvidia.py [show]   -> data/labels/report_cards/NVDA.csv
Early warnings sent between reports (July 2003, October 2004, February 2005, May 2014, January 2019, August 2022) are left out: the quarterly report that follows was no longer news.
Nvidia's own guess, saved before looking: 'record missing' (sales are a record but the first lines don't call them one) -> nothing."""
from cards import *

TONE = table("""2003-05 1|2003-08 2|2003-11 1|2004-02 0|2004-05 1|2004-08 0|2004-11 2|2005-02 2|2005-05 2|2005-08 2|2005-11 1|2006-02 3|2006-05 2|2006-08 3|2006-11 3|2007-02 2|2007-05 1|2007-08 3|2007-11 3|2008-02 3|2008-05 2|2008-08 0|2008-11 1|2009-02 0|2009-05 1|2009-08 1|2009-11 1|2010-02 2|2010-05 2|2010-08 0|2010-11 1|2011-02 2|2011-05 1|2011-08 1|2011-11 2|2012-02 1|2012-05 1|2012-08 1|2012-11 2|2013-02 2|2013-05 1|2013-08 1|2013-11 1|2014-02 3|2014-05 1|2014-08 2|2014-11 2|2015-02 2|2015-05 0|2015-08 2|2015-11 2|2016-02 2|2016-05 1|2016-08 2|2016-11 3|2017-02 2|2017-05 1|2017-08 1|2017-11 2|2018-02 3|2018-05 2|2018-08 2|2018-11 0|2019-02 0|2019-05 0|2019-08 1|2019-11 1|2020-02 3|2020-05 1|2020-08 3|2020-11 3|2021-02 2|2021-05 3|2021-08 1|2021-11 3|2022-02 3|2022-05 2|2022-08 0|2022-11 0|2023-02 1|2023-05 2|2023-08 2|2023-11 2|2024-02 2|2024-05 2|2024-08 2|2024-11 2|2025-02 3|2025-05 3|2025-08 3|2025-11 3|2026-02 3|2026-05 3|2026-08 2|2026-11 2""")
REV = {"2009-05-07": .6642, "2009-08-06": .7765, "2013-02-13": 1.107, "2014-02-12": 1.144, "2018-11-15": 3.181, "2019-02-14": 2.205, "2020-02-13": 3.105, "2019-11-14": 3.014}      # said another number first
OUT = {"2003-07-30", "2004-10-27", "2005-02-02", "2014-05-06", "2019-01-28", "2022-08-08", "2006-09-12"}


def cards():
    rows = []
    for f, x in texts("NVDA", 5000, r"MEDIAQ|SEC INVESTIGATION|SEC Investigation|REDEMPTION").items():
        if f < "2003-05" or f in OUT or "ACQUISITION" in x[:200]: continue
        i = x.find("(N", 60); b = x[max(i, 0):]; u = lambda m: num(m[0]) * (1 if m[1].startswith("b") else .001)
        r = re.search(r"(?i)revenues?[^$.]{0,120}?\$([\d.]+) (billion|million)", b) ; rev = REV.get(f) or u(r.groups())
        o = x[x.lower().find("outlook", 300):] if "utlook" in x else ""; m = re.search(r"Revenue is expected to be (?:between )?\$([\d.]+) (billion|million)(?: (?:and|to) \$([\d.]+) (billion|million))?", x); p = np.nan
        if m: p = (u(m.groups()[:2]) + (u(m.groups()[2:]) if m[3] else u(m.groups()[:2]))) / 2
        else:
            m = re.search(r"[Rr]evenue (?:is expected|in the third quarter ending [^,]+, 2009,)? ?to be (up|down|flat|relatively flat)(?: seasonally| slightly, approximately)?(?: (\d+)(?: to (\d+))? percent)?", x)
            if m: p = rev * (1 + ((num(m[2]) + num(m[3] or m[2])) / 200 if m[2] and "flat" not in m[1] else 0) * (-1 if m[1] == "down" else 1))
        head = x[:i + 700]; q = quotes(b, 0, 14000, 5); rows.append(dict(filed=f, tone=TONE[f[:7]], revenue=rev, promise=p, hard=len(re.findall(HARD, q, re.I)), headline=bool(re.search(r"(?i)record (?:quarterly |results|revenue|annual)|record quarterly", x[:600])), quotes=q))
    c = pd.DataFrame(rows); c["growth"] = (100 * (c.revenue / c.revenue.shift(4) - 1)).round(1); c.loc[:3, "growth"] = [-30.5, 7.6, 13, .7]; c["record missing"] = (c.revenue > c.revenue.cummax().shift(1)) & ~c.headline; return finish("NVDA", c)


if __name__ == "__main__":
    x = cards(); save("NVDA", x)
    if "show" in sys.argv: show(x, ["record missing"])
    else: print(len(x)); print(x[["filed", "growth", "revenue", "promise", "beat", "tone", "hard", "headline"]].round(3).to_string())
