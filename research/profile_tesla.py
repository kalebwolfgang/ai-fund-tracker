"""Tesla's profile. All quarterly letters since it went public, read with the returns hidden; tone set by hand. python profile_tesla.py [show]   -> data/labels/report_cards/TSLA.csv
Its ordinary voice is records and "on track", so: 3 = history ("turning point", "historic", "transformative"), 2 = record or strong quarter, 1 = progress, solid, busy, or a record next to an admitted delay,
0 = the quarter itself gets no praise (trouble admitted, or only the future is talked about). In October 2022 and January and April 2023 the words were in pictures, so those three have no tone.
It forecasts cars, not sales, so the forecast clues can't be measured here. Its headline is a list of facts, so no headline clue either."""
from cards import *

TONE = table("""2010-08 2|2010-11 2|2011-02 2|2011-05 2|2011-08 3|2011-11 2|2012-02 1|2012-05 1|2012-07 1|2012-11 3|2013-02 2|2013-05 3|2013-08 2|2013-11 2|2014-02 2|2014-05 2|2014-07 1|2014-11 1|2015-02 1|2015-05 2|2015-08 2|2015-11 1|2016-02 2|2016-05 2|2016-08 1|2016-10 2|2017-02 1|2017-05 1|2017-08 2|2017-11 1|2018-02 1|2018-05 1|2018-08 1|2018-10 3|2019-01 2|2019-04 0|2019-07 2|2019-10 1|2020-01 3|2020-04 1|2020-07 1|2020-10 2|2021-01 3|2021-04 2|2021-07 2|2021-10 2|2022-01 3|2022-04 2|2022-07 1|2022-10 nan|2023-01 nan|2023-04 nan|2023-07 2|2023-10 0|2024-01 1|2024-04 0|2024-07 1|2024-10 2|2025-01 2|2025-04 0|2025-07 0|2025-10 2|2026-01 1|2026-04 1|2026-07 2|2026-10 2""")
GROWTH = table("2021-01 46|2021-04 74|2021-07 98|2021-10 57|2022-01 65|2022-04 81|2022-07 42|2022-10 56|2023-01 37|2023-04 24")      # these letters give it in words, the last three from the tables a year apart


def cards():
    rows = []
    for f, x in texts("TSLA", 9000).items():
        m = re.search(r"Total revenues?[ $|]*((?:[\d,]+[ $|]+){3,6})", x); v = [num(a) for a in re.findall(r"[\d,]{3,}", m[1])] if m else []; gr = GROWTH.get(f[:7], np.nan)
        if v and f < "2019-10": gr = 100 * (v[0] / v[2] - 1) if f > "2010-12" else np.nan          # this quarter | last quarter | a year ago
        elif len(v) >= 5: gr = 100 * (v[4] / v[0] - 1)                                               # five quarters in a row
        k = re.search(r"Dear |Additional Information \d+|PALO ALTO|\d{4} Update", x); q = x[k.end() if k else 0:][:2200]
        rows.append(dict(filed=f, tone=TONE[f[:7]], growth=round(gr, 1), hard=len(re.findall(HARD, q, re.I)), headline=False, quotes=q[:600]))
    return finish("TSLA", pd.DataFrame(rows))


if __name__ == "__main__":
    x = cards(); save("TSLA", x)
    if "show" in sys.argv: show(x)
    else: print(len(x)); print(x[["filed", "growth", "tone", "hard"]].to_string())
