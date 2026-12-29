"""Broadcom's profile (Avago until 2016). Read with the returns hidden; tone set by hand. python profile_broadcom.py [show]   -> data/labels/report_cards/AVGO.csv
Buying other companies makes its growth jump (LSI 2014, Broadcom 2016, CA 2018, VMware 2023). No own guess."""
from cards import *

TONE = table("""2009-09 1|2009-12 2|2010-02 2|2010-05 2|2010-08 3|2010-12 2|2011-02 1|2011-05 1|2011-08 1|2011-12 1|2012-02 1|2012-05 1|2012-08 1|2012-11 0|2013-02 1|2013-05 1|2013-08 2|2013-12 2|2014-02 2|2014-05 2|2014-08 2|2014-12 2|2015-02 2|2015-05 1|2015-08 1|2015-12 3|2016-03 1|2016-06 1|2016-09 2|2016-12 3|2017-03 2|2017-06 2|2017-08 2|2017-12 2|2018-03 2|2018-06 2|2018-09 2|2018-12 2|2019-03 1|2019-06 0|2019-09 0|2019-12 0|2020-03 1|2020-06 1|2020-09 1|2020-12 2|2021-03 1|2021-06 2|2021-09 2|2021-12 2|2022-03 2|2022-05 2|2022-09 2|2022-12 2|2023-03 2|2023-06 1|2023-08 1|2023-12 2|2024-03 2|2024-06 2|2024-09 2|2024-12 2|2025-03 2|2025-06 2|2025-09 2|2025-12 2|2026-03 2|2026-06 3|2026-09 2""")
OUT = {"2010-08-10", "2015-05-29", "2018-01-31"}


def cards():
    rows = []
    for f, x in texts("AVGO", 5000).items():
        if f in OUT: continue
        b = x[600:] if f < "2018-07" else x; r = re.search(r"[Rr]evenue (?:was|of|from continuing operations was)(?: a record)? \$([\d.,]+) (million|billion)", b); rev = num(r[1]) * (.001 if r[2] == "million" else 1)
        p = np.nan; m = re.search(r"(?i)revenue guidance of (?:approximately )?\$([\d.]+) billion", x)
        if m and num(m[1]) < 40 and not (f == "2023-12-07" or f[:4] == "2024" and f < "2024-09"): p = num(m[1])
        k = x.find("Outlook Based"); o = x[k:k + 900] if k > 0 else ""; m = re.search(r"(?i)net revenue[ $|]*([\d,]+)M \+/-", o)
        if np.isnan(p) and m: p = num(m[1]) / 1000
        m = re.search(r"(?i)revenue (?:range )?[ $|]*([\d.]+)B ?- ?\$?([\d.]+)B", o)
        if np.isnan(p) and m: p = (num(m[1]) + num(m[2])) / 2
        m = re.search(r"(?i)(?:sequential change in net revenue|net revenue)[ |]*(up|down)?[ ]*(\d+)%? ?(?:to|-|–) ?(\d+)%", o) or re.search(r"(?i)revenue growth of ()(\d+) percent to (\d+) percent", o)
        if np.isnan(p) and m: p = rev * (1 + (num(m[2]) + num(m[3])) / 200 * (-1 if (m[1] or "").lower() == "down" else 1))
        p = {"2009-12-03": rev * .985, "2011-02-23": rev * 1.005}.get(f, np.nan if f in ("2023-12-07", "2024-03-07", "2024-06-12") else p)
        head = x[:700]; q = quotes(x, 0, 9000, 5); rows.append(dict(filed=f, tone=TONE[f[:7]], revenue=rev, promise=p, hard=len(re.findall(HARD, q, re.I)), headline=bool(re.search(r"(?i)revenue[^•]{0,60}(?:up|increase)[^•]{0,20}(?:percent|%)|record", head)), said=(lambda z: num(z[2]) * (-1 if z[1] in ("down", "decrease") else 1) if z else np.nan)(re.search(r"(?i)(up|down|increase|decrease)(?: of)? ([\d.]+) ?(?:percent|%) (?:from|compared with) (?:the )?(?:same quarter last year|prior year period|Q\d last year|the prior year)", x)), look=o[80:260]))
    c = pd.DataFrame(rows); g = 100 * (c.revenue / c.revenue.shift(4) - 1); c["growth"] = c.said.fillna(g).round(1); return finish("AVGO", c)


if __name__ == "__main__":
    x = cards(); save("AVGO", x.drop(columns="look"))
    if "show" in sys.argv: show(x)
    else: print(len(x)); print(x[["filed", "growth", "revenue", "promise", "beat", "tone", "hard", "headline", "look"]].round(3).assign(look=lambda z: z.look.where(z.promise.isna(), "").str[-150:]).to_string())
