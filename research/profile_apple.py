"""Apple's own profile: how it talks in good, normal and bad quarters, and what came next (Dec 29, 2026).
Every release from April 2003 on was read by eye first; the rules below turn what was seen into something that can be counted.
  python profile_apple.py      -> data/labels/report_cards/AAPL.csv and the tables in research/profiles/AAPL.md
Everything on a card was public that evening. "Usual" always means Apple's own last 8 reports, never later ones."""
import sys
from report_map import *

num = lambda s: float(s.replace(",", "").rstrip(".")); BN = r"\$\s?([\d.,]+) (billion|million)"
TOP = r"thrilled|delighted|blown away|phenomenal|incredibly pleased|incredible quarter|couldn.t be happier|firing on all cylinders|outstanding quarter|great quarter|remarkable, record"
MID = r"\bpleased|\bproud|\bhappy|\bexcited|great new product quarter|gratified"
BAD = r"challenging|difficult|despite|in spite of|headwinds|uncertain|disappoint|adversity|volatile|downturn|visibility is low"
WHOLE = r"record (?:revenue|results|\w+ quarter results|first|second|third|fourth|september quarter revenue|march quarter revenue|june quarter)|revenues? (?:increases?|up|grows|growth|exceeds|and earnings|and eps|& earnings|hit)|total revenue grows|earnings per share triples|highest (?:quarterly )?revenue|highest .{0,20}quarter revenue|best .{0,25}quarter|most profitable quarter|earnings (?:grow|increase)|net profit increases|revenue\s*(?:&|and) (?:net income|earnings|profit)|record fourth quarter revenue|record revenue|(?:company|total company) revenue|records? for revenue|with revenue up|quarter record revenue|record for revenue"


def cards():
    d, e = releases(); a = e[(e.ticker == "AAPL") & (e.type == "EX-99.1") & (e.filed >= "2003-04")].sort_values("filed"); rows = []
    for f, t in zip(a.filed, a.text):
        x = re.sub(r"\s+", " ", t)
        if "Stock Option" in x[:150] or "Letter from Tim Cook" in x[:150]: continue
        i = x.find("today announced"); b = x[i:i + 1400]; head = re.split(r"CUPERTINO", x[:i])[0]; head = re.sub(r"^.*?(?=Apple Reports|Apple reports)", "", head); quotes = re.findall(r"[“\"]([^“”\"]{25,900})[”\"]", x[i:i + 7000]); quotes = [q for q in quotes if "Discussion and Analysis" not in q and "Adjusted Income" not in q and "Reconciliation" not in q]; ceo = quotes[0] if quotes else ""; allq = " ".join(quotes[:5])
        rev = re.search(r"(?:[Rr]evenues?|sales)(?: for the quarter)?(?: record)? (?:of|were|was|reached a four-year high of) " + BN, b); bn = lambda m: num(m[0]) * (1 if m[1] == "billion" else .001); r = bn(rev.groups())
        ago = re.search(r"compared? to (?:a )?(?:net (?:profit|loss) of [^.]{0,60}? )?revenue of " + BN, b); up = re.search(r"(up|down|an increase of|a decline of) ([\d.]+) ?(?:percent|%)", b[rev.end():rev.end() + 90])
        g = re.search(r"Looking ahead.{0,200}?revenues?.{0,60}?\$([\d.]+)(?: billion)?(?: (?:to|and) \$([\d.]+))? billion", x) or re.search(r"revenue between \$([\d.]+) billion and \$([\d.]+) billion", x)
        rows.append(dict(filed=f, headline=head.replace("Exhibit 99.1", "").strip(), revenue=r, said_growth=(num(up[2]) * (-1 if up[1] in ("down", "a decline of") else 1)) if up else (100 * (r / bn(ago.groups()) - 1) if ago else np.nan), promise=(num(g[1]) + num(g[2] or g[1])) / 2 if g else np.nan,
                         whole=bool(re.search(WHOLE, re.sub(r"(?i)(?:results )?services revenue.*?(?=$|EPS|record results)", " ", head), re.I)), mood=2 if re.search(TOP, ceo, re.I) else 1 if re.search(MID, ceo, re.I) else 0, trouble=len(re.findall(BAD, allq, re.I)), ceo=ceo))
    c = pd.DataFrame(rows); g = 100 * (c.revenue / c.revenue.shift(4) - 1); c["growth"] = c.said_growth.fillna(g).round(1); c["speed"] = (c.growth - c.growth.shift(1)).round(1)
    c["beat"] = (100 * (c.revenue / c.promise.shift(1) - 1)).round(1); c["usual_beat"] = c.beat.shift(1).rolling(8, min_periods=4).median().round(1); c["next_promised_growth"] = (100 * (c.promise / c.revenue.shift(3) - 1)).round(1)
    c.loc[c.filed == "2010-01-25", "beat"] = np.nan        # new bookkeeping rules that quarter: not comparable with the old promise
    r = returns("AAPL", c.filed.tolist()); return pd.concat([c, r.round(1)], axis=1)


if __name__ == "__main__":
    c = cards(); pd.set_option("display.width", 250); os.makedirs(ROOT + "/data/labels/report_cards", exist_ok=True); c.drop(columns=["ceo", "said_growth"]).to_csv(ROOT + "/data/labels/report_cards/AAPL.csv", index=False)
    print(c[["filed", "first_close", "growth", "beat", "usual_beat", "next_promised_growth", "whole", "mood", "trouble", "jump_vs_spy", "3m_vs_spy", "1y_vs_spy", "headline"]].assign(headline=c.headline.str[-90:]).to_string())
