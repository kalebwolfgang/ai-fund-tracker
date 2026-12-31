"""Which one-word company names can be told apart in a headline (Dec 30, 2026, Kaleb: "figure out ways to get all of the companies").      python research/gather/news_rules.py WORDS.pkl      SAVES data/long/news_rules.csv
WORDS.pkl: how often every word is in a headline since April 2013, and how often next to a money word (scan of the story lists). Decided by the word alone, the same for living and gone companies, before any result was looked at:
  a made-up word or a family name (airgas, philips): next to a money word in 30 of 100 headlines or more = counts alone (0); 20 to 30 = only in a headline with a money word (1); less = only right before a stock word (2)
  an everyday word of the dictionary (toast, sap): 35 of 100 or more = 1, else 2
(In all headlines together it is 18 of 100.) The dictionary: Webster's second and the GNU one, small letters only (pip install english-words; not needed by the weekly job, which only reads the file).
  With a second scan (WIDE.pkl: the 86 newsrooms of Dec 30, 2026, where it is 14 of 100): a word that stands next to a money word less than 0.6 times as often there means something else in those papers (NCR = Delhi, RTX = graphics cards, Gatos, Palo). It gets the stricter of the two rules; 133 words. Everything else keeps the rule of the business papers."""
import os, pickle, sys
import pandas as pd
from english_words import get_english_words_set as words
HERE = os.path.dirname(os.path.abspath(__file__)); LONGD = os.path.join(HERE, "..", "..", "data", "long", "")
low = {x for x in words(["web2"], lower=False) | words(["gcide"], lower=False) if x.islower()}
stems = lambda w: {w} | {w[:-len(e)] + a for e, a in (("s", ""), ("es", ""), ("ies", "y"), ("ing", ""), ("ing", "e"), ("ed", ""), ("ed", "e"), ("ers", "er"), ("ors", "or")) if w.endswith(e) and len(w) > len(e) + 2}
H, M, *_ = pickle.load(open(sys.argv[1], "rb")); H2, M2 = pickle.load(open(sys.argv[2], "rb"))[:2] if len(sys.argv) > 2 else (H, M); sys.path.insert(0, HERE); import news_names
rows = []
for q in sorted({x for x in news_names.table(True) if " " not in x} | {x.split()[0] for x in news_names.table(True)}):
    n, day = H[q], bool(stems(q) & low); s = M[q] / n if n else 0
    rule = (1 if s >= .35 else 2) if day else 0 if s >= .3 else 1 if s >= .2 or n < 20 else 2
    if n >= 20 and H2[q] >= 50 and M2[q] / H2[q] < .6 * s:
        z = M2[q] / H2[q]; rule = max(rule, (1 if z >= .35 else 2) if day else 0 if z >= .3 else 1 if z >= .2 else 2)
    rows.append((q, rule, int(day), n, round(s, 2)))
o = pd.DataFrame(rows, columns=["name", "rule", "everyday", "headlines", "money"]); o.to_csv(LONGD + "news_rules.csv", index=False); print(len(o), o.groupby(["everyday", "rule"]).size().to_dict())
