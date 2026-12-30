"""The slow clues the live K7 account (collector/k7.py) can't work out from daily files: made from the research files, by hand about every three months (after new company numbers and manager reports).      python k7_clues.py      after k7_today.py's working files are there
Saves data/labels/k7_clues.csv (one row a company: tech or not, places 0 to 1 among the 1,000 biggest for sales speeding up, profit up, developers' talk, money of managers in it, managers buying less selling, good money, a big takeover or not), k7_three_years.csv (how far ahead of SPY it went from each month of the last 3 years to `to`, in log points) and k7_safe.csv (the best 25 of the bank and the industry rule, in order)."""
SRCC = open("winners.py").read(); exec(SRCC[:SRCC.index("\nif __name__")]); import importlib.util, swarm_bench as sb
i = max(k for k in range(len(D)) if ON[k].sum() >= 985)          # not the very last day: the price files end on different days for each stock, on Nov 24 only 721 of the 1,000 were still in
q = int(D[i]); on = ON[i]; js = COL[i][on]; CK = [str(c).zfill(10) for c in np.array(meta["CIK"])]; lab_ = "../data/labels/"; size = pd.read_csv(lab_ + "company_size.csv", dtype={"cik": str}); co_ = pd.read_csv("../data/long/companies.csv", dtype=str).dropna(subset=["sic"]).sort_values("last").drop_duplicates("cik", keep="last").set_index("cik").sic
col = lambda x: dict(zip([CK[j] for j in js], np.asarray(x)[i][on])); fl = lambda b, n: full(b, n)
F = {"speeding": col(rel("sales speeding up")), "profit": col(rel("operating profit up, against assets")), "talk": col(BL["talk"]), "funds_in": col(fl("managers", "average weight")), "funds_buying": col(fl("managers", "all buying less selling")), "good_money": col(rel("operating profit on assets"))}
o = size[["ticker", "cik"]].copy(); o["tech"] = [int(sector(int(float(co_.get(c, 0)))) == "XLK") if c in co_.index else 0 for c in o.cik]
for k, z in F.items(): o[k] = [round(float(z[c]), 4) if c in z and np.isfinite(z[c]) else "" for c in o.cik]
nb = np.load("/tmp/lab_v1_numbers.npy", mmap_mode="r"); a1, a0 = (np.array(nb[sb.ITEMS.index(x), q]) for x in ("total_assets", "total_assets_ago")); took = {CK[j]: int(a1[j] > 1.6 * a0[j] > 0) for j in js if np.isfinite(a1[j]) and np.isfinite(a0[j])}
o["took_over"] = [took.get(c, "") for c in o.cik]          # total assets more than 60% above a year ago: no forecast jump
o["as_of"] = DATES[q]; o.to_csv(lab_ + "k7_clues.csv", index=False)
mine = {}
for j in np.flatnonzero(GONE[q] == 0): mine.setdefault(CK[j], []).append(j)
val_ = {j: int(on_) for j, on_ in zip(js, on[on])}; days_ = [q - k for k in range(756, -1, -21)]; rows = []
for t, c in zip(size.ticker, size.cik):
    z = [j for j in mine.get(c, []) if j in val_] or mine.get(c, [])
    if not z: continue
    j = z[0]; rows += [(t, DATES[d], round(float((CL[q, j] - CL[d, j]) - (LS[q] - LS[d])) * 100, 1), DATES[q]) for d in days_ if np.isfinite(CL[d, j])]
pd.DataFrame(rows, columns=["ticker", "from", "lead", "to"]).to_csv(lab_ + "k7_three_years.csv", index=False)
s_, by = [], dict(zip(size.cik, size.ticker))
for a in ("finance", "industry"):
    sp = importlib.util.spec_from_file_location(a, "swarm/" + a + ".py"); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r); P = sb.Pack(a, full=True); z = r.score(P)[max(k for k in range(len(P.D)) if str(P.dates[P.D[k]])[:10] <= str(DATES[q]))]; nm = [str(x) for x in (P.sym if hasattr(P, "sym") else P.SYM)]; ck = [str(x).zfill(10) for x in (P.cik if hasattr(P, "cik") else P.CIK)]
    for n, k in enumerate(np.argsort(-np.where(np.isfinite(z), z, -9))[:40]):
        if np.isfinite(z[k]): s_.append((a, n + 1, by.get(ck[k], ""), nm[k], round(float(z[k]), 4), DATES[q]))
pd.DataFrame(s_, columns=["rule", "place", "ticker", "name_then", "score", "as_of"]).to_csv(lab_ + "k7_safe.csv", index=False)
# what the test itself would hold on that day: to check the live code against it (collector/k7.py check)
nm = lambda sc, n: " ".join(str(SY[j]) for j in order(sc)[i][:n]); pd.DataFrame([("climb", nm(C1[0], 60), ""), ("research", nm(C2[0], 60), ""), ("recipe", nm(s, 40), round(float(h_[i]), 1)), ("votes", nm(sv, 40), round(float(hv_[i]), 1))], columns=["part", "stocks", "heat"]).assign(day=DATES[q]).to_csv(lab_ + "k7_test_lists.csv", index=False)
print(DATES[q], "companies", len(o), "tech", o.tech.sum(), {k: int((o[k] != "").sum()) for k in F}, "| three years", len(set(r[0] for r in rows)), "| safe", [(x[0][:3], x[2] or "?" + x[3]) for x in s_ if x[1] <= 12])
