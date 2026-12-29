"""Microsoft's profile. 95 reports read with the returns hidden; tone set by hand. python profile_microsoft.py [show]   -> data/labels/report_cards/MSFT.csv
Microsoft's own guess, saved before looking: 'thrift' (cost discipline is praised) -> nothing, it says so for years on end."""
from cards import *

TONE = """2003-04 1|2003-07 2|2003-10 2|2004-01 2|2004-04 3|2004-07 2|2004-10 2|2005-01 2|2005-04 0|2005-07 2|2005-10 0|2006-01 1|2006-04 2|2006-07 2|2006-10 1|2007-01 2|2007-04 3|2007-07 2|2007-10 3|2008-01 3|2008-04 1|2008-07 3|2008-10 1|2009-01 0|2009-04 0|2009-07 0|2009-10 2|2010-01 3|2010-04 2|2010-07 2|2010-10 3|2011-01 2|2011-04 2|2011-07 2|2011-10 1|2012-01 1|2012-04 2|2012-07 1|2012-10 0|2013-01 1|2013-04 1|2013-07 0|2013-10 1|2014-01 2|2014-04 1|2014-07 2|2014-10 2|2015-01 0|2015-04 1|2015-07 1|2015-10 1|2016-01 1|2016-04 1|2016-07 1|2016-10 1|2017-01 1|2017-04 1|2017-07 2|2017-10 2|2018-01 2|2018-04 2|2018-07 3|2018-10 2|2019-01 2|2019-04 1|2019-07 3|2019-10 2|2020-01 1|2020-04 1|2020-07 1|2020-10 2|2021-01 1|2021-04 1|2021-07 2|2021-10 2|2022-01 1|2022-04 1|2022-07 1|2022-10 1|2023-01 0|2023-04 0|2023-07 1|2023-10 2|2024-01 1|2024-04 1|2024-07 1|2024-10 1|2025-01 0|2025-04 2|2025-07 2|2025-10 2|2026-01 2|2026-04 2|2026-07 2|2026-10 2"""
TONE = table(TONE)


def cards():
    rows = []
    for f, x in texts("MSFT", 6500).items():
        if f in ("2003-10-24", "2005-04-11", "2004-04-28") or f < "2003-04": continue
        i = re.search(r"R(?:edmond|EDMOND), Wash", x); head = x[max(0, i.start() - 400):i.start()]; head = head[head.find("Microsoft"):] if "Microsoft" in head else head; b = x[i.start():]
        r = re.search(r"(?i)revenues?[^$.]{0,130}?\$([\d.]+) ?billion", b); r = num(r[1]) if r else np.nan; g = re.search(r"(?i)(?:a |an |and )?(increased|decreased)?\s*(\d+|six)(?:%| percent) ?(increase|decline|decrease)?", b[:700])
        out = re.search(r"Revenue is expected to be (?:in the range of|between)? ?\$([\d.]+) billion (?:and|to) \$([\d.]+) billion", x[x.find("Business Outlook"):]) if "Business Outlook" in x else None; seg = x[x.find("Business Outlook"):]
        m = re.search(r"for the (?:fiscal second )?quarter ending.{0,400}?Revenue is expected to be in the range of \$([\d.]+) billion (?:and|to) \$([\d.]+) billion", seg); q = quotes(b); said = re.search(r"Revenue was \$[\d.]+ billion and (increased|decreased) (\d+)%", b)
        rows.append(dict(filed=f, said=num(said[2]) * (1 if said[1] == "increased" else -1) if said else np.nan, tone=TONE[f[:7]], revenue=r, promise=(num(m[1]) + num(m[2])) / 2 if m else np.nan, hard=len(re.findall(HARD, head + " " + q, re.I)), headline=bool(re.search(r"(?i)record|strong|surpass|tops|reaches \$60|\d+% revenue growth|solid", re.sub(r"(?i)strength", "", head))), thrift=len(re.findall(r"(?i)discipline|cost management|managing (?:our )?costs|control(?:ling)? costs|expense", q)) > 0, quotes=q, head=head[:120]))
    c = pd.DataFrame(rows); c["growth"] = (100 * (c.revenue / c.revenue.shift(4) - 1)).round(1); c["growth"] = c.said.fillna(c.growth); c.loc[:3, "growth"] = [8, 11, 6, 19]; return finish("MSFT", c)


if __name__ == "__main__":
    x = cards(); pd.set_option("display.width", 250); save("MSFT", x)
    print(x[["filed", "growth", "revenue", "promise", "beat", "tone", "hard", "headline", "thrift", "head"]].to_string() if "show" not in sys.argv else "")
    if "show" in sys.argv: show(x, ["thrift"])
