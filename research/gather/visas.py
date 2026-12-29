"""Who asks to hire skilled workers from abroad: the Labor Department's H-1B files (LCA), by employer and month since fiscal 2008 (Dec 28, 2026).      python research/gather/visas.py list | get [part of 4]
Public and free (dol.gov, Office of Foreign Labor Certification, disclosure data). Messy: another layout nearly every year, names as each lawyer typed them. SAVES data/long/visas_N.csv.xz: who, month (of the decision), file (fiscal year of the file), cases, workers, computer, science (workers in computing; in engineering and science), wage (middle, a year), later "new" where given.
Only certified ones. Names kept: those that start like a company in data/long/companies.csv."""
import os
import re
import subprocess
import sys

import pandas as pd
import requests

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); sys.path[:0] = [ROOT, os.path.dirname(os.path.abspath(__file__))]; OUT = os.path.join(ROOT, "data", "long", "")
UA = {"User-Agent": "Mozilla/5.0 (compatible; ai-fund-tracker/1.0; +https://github.com/kalebwolfgang/ai-fund-tracker; research, one-time)"}; PAGE = "https://www.dol.gov/agencies/eta/foreign-labor/performance"


def links():
    t = requests.get(PAGE, headers=UA, timeout=60).text; u = sorted(set(re.findall(r'href="([^"]+\.(?:xlsx|xls|zip|csv|mdb))"', t, re.I))); u = [x if x.startswith("http") else "https://www.dol.gov" + x for x in u]
    return [x for x in u if re.search(r"LCA|H-?1B|H_1B", x, re.I) and not re.search(r"H-?2|PERM|PW|record|layout|appendix|worksite|addendum|CW", x.split("/")[-1], re.I)], u


def pick(cols, *pats, no=None):
    for p in pats:
        for c in cols:
            if re.fullmatch(p, c, re.I) and not (no and re.search(no, c, re.I)):
                return c
    return None


def one(url, mine, core_name):
    from python_calamine import CalamineWorkbook
    f = "a" + os.path.splitext(url)[1]; r = requests.get(url, headers=UA, timeout=900); r.raise_for_status(); open(f, "wb").write(r.content); parts = []
    def sheets():
        try:
            for s in CalamineWorkbook.from_path(f).sheet_names:
                yield s, CalamineWorkbook.from_path(f).get_sheet_by_name(s).to_python()
        except Exception as e:                                   # fiscal 2019 says it has 172 million cells: read it row by row
            print("   slow way:", repr(e)[:120], flush=True); import openpyxl
            for w in openpyxl.load_workbook(f, read_only=True).worksheets:
                w.reset_dimensions(); rows = []
                for r in w.iter_rows(values_only=True):
                    if not any(x is not None for x in r[:12]):
                        break
                    rows.append(["" if x is None else x for x in r])
                n = len(rows[0]) if rows else 0; yield w.title, [(r + [""] * n)[:n] for r in rows]
    for s, rows in sheets():
        if len(rows) < 1000:
            continue
        head = [re.sub(r"\W+", "_", str(x)).strip("_") for x in rows[0]]; d = pd.DataFrame(rows[1:], columns=head); del rows; c = list(d.columns)
        who, st = pick(c, "EMPLOYER_NAME", "LCA_CASE_EMPLOYER_NAME", "NAME", "EMPLOYER_LEGAL_BUSINESS_NAME"), pick(c, "CASE_STATUS", "STATUS", "APPROVAL_STATUS"); day = pick(c, "DECISION_DATE", "Decision_Date", "DOL_DECISION_DATE", "CERTIFIED_BEGIN_DATE"); sub = pick(c, "RECEIVED_DATE", "CASE_SUBMITTED", "LCA_CASE_SUBMIT", "SUBMITTED_DATE")
        soc, num = pick(c, "SOC_CODE", "LCA_CASE_SOC_CODE", "OCCUPATIONAL_CODE", "JOB_CODE"), pick(c, "TOTAL_WORKERS", "TOTAL_WORKER_POSITIONS", "TOTAL_WORKERS_.*", "NBR_IMMIGRANTS"); wage = pick(c, "WAGE_RATE_OF_PAY_FROM.*", "LCA_CASE_WAGE_RATE_FROM", "WAGE_RATE_OF_PAY", "PW_1", "WAGE_RATE_1", "WAGE_RATE_FROM.*"); new = pick(c, "NEW_EMPLOYMENT")
        print("   ", s, len(d), dict(who=who, st=st, day=day, sub=sub, soc=soc, num=num, wage=wage, new=new), "" if who and day else c, flush=True)
        if not (who and day):
            continue
        d = d[d[st].astype(str).str.upper().str.startswith("CERTIFIED")] if st else d; x = pd.DataFrame({"who": d[who].astype(str).str.strip().str.upper()}); t = pd.to_datetime(d[day], errors="coerce"); x["month"] = t.dt.strftime("%Y-%m")
        n = lambda k: pd.to_numeric(d[k], errors="coerce") if k else pd.Series(1., index=d.index); x["workers"] = n(num).fillna(1).clip(1, 100); x["new"] = n(new).fillna(0).clip(0, 100) if new else 0
        g = d[soc].astype(str).str[:3] if soc else pd.Series("", index=d.index); x["computer"] = x.workers.where(g.str.startswith("15") | g.str.match(r"0[3]\d"), 0); x["science"] = x.workers.where(g.str[:2].isin(["17", "19"]) | g.str.match(r"0[0124]\d"), 0)
        w = pd.to_numeric(d[wage].astype(str).str.replace(r"[^0-9.].*$", "", regex=True), errors="coerce") if wage else pd.Series(float("nan"), index=d.index); x["wage"] = w.where(w > 20000, w * 2080).where(lambda v: v.between(20000, 1e6)); first = {q: core_name(q.replace("&", " ")).split(" ")[0] for q in x.who.unique()}
        x = x[x.who.map(first).isin(mine)].dropna(subset=["month"]); parts.append(x.groupby(["who", "month"]).agg(cases=("workers", "size"), workers=("workers", "sum"), new=("new", "sum"), computer=("computer", "sum"), science=("science", "sum"), wage=("wage", "median")).reset_index())
    return pd.concat(parts) if parts else None


if __name__ == "__main__":
    lca, every = links(); print(len(every), "files on the page,", len(lca), "of them H-1B"); [print(" ", x) for x in (lca if sys.argv[1] == "get" else every)]
    if sys.argv[1] == "get":
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "python-calamine", "openpyxl"], check=True); from collector.headlines import core_name; from contracts_long import mine; k = sys.argv[2]; out = []
        for u in (lca[int(k)::4] if k.isdigit() else [x for x in lca if k in x]):
            print(u, flush=True)
            try:
                x = one(u, mine, core_name)
                if x is not None:
                    m = re.search(r"(?:FY|_|Data)[ _-]?(20\d\d|\d\d)", u.split("/")[-1], re.I); out.append(x.assign(file=u.split("/")[-1]))
            except Exception as e:
                print("  FAILED", repr(e)[:300], flush=True)
        d = pd.concat(out); d["wage"] = d.wage.round(); d.sort_values(["who", "month"]).to_csv(OUT + f"visas_{k}.csv.xz", index=False); print(len(d), d.month.min(), d.month.max(), d.groupby("file").workers.sum())
