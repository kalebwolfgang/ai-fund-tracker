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
THRIFT = r"disciplin|contained costs|manage expenses|great care|efficien|responsibl[ye]|re-?engineer|cost (?:structure|base)|judicious|sharpen|realign resources|careful"
SPEND = r"invest(?:ing|ment|ments)?(?: \w+)? (?:heavily|aggressively|significantly)|heavy investment|aggressive investment|continue to invest significantly|(?:increasing|expect).{0,60}capital expenditures|expect to invest"
HARD = r"challeng|difficult|despite|downturn|recession|headwind|uncertain|slowdown|poor state|affected by|economic environment|unclear"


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
        tone = 3 if re.search(A3, quotes, re.I) else 2 if re.search(A2, quotes, re.I) else 1 if re.search(A1, quotes, re.I) else 0
        rows.append(dict(filed=f, growth=g, margin=mn, margin_said_ago=ma, tone=tone, thrift=len(re.findall(THRIFT, quotes, re.I)), spend=len(re.findall(SPEND, quotes, re.I)), hard=len(re.findall(HARD, quotes, re.I)), no_percent=not re.search(r"\d ?%", quotes), currency=bool(re.search(r"currency|foreign exchange", quotes, re.I)), letters=len(quotes), quotes=quotes))
    c = pd.DataFrame(rows); c["margin_change"] = c.margin - c.margin_said_ago.fillna(c.margin.shift(4)); c["growth_usual"] = c.growth.shift(1).rolling(4, min_periods=3).mean().round(1); c["slower"] = c.growth - c.growth_usual; c["tone_usual"] = c.tone.shift(1).rolling(4, min_periods=3).mean(); c["tone_change"] = c.tone - c.tone_usual; c["cushion"] = ((c.hard > 0).astype(int) + c.currency + (c.no_percent & (c.filed > "2008-06"))).astype(int)
    return c


if __name__ == "__main__":
    c = cards(); pd.set_option("display.width", 250); print(c.drop(columns=["quotes", "margin_said_ago"]).round(1).to_string())
