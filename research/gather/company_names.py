"""A short name for every company of the 17-year set, by one mechanical rule, so nobody picks winners by hand (Dec 28, 2026). Saves data/long/names.csv: cik, name, words, how.
Rule: the official name up to the first legal word (Inc, Corp, Holdings, Class ...), 1 to 3 words. If that leaves a very general ending (Technologies, Pharmaceuticals ...), the name without it is kept too when 5 letters or longer. Names shared by two companies are left out."""
import re
import os
import pandas as pd
LONG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "long", "")
STOP = set("inc incorporated corp corporation co company cos plc ltd limited llc lp l.p. sa nv ag se ab asa holdings holding hldgs hldg hlds group grp class cl com common stock stk new ord shs adr ads spon sponsored trust tr fd fund etf unit units wt warrant del de ny pa (de) (new) (pa) the & and".split())
GENERAL = set("""mtrs intl tech techs sys svcs hlth fincl finl pharmaceutcls pharmaceuticls thera therapeutcs semicondtr entmt communicatns bancshs technologies technology tech pharmaceuticals pharmaceutical pharma therapeutics biosciences bioscience biopharma biotherapeutics sciences systems software networks network semiconductor semiconductors energy financial bancorp bancshares bank
international industries brands medical health healthcare resources solutions services global communications entertainment interactive motors materials labs laboratories devices instruments genomics diagnostics robotics platforms""".split())
c = pd.read_csv(LONG + "companies.csv", dtype={"cik": str})
FULL = {"mtrs": "motors", "intl": "international", "sys": "systems", "svcs": "services", "hlth": "health", "tech": "technology"}
rows = []
symbols = c.groupby('cik').symbols.apply(lambda x: set(" ".join(x.dropna().astype(str)).split())).to_dict()
for cik, names in c.groupby("cik").company:
    for full in names.dropna().unique():
        w = re.findall(r"[A-Za-z0-9.&'-]+", re.sub(r"\(.*", "", str(full).replace(",", " ")))
        out = []
        for x in w:
            if x.lower().strip(".") in STOP and out:
                break
            if x.lower().strip(".") in ("the",) and not out:
                continue
            out.append(re.sub(r"[.']", "", x.lower().replace("com", "com") if not x.lower().endswith(".com") else x.lower()[:-4]))
        out = [x for x in out if x and x != "&"]
        if len(out) == 3 and "".join(x[0] for x in out).upper() in symbols[cik]:       # AMD, IBM: the first letters are the ticker too
            rows.append((cik, "".join(x[0] for x in out), "first letters"))
        if 1 <= len(out) <= 3 and len("".join(out)) >= 4:
            if out[-1] in FULL:
                rows.append((cik, " ".join(out[:-1] + [FULL[out[-1]]]), "whole"))
            rows.append((cik, " ".join(out), "whole"))
            if len(out) >= 2 and out[-1] in GENERAL and len("".join(out[:-1])) >= 5:
                rows.append((cik, " ".join(out[:-1]), "without its general word"))
d = pd.DataFrame(rows, columns=["cik", "name", "how"]).drop_duplicates(["cik", "name"])
d["name"] = d.name.str.replace(r"[^a-z0-9 ]", " ", regex=True).str.replace(r"\s+", " ", regex=True).str.strip()
d = d[((d.name.str.len() >= 4) | (d.how == 'first letters')) & ~d.name.isin(GENERAL)].drop_duplicates(["cik", "name"])
d = d[~d.name.duplicated(keep=False)]
d["words"] = d.name.str.count(" ") + 1
d = d[d.words <= 3]
d.to_csv(LONG + "names.csv", index=False)
print(len(d), "names,", d.cik.nunique(), "companies", d.words.value_counts().to_dict())
