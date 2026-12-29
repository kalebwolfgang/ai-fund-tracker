"""Does the government know first? Federal contracts (since fiscal 2009) and FDA decisions (since 2008) as reasons to own a stock (Dec 28, 2026). SAVED TO GITHUB BEFORE ANY RUN.      python gov_fda.py fda | contracts        results: gov_fda_*.csv
NAMES by who_is_it.py, living and gone alike. KNOWN: FDA decisions 14 days later. Contracts: the month's end + 30 days, Defense + 90 (published late by rule).
FDA NUMBERS (companies with 3 or more decisions in the last 3 years): devices cleared or approved in 12 months (510k + new PMA + panel track; "devices"); against the 12 before; last 3 months against usual; devices for the price (12 months / company value); all PMA activity in 12 months for the price;
  drugs approved in 12 months for the price (new applications and new uses; careful: filed under today's owner); everything together, rank average = "FDA mix" (devices against the 12 before + devices for the price)
CONTRACT NUMBERS (companies with $5 million or more in the last 12 months): dollars in 12 months for the price; against the 12 before; last 3 months against usual; full worth of new awards in 6 months for the price; the same in 12 months; contracts' share of sales going up (dollars 12 months / value now less a year ago);
  "contract mix" = rank average of dollars for the price, dollars against the 12 before and new awards for the price
Each in ONE direction: more is better. 30 stocks (all if fewer are known, at least 10), kept while in the best 90, seven start days, 0.15% a trade. For the 1,000 biggest, and apart from that for the 1,001st to 2,000th (0.4% a trade).
VISA NUMBERS (added 10:50pm, before any run on them; gather/visas.py; companies with 10 or more certified H-1B filings in the last 12 months). KNOWN 75 days after the quarter ends. A study (Jiang, Parsons, Sun, Titman) found that companies hiring more of these workers did better.
  workers asked for in 12 months; the same for the price; for its sales; against the 12 months before; last 3 months against the same 3 a year ago; computing and science workers for the price; how well they are paid (middle wage, 12 months); "visa mix" = for the price + for its sales + against the 12 before
CHOOSE on 2012-18, JUDGE on 2019-26, and the other way round. LUCK: 200 random teams from the same known companies. FIND = ahead of SPY in both halves AND better than 95 of 100 random teams in both. As a third team: lifts the combo's score in both halves by more than 95 of 100 random ones.
AS A HELPER (a quarter as much say, unknown = the middle) in both teams of the combo: same rule against 200 made-up helpers known for the same companies.
NOT TECH? Every table shows how much of the team is tech (SIC 35, 36, 73) and the result without it."""
import glob
import sys
WHAT = sys.argv[1]; sys.argv = [sys.argv[0]] + sys.argv[2:]
from break_news import *
from who_is_it import match

LONG_ = os.path.join(HERE_, "..", "data", "long", ""); KC = {k: i for i, k in enumerate(sorted(set(CIK_)))}; ATC = np.array([KC[z] for z in CIK_]); cj = np.maximum(COL, 0)
VAL = np.load(BOX_ + "value.npy", mmap_mode="r"); V_ = np.where(ON, np.maximum(VAL[D[:, None], cj], 0), np.nan); V_ = np.where(V_ > 0, V_, np.nan)


def grid(row, cik, x):
    """Adds x to the company on the first trading day it is known; returns running sums, trading day x company."""
    g = np.zeros((N, len(KC)), np.float64); ok = (row < N); np.add.at(g, (row[ok], cik[ok]), x[ok]); return np.cumsum(g, 0)


def spread(d, m, when_, x):
    """One row per matched company; a name that fits several companies counts for each (only one of them is on the market at a time)."""
    r = [(w, KC[k], v) for n, w, v in zip(d.who.values, when_, x) for k in m.get(n, ()) if k in KC]
    a = pd.DataFrame(r, columns=["w", "k", "v"]); return grid(np.searchsorted(DATES, a.w.values.astype(str)), a.k.values, a.v.values.astype(float))


