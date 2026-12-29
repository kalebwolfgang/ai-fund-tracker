"""Does the earnings prediction (predict_report.py) work on companies it was not built on? Learns from the companies read before a batch, guesses the batch's own.   PYTHONPATH=. python predict_new_companies.py"""
s = open("predict_report.py").read(); exec(s[:s.index('    print("A BEATS')])
B = {"batch 2": "QCOM NOW ADBE INTU CRM".split(), "batch 3": "BRCM APP HPE NTAP CTSH ATVI ZM".split(), "batch 4": "WDC STX PSTG ADI LNKD MSI JNPR APH".split(), "batch 5": "TEL WDAY SNOW ANET KLAC SNAP EA ADSK CERN".split(),
     "batch 6": "SNPS ALTR CDNS GEN CRWD CTXS NXPI MRVL TWTR".split(), "batch 7": "VEEV TWLO SWKS XLNX TEAM FFIV FTNT".split(), "batch 8": "LLTC MCHP NET VRT DOCU TTD PINS".split(), "batch 9": "DDOG ENPH SPLK MXIM".split()}; seen = []
for name, N in B.items():
    later = [t for k, v in B.items() if list(B).index(k) > list(B).index(name) for t in v]; old = a[~a.ticker.isin(N + later)]; new = a[a.ticker.isin(N)]; out = []
    for y in range(2014, 2027):
        k = pd.concat([old[old.filed.str[:4].astype(int) < y], new[new.filed.str[:4].astype(int) == y]]); g = fit(k, F, "extra", y, y); out.append(g[g.index.isin(new.index)].dropna())
    g = pd.concat(out); q = new.loc[g.index].assign(guess=g); seen.append(q); q.name = name
for name, q in [*zip(B, seen), ("all of them", pd.concat(seen))]:
    u = q[q.guess.abs() >= q.guess.abs().quantile(.75)]; hit = lambda z: 100 * ((z.guess > 0) == (z.extra > 0)).mean()
    print(f"{name}: {len(q)} reports of {q.ticker.nunique()} companies | more or less than usual right {hit(q):.0f}%, luck as good {luck(q.guess.to_numpy(), q.extra.to_numpy()):.0f}% | surest quarter {hit(u):.0f}% of {len(u)} | off by {(q.extra - q.guess).abs().mean():.2f}, 'the same as usual' {q.extra.abs().mean():.2f} | link {q.guess.corr(q.extra, method='spearman'):+.2f}")
    print("   ", {t: f"{hit(z):.0f}% of {len(z)}" for t, z in q.groupby("ticker")})
