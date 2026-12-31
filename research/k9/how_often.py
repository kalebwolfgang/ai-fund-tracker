"""How often should K7 look? (Kaleb, Dec 30, 2026, 9:31pm: "are we limited to once a month, once a week, or can we do daily checking".) The same K7, its four parts looked at every 3, 6, 9, 21 (as it is), 42 and 63 trading days, always bought a day later, every start day. The past data is made every third trading day, so 3 is the closest to daily. Nothing chosen, no tuning.      python k9/how_often.py"""
exec(open("k9/base.py").read())
st = np.unique(np.diff(D)); print("days between looks in the data", st, "OFF", OFF, "same as K7", near_(build7(), K7P)); OFF0, ROW0_ = list(OFF), dict(ROW); i0 = {f: np.flatnonzero(ROW0_[f] >= 0) for f in OFF0}
print({f: (i0[f][:3].tolist(), int(np.median(np.diff(i0[f])))) for f in OFF0[:2]}); lo = min(a[0] for a in i0.values()); first = int(ROW0_[[f for f in OFF0 if i0[f][0] == lo][0]][lo])
def cad(k):
    global OFF
    OFF = list(range(k)); ROW.clear()
    for f in OFF:
        r = np.full_like(ROW0_[OFF0[0]], -1); z = np.arange(first + f, len(D), k); r[D[z][D[z] < len(r)]] = z[D[z] < len(r)]
        if f and r[lo] < 0: r[lo] = first          # everybody starts on the same day
        ROW[f] = r
    return build7()
out = []
for k in (1, 2, 3, 7, 14, 21):
    p = cad(k); r = row(p); rp = np.diff(np.log(p)); out.append((k * 3, *r)); print(f"every {k*3:2} trading days: points a year {r[8]:+5.1f} (2012-18 {r[0]:+5.1f}, 2019-26 {r[4]:+5.1f}) score {r[9]:.2f} worst 12 months {r[10]:.1f} deepest fall {r[11]:.1f}", flush=True)
pd.DataFrame(out, columns=["every_days"] + [a + b for a in ("old_", "new_", "all_") for b in ("points", "score", "worst", "fall")] + ["may_points", "may_score", "may_fall"]).round(2).to_csv("k9/how_often.csv", index=False)