def back(g, k, late=0):
    a, b = np.maximum(D - late, 0), np.maximum(D - late - k, 0); return g[a][:, :][np.arange(len(D))[:, None], ATC[cj]] - g[b][np.arange(len(D))[:, None], ATC[cj]]


if WHAT == "fda":
    d = pd.read_csv(LONG_ + "fda.csv.xz", dtype=str); m = match(d.who.unique(), {28, 38, 80, 87, 35, 36, 20, 51, 50, 30, 73, 99, 59}); d = d[d.who.isin(m)]; t = (pd.to_datetime(d.day) + pd.Timedelta(days=14)).dt.strftime("%Y-%m-%d"); w = d.what.fillna("")
    dev = (d.kind == "510k") | ((d.kind == "pma") & (w.str.contains("new") | w.str.contains("Panel"))); pma = d.kind == "pma"; drug = (d.kind == "drug") & (w.str.startswith("ORIG") | w.str.contains("EFFICACY"))
    G = {k: spread(d[z], m, t[z], np.ones(z.sum())) for k, z in (("dev", dev), ("pma", pma), ("drug", drug), ("all", dev | pma | drug))}; known = back(G["all"], 756) >= 3
    f = {"devices": back(G["dev"], 252), "devices against the 12 months before": (back(G["dev"], 252) + 1) / (back(G["dev"], 252, 252) + 1), "devices, 3 months against usual": (back(G["dev"], 63) + .5) / (back(G["dev"], 252, 63) / 4 + .5), "devices for the price": back(G["dev"], 252) / V_,
         "PMA activity for the price": back(G["pma"], 252) / V_, "drugs for the price": np.where(back(G["drug"], 756) >= 1, back(G["drug"], 252) / V_, np.nan)}; mix = ("FDA mix", ("devices against the 12 months before", "devices for the price"))
elif WHAT == "visas":
    d = pd.concat([pd.read_csv(x) for x in sorted(glob.glob(LONG_ + "visas_*.csv.xz"))]); d = d.sort_values("workers").drop_duplicates(["who", "month"], keep="last"); m = match(d.who.unique(), loose=True); d = d[d.who.isin(m)]; print("workers matched a year", d.groupby(d.month.str[:4]).workers.sum().astype(int).to_dict())
    t = pd.Series((pd.PeriodIndex(d.month, freq="M").asfreq("Q").end_time + pd.Timedelta(days=75)).strftime("%Y-%m-%d"), index=d.index); G = {k: spread(d, m, t, d[k].values) for k in ("cases", "workers")}; G["smart"] = spread(d, m, t, (d.computer + d.science).values); w_ = d.wage.notna(); G["wn"], G["ws"] = spread(d[w_], m, t[w_], d.cases[w_].values), spread(d[w_], m, t[w_], (d.cases * d.wage)[w_].values)
    F_ = {(b, n): f for b, n, f in names()}; sv = feature(np.load(F_[("results", "sales against price")], mmap_mode="r")); y, y0 = back(G["workers"], 252), back(G["workers"], 252, 252); known = back(G["cases"], 252) >= 10; pr = y / V_
    f = {"workers": y, "workers for the price": pr, "workers for its sales": pct(pr) - sv, "against the 12 months before": (y + 5) / (y0 + 5), "3 months against a year ago": (back(G["workers"], 63) + 5) / (back(G["workers"], 63, 252) + 5), "computing and science for the price": back(G["smart"], 252) / V_, "how well paid": back(G["ws"], 252) / np.maximum(back(G["wn"], 252), 1)}; mix = ("visa mix", ("workers for the price", "workers for its sales", "against the 12 months before"))
