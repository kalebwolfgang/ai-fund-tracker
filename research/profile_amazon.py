"""Amazon's profile. 95 reports read with the returns hidden; tone set by hand. python profile_amazon.py [show]   -> data/labels/report_cards/AMZN.csv
Amazon almost never judges its quarter: a customer or product story is its normal (1).
Amazon's own guesses, saved before looking (its profit forecast is the part that moves):
  profit beat      operating profit above the TOP of the range it gave                                    -> better next year
  profit down      the middle of its forecast for next quarter's profit is below a year ago               -> nothing (it invests in waves)"""
from cards import *

TONE = table("""2003-04 1|2003-07 1|2003-10 1|2004-01 1|2004-04 1|2004-07 1|2004-10 1|2005-02 1|2005-04 1|2005-07 1|2005-10 1|2006-02 1|2006-04 2|2006-07 0|2006-10 2|2007-02 3|2007-04 2|2007-07 2|2007-10 1|2008-01 3|2008-04 1|2008-07 1|2008-10 1|2009-01 1|2009-04 1|2009-07 1|2009-10 1|2010-01 1|2010-04 1|2010-07 2|2010-10 1|2011-01 1|2011-04 1|2011-07 3|2011-10 1|2012-01 1|2012-04 1|2012-07 1|2012-10 1|2013-01 1|2013-04 1|2013-07 1|2013-10 1|2014-01 1|2014-04 1|2014-07 1|2014-10 1|2015-01 1|2015-04 1|2015-07 1|2015-10 1|2016-01 1|2016-04 1|2016-07 1|2016-10 1|2017-02 1|2017-04 1|2017-07 1|2017-10 1|2018-02 1|2018-04 1|2018-07 1|2018-10 1|2019-01 1|2019-04 1|2019-07 2|2019-10 1|2020-01 1|2020-04 0|2020-07 1|2020-10 1|2021-02 1|2021-04 1|2021-07 1|2021-10 0|2022-02 0|2022-04 0|2022-07 0|2022-10 0|2023-02 1|2023-04 1|2023-08 2|2023-10 2|2024-02 3|2024-04 2|2024-08 1|2024-10 1|2025-02 3|2025-05 1|2025-07 1|2025-10 2|2026-02 3|2026-04 2|2026-07 3|2026-10 2""")


def cards():
    rows = []; u = lambda a, w: num(a.strip("()")) * (-1 if a.startswith("(") else 1) * (1 if w == "billion" else .001)
    for f, x in texts("AMZN", 5000).items():
        if f < "2003-04-20" or "To our shareholders" in x[:200] or "Acquire Joyo" in x[:200]: continue
        g = re.search(r"Net sales (increased|grew|were|decreased|rose)[^.]{0,20}? ?(\d+)% to \$([\d.]+) (billion|million)", x) or re.search(r"(?i)net sales (were|increased|grew to|was) ()\$([\d.]+) (billion|million)", x); rev = u(g[3], g[4]) if g else np.nan; gr = num(g[2]) if g and g[2] else np.nan
        s = re.search(r"Net sales (?:are|were) expected to be between \$([\d.]+)(?: (billion|million))? and \$([\d.]+) (billion|million)", x); p = (u(s[1], s[2] or s[4]) + u(s[3], s[4])) / 2 if s and f >= "2004-10" else np.nan
        o = re.search(r"Operating income (?:\(loss\) )?is expected to be between \$(\(?[\d.]+\)?)(?: (million|billion))? and \$(\(?[\d.]+\)?) (million|billion), ?[^.]{0,110}?compared (?:with|to) \$(\(?[\d.]+\)?) (million|billion)", x[s.start():] if s else x); o2 = re.search(r"Operating income (?:\(loss\) )?is expected to be between \$(\(?[\d.]+\)?)(?: (million|billion))? and \$(\(?[\d.]+\)?) (million|billion)", x[s.start():] if s else x)
        a = re.search(r"Operating (income|loss) (?:increased|decreased|was|declined)[^$]{0,20}?\$([\d.]+) (million|billion) in the", x); inc = u(a[2], a[3]) * (-1 if a[1] == "loss" else 1) if a else np.nan
        lo, hi = (u(o2[1], o2[2] or o2[4]), u(o2[3], o2[4])) if o2 and f >= "2004-10" else (np.nan, np.nan); h = x[:x.find("today announced")]
        rows.append(dict(filed=f, tone=TONE[f[:7]], revenue=rev, said=gr, promise=p, profit=inc, profit_low=lo, profit_high=hi, headline=bool(re.search(r"(?i)\d+% |record|surpass|up \d+%|increased", h)), quotes=quotes(x, 0, 9000, 1)))
    c = pd.DataFrame(rows); c["growth"] = c.said.fillna((100 * (c.revenue / c.revenue.shift(4) - 1)).round(1)); c.loc[:3, "growth"] = [28, 37, 33, 36]; c["hard"] = [len(re.findall(HARD, q, re.I)) for q in c.quotes]
    c["profit beat"] = (c.profit > c.profit_high.shift(1)).where(c.profit_high.shift(1).notna() & c.profit.notna()); mid = (c.profit_low + c.profit_high) / 2; c["profit down"] = (mid < c.profit.shift(3)).where(mid.notna() & c.profit.shift(3).notna()); return finish("AMZN", c)


if __name__ == "__main__":
    x = cards(); save("AMZN", x)
    if "show" in sys.argv: show(x, ["profit beat", "profit down"])
    else: print(len(x)); print(x[["filed", "growth", "revenue", "promise", "beat", "profit", "profit_low", "profit_high", "profit beat", "tone", "hard", "headline"]].round(2).to_string())
