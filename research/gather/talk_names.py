"""Names to look for in developers' talk, and which of them count (Dec 30, 2026, Kaleb: "fix ... developer talk"). Before, Broadcom, Dell, Adobe, NXP, SanDisk, Intuit, Snowflake, Reddit and Workday had no talk at all: their usual name wasn't on the list, or people write it small.      python research/gather/talk_names.py ask | choose
ask      SAVES data/long/talk_ask.csv: every name the news counts look for (news_names.table: SEC names, press names, today's tracker), to be counted by hn_talk.py
choose   SAVES data/long/talk_names.csv: cik, name, forms. Decided by the names alone, one rule for living and gone companies:
  several words      written with a capital half of the time or more; only those count (Applied Materials, not applied materials)
  one made-up word   (broadcom, reddit) 30% or more; small letters count too
  one everyday word  70% or more, or 45% if it is the company's whole name or the name the press uses (snowflake, intuit); only capitals count
  A name cut short (Boston for Boston Therapeutics) isn't used more than 300 times as often as the whole one. Places, people and phrases of news_names.NOT_IN_HEADLINES never count."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); LONGD = os.path.join(ROOT, "data", "long", ""); sys.path[:0] = [HERE, ROOT]
import news_names as N

# Mean something else among programmers (protocols, graphics cards, school, first names, places). Chosen from the 150 most talked-about names of 2012, 2016 and 2026, by the words alone, before any result
OTHER = set("""apache fox flutter graham aes nova oscar fermi everest talos tyler barnes cartesian mosaic descartes celsius crispr ca lion hello ctrl west western oss excel orm smtp gsm midwest cgi tpb rpc virgin avatar phoenix morgan bingo rsi manning pearl nes dsp lhc ntp noah sonic
mit alto gtx rtx phi maxwell sse nic itt ati bce deutsche nikola imax lowe lilly iac nielsen epic atlas f5 zeta""".split()) | {"palo alto", "s p", "pg e"}


def every():
    t = {q: set(v) for q, v in N.table().items()}
    for q, v in N.EXTRA.items():
        t.setdefault(q, set()).update(v)
    return {q: v for q, v in t.items() if len(q) > 1 and len(q.split()) <= 3 and q.replace(" ", "").isalnum()}


def ask():
    t = sorted(every()); pd.DataFrame({"name": t, "words": [len(q.split()) for q in t]}).to_csv(LONGD + "talk_ask.csv", index=False); print(len(t), "names")


def choose():
    t = every(); h = pd.read_csv(LONGD + "hn_talk.csv.xz"); c = h.groupby(["name", "form"]).people.sum().unstack(fill_value=0); U, L = c.Upper.to_dict(), c.lower.to_dict()
    r = pd.read_csv(LONGD + "news_rules.csv", keep_default_na=False, dtype={"name": str}); day = set(r.name[r.everyday == 1])
    n = pd.read_csv(LONGD + "names.csv", dtype=str); whole = set(zip(n.cik[n.how == "whole"], n.name[n.how == "whole"])); cut = set(zip(n.cik[n.how == "without its general word"], n.name[n.how == "without its general word"]))
    press = {N.short(q) for f in ("press_names.csv", "news_nicknames.csv") for q in pd.read_csv(LONGD + f, dtype=str).name}; z = pd.read_csv(os.path.join(ROOT, "data", "labels", "company_names.csv"), dtype=str).fillna(""); press |= {N.short(q) for q in z.name[z.tickers != ""]}
    longest = {}
    for k, q in whole: longest[k] = max(longest.get(k, 0), U.get(q, 0))
    rows = []
    for q, ks in t.items():
        u, l = U.get(q, 0), L.get(q, 0)
        if not u or q in N.NOT_IN_HEADLINES or q in OTHER: continue
        s, one, common = u / (u + l), " " not in q, q in day
        for k in ks:
            if (k, q) in cut and q not in press and u / (longest.get(k, 0) + 1) > 300: continue
            known = (k, q) in whole or q in press
            ok = s >= .5 if not one else s >= .3 if not common else s >= .7 or known and s >= .45
            if ok: rows.append((k, q, "both" if one and not common else "Upper", int(u), round(s, 2)))
    o = pd.DataFrame(rows, columns=["cik", "name", "forms", "written", "capital"]).sort_values(["cik", "written"], ascending=[True, False]); o.to_csv(LONGD + "talk_names.csv", index=False); print(len(o), "names of", o.cik.nunique(), "companies")


if __name__ == "__main__":
    {"ask": ask, "choose": choose}[sys.argv[1]]()