else:
    d = pd.concat([pd.read_csv(x, dtype={"who": str, "month": str}) for x in sorted(glob.glob(LONG_ + "contracts_2*.csv.xz"))]).dropna(subset=["who", "month"]); d = d[d.month >= "2008-10"]; m = match(d.who.unique()); d = d[d.who.isin(m)]
    t = (pd.PeriodIndex(d.month, freq="M").end_time + pd.to_timedelta(np.where(d.dod.astype(str).str.lower() == "true", 90, 30), unit="D")).strftime("%Y-%m-%d"); print("contract dollars matched, billions a year:", (d.groupby(d.month.str[:4]).usd.sum() / 1e9).round().to_dict())
    U1, W1 = spread(d, m, t, d.usd.values), spread(d, m, t, d.new.values); y, y0 = back(U1, 252), back(U1, 252, 252); known = y >= 5e6; pos = lambda x: np.maximum(x, 0)
    f = {"dollars for the price": y / V_, "dollars against the 12 months before": y / np.maximum(y0, 1e6), "3 months against usual": pos(back(U1, 63)) / np.maximum(back(U1, 252, 63) / 4, 1e6), "new awards for the price, 6 months": pos(back(W1, 126)) / V_, "new awards for the price, 12 months": pos(back(W1, 252)) / V_,
         "dollars for the price going up": (y - pos(y0)) / V_}; mix = ("contract mix", ("dollars for the price", "dollars against the 12 months before", "new awards for the price, 12 months"))
f = {k: pct(np.where(known & ON & np.isfinite(x), x, np.nan)) for k, x in f.items()}; f[mix[0]] = pct(np.mean([f[k] for k in mix[1]], 0)); K = np.isfinite(f[mix[0]]); print("companies known on a usual day:", int(np.median(K.sum(1))), "in 2012", int(K[:100].sum(1).mean()), "in 2026", int(K[-60:].sum(1).mean()))
te = np.isin(SIC[cj], (35, 36, 73)); HALF = (("2012-01-03", "2019-01-01"), ("2019-01-01", "2027-01-01")); g4 = lambda p: [v for a, b in HALF for v in grade(p, a, b)]; COST_ = {} if BIG else {"cost": .004}; tm = lambda x: team(x, **COST_); s3, r3_ = tm(S), tm(RS); base = together([s3, r3_])
rnd = [np.where(K, np.random.default_rng(i).random(M)[cj], np.nan) for i in range(200)]; RN = [tm(x) for x in rnd]; r1 = np.array([g4(p) for p in RN]); r3 = np.array([g4(together([s3, r3_, p])) for p in RN]); hp = lambda x, w=.25: together([tm(pct(z) + w * np.where(np.isfinite(x), x, .5)) for z in (S, RS)]); rh = np.array([g4(hp(pct(x))) for x in rnd]); b4 = g4(base)
print("the combo", [round(float(v), 1) for v in b4], "| random teams of known companies: points %.1f (best 5%% %.1f) and %.1f (%.1f)" % (np.median(r1[:, 0]), np.quantile(r1[:, 0], .95), np.median(r1[:, 2]), np.quantile(r1[:, 2], .95))); rows = []
for k, x in f.items():
    p = tm(x); g, h3, hh, nt = g4(p), g4(together([s3, r3_, p])), g4(hp(x)), g4(tm(np.where(te, np.nan, x))); top = pct(x) > np.nanquantile(np.where(ON, x, np.nan), .9)
    rows.append((k, *g, *[(r1[:, i] < g[i]).mean() * 100 for i in (0, 2)], h3[1], h3[3], *[(r3[:, i] < h3[i]).mean() * 100 for i in (1, 3)], hh[1], hh[3], *[(rh[:, i] < hh[i]).mean() * 100 for i in (1, 3)], nt[0], nt[2], te[np.isfinite(x) & (x > .9)].mean() * 100))
o = pd.DataFrame(rows, columns=["number", "old", "old_score", "new", "new_score", "old_beats", "new_beats", "third_old", "third_new", "third_old_beats", "third_new_beats", "help_old", "help_new", "help_old_beats", "help_new_beats", "no_tech_old", "no_tech_new", "tech_share"]).round(1)
o.to_csv(os.path.join(HERE_, f"gov_fda_{WHAT}{'' if BIG else '_next'}.csv"), index=False); print(o.to_string(index=False))
