"""Alphabet's own profile (Dec 29, 2026). All 89 releases since it went public were read by eye WITHOUT the stock's returns next to them.
  python profile_alphabet.py      -> data/labels/report_cards/GOOGL.csv

GUESSES WRITTEN DOWN BEFORE LOOKING AT ANY RETURN (from reading only):
  1. thrift: when it talks about discipline, care, efficiency, its cost base -> the stock does BETTER after
  2. spend:  when it talks about investing heavily or aggressively            -> the stock does WORSE after
  3. tone:   the word for the quarter gets weaker than its last four          -> WORSE after
  4. cushion: growth is shown without currency, or no growth % is given at all in the quotes, or hard times are blamed -> business slows further
  5. margin: profit per dollar of sales falls against a year ago              -> WORSE after
  6. slower: sales growth drops 5 points or more below its last four          -> WORSE after
"Usual" always means its own last 4 reports, never later ones."""
from report_map import *

num = lambda s: float(s.replace(",", "")); A3 = r"terrific|exceptional|excellent|tremendous|extraordinary|stellar|standout|phenomenal|impressive"; A2 = r"\bgreat (?:quarter|third quarter|second|performance)|another great|great year|very strong|really strong|\bstrong\b|very good|very well|very pleased|extremely pleased"; A1 = r"\bgood\b|\bsolid\b|\bhealthy\b|\bpleased\b|performed well|resilien|robust"
THRIFT = r"disciplin|contained costs|manage expenses|great care|(?<!cost-)efficien|responsibl[ye]|re-?engineer|cost (?:structure|base)|judicious|sharpen|realign resources|careful"
SPEND = r"invest(?:ing|ment|ments)?(?: \w+)? (?:heavily|aggressively|significantly)|heavy investment|aggressive investment|continue to invest significantly|(?:increasing|expect).{0,60}capital expenditures|expect to invest"
HARD = r"challeng|difficult|despite|downturn|recession|headwind|uncertain|slowdown|poor state|affected by|economic environment|unclear"


# How the quarter itself was called, set by hand from reading (3 terrific, exceptional ... 2 strong, great ... 1 good, solid, healthy, robust, pleased ... 0 no word for it, or a slowdown admitted)
TONE = """2004-10 2|2005-02 3|2005-04 2|2005-07 3|2005-10 3|2006-01 3|2006-04 3|2006-07 3|2006-10 1|2007-01 3|2007-04 2|2007-07 1|2007-10 3|2008-01 2|2008-04 2|2008-07 2|2008-10 1|2009-01 1|2009-04 1|2009-07 2|2009-10 2|2010-01 3|2010-04 2|2010-07 2|2010-10 3|2011-01 3|2011-04 2|2011-07 2|2011-10 2|2012-01 2|2012-04 2|2012-07 2|2012-10 0|2013-01 2|2013-04 2|2013-07 2|2013-10 2|2014-01 2|2014-04 2|2014-07 2|2014-10 2|2015-01 0|2015-04 1|2015-07 2|2015-10 1|2016-02 2|2016-04 3|2016-07 3|2016-10 2|2017-01 3|2017-04 3|2017-07 2|2017-10 3|2018-02 2|2018-04 2|2018-07 2|2018-10 1|2019-02 2|2019-04 1|2019-07 2|2019-10 2|2020-02 2|2020-04 0|2020-07 0|2020-10 2|2021-02 2|2021-04 2|2021-07 2|2021-10 2|2022-02 2|2022-04 2|2022-07 1|2022-10 1|2023-02 0|2023-04 1|2023-07 2|2023-10 1|2024-01 2|2024-04 2|2024-07 2|2024-10 3|2025-02 2|2025-04 2|2025-07 3|2025-10 3|2026-02 3|2026-04 3|2026-07 3|2026-10 2"""
TONE = {k: int(v) for k, v in (x.split() for x in TONE.split("|"))}; GROWTH = {"2015-01-29": 15.0}          # said the full year's 19% first
MARGIN = {"2017-07-24": (26, 28), "2018-07-23": (24, 26), "2018-02-01": (24, 25), "2019-02-04": (21, 24), "2019-04-29": (23, 25), "2019-07-25": (24, 25), "2020-04-28": (19, 23)}          # without the European fines


