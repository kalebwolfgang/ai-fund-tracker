"""How far every stock K7 can buy went ahead of SPY from each month of the last 3 years to the last complete day of the test's prices, in log points: data/labels/k7_three_years.csv, for the live "too far" rule (collector/k7.py carries it on with daily prices).      python k7_three_years.py      after k7_today.py's working files are there. Every few months.
A stock that got a new number (Sirius 2024, after ten became one) goes on where the old number stopped (Dec 30, 2026; before that it was made by k7_clues.py)."""
SRCC = open("winners.py").read(); exec(SRCC[:SRCC.index("\nif __name__")])
LATER_ = pd.read_csv("../data/long/companies.csv", dtype=str).dropna(subset=["later"]).drop_duplicates("k").set_index("k").later.to_dict(); CK = [str(LATER_.get(k, c)).split(".")[0].zfill(10) for k, c in zip(list(meta["KS"]), np.array(meta["CIK"]))]; lab_ = "../data/labels/"; END = int([x for i, x in enumerate(D) if ON[i].sum() >= 985][-1])
size = pd.concat([pd.read_csv(lab_ + f, dtype={"cik": str})[["ticker", "cik"]] for f in ("company_size.csv", "k7_more.csv")]).drop_duplicates("ticker"); size["cik"] = size.cik.str.zfill(10)
C9 = pd.read_csv("../data/long/companies.csv", dtype=str).drop_duplicates("k").set_index("k"); KS9 = list(meta["KS"]); first = [int(np.searchsorted(DATES, C9["first"].get(k, "2010"))) for k in KS9]; last = [int(np.searchsorted(DATES, C9["last"].get(k, "2010"))) for k in KS9]; sym = [str(C9.symbol.get(k, "")) for k in KS9]
of = {}
for j, k in enumerate(CK): of.setdefault(k, []).append(j)
plain = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper()); rows, none = [], []; import re
for t, c in zip(size.ticker, size.cik):
    z = [j for j in of.get(c, []) if last[j] >= END - 60]; z = [j for j in z if sym[j] == plain(t)] or z
    if not z: none.append(t); continue
    j = max(z, key=lambda j: last[j] - first[j]); up = CL[:, j] - LS
    old = [i for i in of[c] if i != j and abs(last[i] - first[j]) <= 25 and (sym[i] == sym[j] or len(of[c]) == 2)]
    for d in [END - k for k in range(756, -1, -21)]:
        v = up[END] - up[max(d, first[j])]
        if d < first[j]:
            if not old: continue          # not on the market yet
            i = old[0]; v += (CL[min(last[i], first[j]), i] - LS[min(last[i], first[j])]) - (CL[max(d, first[i]), i] - LS[max(d, first[i])])
        rows.append((t, DATES[d], round(float(v) * 100, 1), DATES[END]))
o = pd.DataFrame(rows, columns=["ticker", "from", "lead", "to"]); o.to_csv(lab_ + "k7_three_years.csv", index=False)
f = o[o["from"] <= DATES[END - 740]].set_index("ticker").lead; print(DATES[END], o.ticker.nunique(), "stocks | none:", len(none), none[:20], "| too far now:", f[f >= 150].sort_values(ascending=False).round(0).to_dict())
