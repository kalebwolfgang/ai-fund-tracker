"""Meta's profile (Facebook until 2021). All reports since it went public, read with the returns hidden; tone set by hand. python profile_meta.py [show]   -> data/labels/report_cards/META.csv
Like Google it has one word for the quarter: great (3), strong (2), good / solid / growing quickly (1), none (0). So the same guess as for Google, made before looking: weaker word -> better next year."""
from cards import *

TONE = table("""2012-07 0|2012-10 0|2013-01 1|2013-05 1|2013-07 2|2013-10 2|2014-01 3|2014-04 3|2014-07 1|2014-10 2|2015-01 0|2015-04 2|2015-07 2|2015-11 1|2016-01 3|2016-04 3|2016-07 1|2016-11 1|2017-02 1|2017-05 1|2017-07 1|2017-11 1|2018-01 1|2018-04 2|2018-07 1|2018-10 1|2019-01 0|2019-04 1|2019-07 2|2019-10 1|2020-01 2|2020-04 0|2020-07 0|2020-10 2|2021-01 2|2021-04 2|2021-07 2|2021-10 1|2022-02 1|2022-04 0|2022-07 0|2022-10 0|2023-02 0|2023-04 1|2023-07 1|2023-10 1|2024-02 1|2024-04 1|2024-07 2|2024-10 1|2025-01 0|2025-04 2|2025-07 2|2025-10 2|2026-01 2|2026-04 2|2026-07 1|2026-10 2""")


FILL = {"2015-07-29": (4.042, 39), "2015-11-04": (4.501, 41), "2016-01-27": (5.841, 52), "2016-04-27": (5.382, 52)}      # the table reads badly; taken from the year-ago column a year later


def cards():
    rows = []
    for f, x in texts("META", 5000).items():
        b = x[250:]; m = re.search(r"[Tt]otal [Rr]evenue[ $|]*([\d,]+)[ $|]*([\d,]+)[ |]*(\(?\d+)[ |]*\)?[ |]*%", b) or re.search(r"Revenue[ $|]*([\d,]+)[ $|]*([\d,]+)[ |]*(\(?\d+)[ |]*\)?[ |]*%", b); t = re.search(r"[Rr]evenue (?:for the \w+ quarter(?: of \d{4})? totaled|was) \$([\d.]+) (billion|million), an? (increase|decrease) of (\d+)%", x); rev = gr = np.nan
        if t: rev, gr = num(t[1]) * (1 if t[2] == "billion" else .001), num(t[4]) * (1 if t[3] == "increase" else -1)
        elif m: rev = num(m[1]) / 1000; gr = 100 * (rev / (num(m[2]) / 1000) - 1)
        if f in FILL: rev, gr = FILL[f]
        s = re.search(r"total revenue to be in (?:the|a) range of \$([\d.]+)(?: billion)?(?: ?- ?| to )\$?([\d.]+) billion", x); q = quotes(x, 0, 6000, 3)
        rows.append(dict(filed=f, tone=TONE[f[:7]], revenue=rev, growth=round(gr, 1), promise=(num(s[1]) + num(s[2])) / 2 if s else np.nan, hard=len(re.findall(HARD, q, re.I)), headline=False, quotes=q))
    return finish("META", pd.DataFrame(rows))


if __name__ == "__main__":
    x = cards(); save("META", x)
    if "show" in sys.argv: show(x)
    else: print(len(x)); print(x[["filed", "growth", "revenue", "promise", "beat", "tone", "hard"]].round(2).to_string())