def cards():
    d, e = releases(); a = e[(e.ticker == "GOOGL") & (e.n > 15000)].sort_values(["filed", "type"]).drop_duplicates("filed"); rows = []
    for f, t in zip(a.filed, a.text):
        x = re.sub(r"\s+", " ", t); i = x.find("today announced"); b = x[i:]; cut = re.search(r"Financial (?:Summary|Highlights)|financial highlights|Expanded revenue disclosures|New reporting segment|In addition, Google has also announced", b); q = b[:cut.start()] if cut else b[:1500]; quotes = " ".join(re.findall(r"[“\"]([^“”\"]{25,2500})[”\"]", b[:9000 if f < "2005-03" else max(len(q), 300) + 10]))
        m = re.search(r"(?:Increase|Change|Increase \(decrease\)) in (?:consolidated )?revenues year over year(?:\s*\(\d\))?[ |]*\(?-?[\d.]+\)?[ |]*%[ |]*(\()?([\d.]+)", b); g = np.nan
        if m: g = num(m[2]) * (-1 if m[1] else 1)
        else:
            m = re.search(r"(?:up|an increase of) (\d+)(?:%| percent)", b); g = num(m[1]) if m else np.nan
        mm = re.search(r"(?:GAAP )?[Oo]perating margin(?:\s*\(\d\))*[ |]*(\d+)[ |]*%[ |]*(\d+)[ |]*%", b); mn, ma = (num(mm[2]), num(mm[1])) if mm else (np.nan, np.nan)
        if not mm:
            mm = re.search(r"GAAP operating income (?:for|in) the .{0,60}? was \$[\d.]+ [mb]illion, or ([\d.]+)% of revenues", b); mn = num(mm[1]) if mm else np.nan
        g = GROWTH.get(f, g); mn, ma = MARGIN.get(f, (mn, ma)); guess = 3 if re.search(A3, quotes, re.I) else 2 if re.search(A2, quotes, re.I) else 1 if re.search(A1, quotes, re.I) else 0
        rows.append(dict(filed=f, growth=g, margin=mn, margin_said_ago=ma, tone=TONE[f[:7]], tone_by_rule=guess, thrift=len(re.findall(THRIFT, quotes, re.I)), spend=len(re.findall(SPEND, quotes, re.I)), hard=len(re.findall(HARD, quotes, re.I)), no_percent=not re.search(r"\d ?%", quotes), currency=bool(re.search(r"currency|foreign exchange", quotes, re.I)), letters=len(quotes), quotes=quotes))
    c = pd.DataFrame(rows); c["margin_change"] = c.margin - c.margin_said_ago.fillna(c.margin.shift(4)); c["growth_usual"] = c.growth.shift(1).rolling(4, min_periods=3).mean().round(1); c["slower"] = c.growth - c.growth_usual; c["tone_usual"] = c.tone.shift(1).rolling(4, min_periods=3).mean(); c["tone_change"] = c.tone - c.tone_usual; c["cushion"] = ((c.hard > 0).astype(int) + c.currency + (c.no_percent & (c.filed > "2008-06"))).astype(int)
    return c


if __name__ == "__main__":
    c = cards(); r = returns("GOOGL", c.filed.tolist()).round(1); x = pd.concat([c, r], axis=1); os.makedirs(ROOT + "/data/labels/report_cards", exist_ok=True); x.drop(columns=["quotes"]).round(2).to_csv(ROOT + "/data/labels/report_cards/GOOGL.csv", index=False)
    R = ["jump_vs_spy", "3m_vs_spy", "1y_vs_spy"]; k = lambda v: v < 0; w = (x.tone_change < 0).where(x.tone_change.notna()); era = np.where(x.filed < "2010", "2004-09", np.where(x.filed < "2015-06", "2010-15", np.where(x.filed < "2020", "2015-19", "2020-26")))
    for n, m in (("thrift", x.thrift > 0), ("spend", x.spend > 0), ("tone weaker", w), ("cushion", x.cushion > 0), ("margin down", (x.margin_change <= -1).where(x.margin_change.notna())), ("slower", (x.slower <= -5).where(x.slower.notna()))):
        print(n); print(x.groupby(m)[R].agg(["count", "mean"]).round(1).to_string())
    print(x.groupby([era, w])["1y_vs_spy"].agg(["count", "mean"]).round(1).to_string())
