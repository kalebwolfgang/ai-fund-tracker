"""Every bucket of data that knows something about single stocks, scored the same way (Dec 28, 2026). THE LIST OF NUMBERS BELOW WAS SAVED TO GITHUB BEFORE ANY RUN.
   cd research && python all_buckets.py features      works out about 130 numbers for the 4,000 biggest stocks, every 21 trading days, using only what was public
   python all_buckets.py singles                      each number alone                      results: all_buckets_singles.csv
   python all_buckets.py best                         the most each bucket can tell          results: all_buckets_best.csv
(Insiders were also tested event by event in bucket_insiders.py. The Fed, ETF holdings and our own trends are in market_buckets.py.)

SINGLES. Every 21 days the stocks are ranked by the number. LINK = the correlation between that rank and the rank of the later return against similar stocks (same size and same last year; for prices only the same size), averaged over
the months. 0 = no link, 1 = perfect; 0.03 to 0.05 held for years is good. TOP and BOTTOM = what the highest and lowest tenth made more or less than all the ranked stocks. SURE is a t-value with overlapping months allowed for.
A number COUNTS when the link points the same way in both halves of its history with SURE of 2 or more in each, and beats the best of 200 made-up numbers.

BEST. For each bucket a learner (many small decision trees, so it also finds bends and combinations) gets all the bucket's numbers, learns ONLY from the years before, and predicts the next year, year after year. What it finds
in years it never saw is about the most that the bucket can tell with this data. The same learner on scrambled numbers shows what luck gives. This is for finding out; nothing of it runs in the daily process.
"""
import glob
import sys

from signal_lab import *

OUTSIDE = os.path.join(HERE, "..", "data", "outside", "")
SHORT = "/home/claude/short-data/data/"
DAYS = np.arange(252, N - 6, 21)
BOX = CACHE.replace(".pkl", "_features")
at = lambda x: np.asarray(x)[DAYS]


def ranks(x):
    """0 to 1 among the stocks of the lab that day, as float32."""
    return pd.DataFrame(np.where(CELL[DAYS] >= 0, x, np.nan)).rank(axis=1, pct=True).values.astype(np.float32)


def keep(bucket, name, x):
    os.makedirs(BOX, exist_ok=True)
    x = np.asarray(x, np.float32)
    x[~np.isfinite(x)] = np.nan
    np.save(f"{BOX}/{bucket}__{name}.npy", ranks(x if len(x) == len(DAYS) else x[DAYS]))


by_sym = {}
plain = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper())
for j, (a, b) in enumerate(zip(CO.symbol, CO.symbols)):
    for s in {plain(q) for q in str(b).split()} | {plain(a)}:
        by_sym.setdefault(s, []).append(j)


def cols_of(sym, t):
    """The column of a ticker on a day (the one that had a price then), -1 if none."""
    t = np.minimum(np.asarray(t), N - 1)
    out = np.full(len(t), -1)
    for s, i in pd.Series(np.arange(len(t))).groupby(pd.Series(np.asarray(sym)).map(plain).values):
        for j in by_sym.get(s, []):
            q = i.values[(out[i.values] < 0)]
            out[q[CELL[t[q], j] >= 0]] = j
    return out


def rolling(t, j, v, days):
    """Sum of v over the last so many trading days, at each sample day."""
    ok = (j >= 0) & (t < N)
    x = np.zeros((N + 1, M), np.float32)
    np.add.at(x, (t[ok], j[ok]), v[ok])
    x = np.cumsum(x, 0, dtype=np.float64)
    return (x[DAYS] - x[np.maximum(DAYS - days, 0)]).astype(np.float32)


def prices():
    cum = np.cumsum(LR, 0, dtype=np.float64).astype(np.float32)
    back = lambda k, s=0: cum[DAYS - s] - cum[np.maximum(DAYS - k, 0)]
    f = {f"last {n}": back(k) for n, k in (("week", 5), ("month", 21), ("3 months", 63), ("6 months", 126), ("year", 252))}
    f["year without the last month"], f["half year without the last month"] = back(252, 21), back(126, 21)
    f["years 2 to 5"] = np.where(DAYS[:, None] >= 1260, cum[np.maximum(DAYS - 252, 0)] - cum[np.maximum(DAYS - 1260, 0)], np.nan)
    win = lambda k: ((d, LR[d - k + 1:d + 1]) for d in DAYS)
    f["bumps, month"] = np.stack([w.std(0) for _, w in win(21)]); f["bumps, year"] = np.stack([w.std(0) for _, w in win(252)])
    f["bumps now against usual"] = f["bumps, month"] / f["bumps, year"]
    f["best day of the month"], f["worst day of the month"] = np.stack([w.max(0) for _, w in win(21)]), np.stack([w.min(0) for _, w in win(21)])
    f["steady climb"] = back(252, 21) / f["bumps, year"]
    f["days up, half year"] = np.stack([(w > 0).mean(0) for _, w in win(126)])
    f["big jumps up, 3 months"], f["big drops, 3 months"] = np.stack([(w > .1).sum(0) for _, w in win(63)]), np.stack([(w < -.1).sum(0) for _, w in win(63)])
    for k in (20, 50, 200):
        f[f"above its {k} days"] = np.stack([cum[d] - cum[d - k + 1:d + 1].mean(0) for d in DAYS])
    f["below its one-year high"], f["above its one-year low"] = np.stack([cum[d] - cum[d - 251:d + 1].max(0) for d in DAYS]), np.stack([cum[d] - cum[d - 251:d + 1].min(0) for d in DAYS])
    f["moves with the market"] = np.stack([(w * (SPY[d - 251:d + 1] - SPY[d - 251:d + 1].mean())[:, None]).mean(0) for d, w in win(252)])
    f["years on the market"] = np.cumsum(np.isfinite(PRICE), 0)[DAYS]
    f["price of one share"] = PRICE[DAYS]
    same = np.zeros((len(DAYS), M), np.float32); n = 0
    for y in (1, 2, 3, 4, 5):                    # how it did in the coming month of earlier years
        a = DAYS - 252 * y
        ok = a >= 0
        same[ok] += cum[a[ok] + 21] - cum[a[ok]]
    f["same month in earlier years"] = np.where(DAYS[:, None] >= 504, same, np.nan)
    ind, ind3 = CO.sic.fillna(0).astype(int).values // 100, CO.sic.fillna(0).astype(int).values // 10
    for n, k in (("month", 21), ("half year", 126), ("year", 252)):
        d = pd.DataFrame(np.where(CELL[DAYS] >= 0, back(k), np.nan)).T
        m = d.groupby(ind3).transform("median").where(d.groupby(ind3).transform("count") >= 5).T.values
        f[f"its industry, {n}"], f[f"against its industry, {n}"] = m, back(k) - m
    for n, x in f.items():
        keep("prices", n, np.where(CELL[DAYS] >= 0, x, np.nan))


def results():
    T = table(); g = lambda k: np.array(T[k][DAYS], np.float32)
    V = value()[DAYS]
    A, Rv, NI, OI, CF, RD = g("total_assets"), g("revenue"), g("net_income"), g("operating_income"), g("operating_cash_flow"), g("research_and_development")
    z0 = lambda x: np.nan_to_num(np.abs(x))
    known = np.where(np.isfinite(NI) | np.isfinite(CF), 1, np.nan)
    GP = np.where(np.isfinite(g("gross_profit")), g("gross_profit"), Rv - g("cost_of_revenue"))
    B = np.where(np.isfinite(g("common_equity")), g("common_equity"), g("total_equity"))
    cap = z0(g("capital_expenditure"))
    firm = V + z0(g("long_term_debt")) - z0(g("cash_and_equivalents"))
    qR, qRa, qB, qBa = g("q_revenue"), g("q_revenue_ago"), g("q_revenue_before"), g("q_revenue_before_ago")
    f = {"profit against price": NI / V, "cash against price": CF / V, "free cash against price": (CF - cap) / V, "operating profit against the whole firm": np.where(firm > 0, OI / firm, np.nan), "sales against price": Rv / V, "book against price": B / V,
         "gross profit against price": GP / V, "dividends against price": z0(g("dividends_paid")) * known / V, "buybacks against price": z0(g("share_repurchase")) * known / V, "new stock sold against price": z0(g("stock_issued")) * known / V,
         "cash in the bank against price": g("cash_and_equivalents") / V, "debt against price": z0(g("long_term_debt")) * known / V, "research against price": np.where(RD > 0, RD / V, np.nan), "research against sales": np.where((RD > 0) & (Rv > 1e6), RD / Rv, np.nan),
         "gross profit on assets": GP / A, "profit on assets": NI / A, "operating profit on assets": OI / A, "cash on assets": CF / A, "cash behind the profit": (CF - NI) / A, "gross margin": np.where(Rv > 1e6, GP / Rv, np.nan), "operating margin": np.where(Rv > 1e6, OI / Rv, np.nan),
         "margin up in a year": np.where((Rv > 1e6) & (g("revenue_ago") > 1e6), OI / Rv - g("operating_income_ago") / g("revenue_ago"), np.nan), "sales growth, year": Rv / g("revenue_ago"), "sales growth, quarter": qR / qRa, "sales speeding up": qR / qRa - qB / qBa,
         "profit up, against price": (g("q_net_income") - g("q_net_income_ago")) / V, "operating profit up, against assets": (g("q_operating_income") - g("q_operating_income_ago")) / A, "assets growing": A / g("total_assets_ago"), "building (spending on plants, on assets)": cap * known / A,
         "more shares than a year ago": g("shares") / g("shares_ago"), "sales on assets": Rv / A, "debt on assets": z0(g("long_term_debt")) * known / A}
    # how the stock took its newest report: against SPY, from the close before it was known to the close after
    n = NUM[(NUM.row < N - 2) & (NUM.row > 252) & NUM.form.isin(["10-K", "10-Q"])]
    jump, since = np.full((N, M), np.nan, np.float32), np.full((N, M), np.nan, np.float32)
    for c, r in zip(n.cik.values, n.row.values):
        for j in _col_of.get(c, []):
            jump[r + 1, j] = LR[r - 1:r + 2, j].sum() - np.log1p(SPY[r - 1:r + 2]).sum()
            since[r, j] = r
    since = pd.DataFrame(since).ffill().values
    f["how the stock took its newest report"] = pd.DataFrame(jump).ffill(limit=80).values[DAYS]
    f["days since its newest report"] = DAYS[:, None] - since[DAYS]
    for k, x in f.items():
        keep("results", k, x)


_col_of = {}
for j, c in enumerate(CIK):
    _col_of.setdefault(c, []).append(j)


def managers():
    h = pd.read_csv(LONG + "holders.csv.xz")
    kx = {k: j for j, k in enumerate(KS)}
    h = h[h.k.isin(kx)]
    h["j"] = h.k.map(kx)
    h = h.sort_values(["k", "quarter"])
    q = {x: i for i, x in enumerate(sorted(h.quarter.unique()))}
    h["q"] = h.quarter.map(q)
    p = h.groupby("k")
    h["before"] = np.where(p.q.shift(1) == h.q - 1, p.pickers.shift(1), np.nan)
    h["year_ago"] = np.where(p.q.shift(4) == h.q - 4, p.pickers.shift(4), np.nan)
    b = h.pickers.clip(lower=5)
    h["net"] = (h.new + h.up - h.down - h.gone) / b
    v = {"how many own it": h.pickers, "new owners": h.new / b, "owners gone": h.gone / b, "new less gone": (h.new - h.gone) / b, "raised less cut": (h.up - h.down) / b, "all buying less selling": h.net, "average weight": h.weight, "big bets": h.big / b,
         "owners, up in a quarter": h.pickers / h.before, "owners, up in a year": h.pickers / h.year_ago, "buying speeding up": h.net - np.where(p.q.shift(1) == h.q - 1, p.net.shift(1) if "net" in h else np.nan, np.nan)}
    del v["buying speeding up"]
    h["before_net"] = h.groupby("k").net.shift(1).where(h.groupby("k").q.shift(1) == h.q - 1)
    v["buying speeding up"] = h.net - h.before_net
    first = {x: day((pd.Timestamp(x) + pd.Timedelta(days=47)).strftime("%Y-%m-%d")) for x in q}
    out = {}
    for n, x in v.items():
        a = np.full((len(DAYS), M), np.nan, np.float32)
        for x_, g in h.assign(v=x).groupby("quarter"):
            s = (DAYS >= first[x_]) & (DAYS < first[x_] + 70)
            if s.any():
                a[np.ix_(s, g.j.values)] = g.v.values[None].astype(np.float32)
        out[n] = a
    out["owners for its size"] = ranks(out["how many own it"]) - ranks(value()[DAYS])
    m = pd.read_csv(os.path.join(HERE, "..", "data", "sec_funds", "moves.csv.xz"))              # mutual funds and ETFs, by the month their reports became public
    m = m[m.k.isin(kx) & (m.kind == "active")]
    m["j"] = m.k.map(kx)
    month = {f"{x // 12}-{x % 12 + 1:02}": x for x in range(MONTH[0], MONTH[-1] + 3)}
    b = m.holders.clip(lower=3)
    for n, x in {"FUNDS new less out": (m.n_new - m.n_out) / b, "FUNDS raised less cut": (m.n_up - m.n_down) / b, "FUNDS weight moved": m.pts / b, "FUNDS how many own it": m.holders}.items():
        a = np.full((len(DAYS), M), np.nan, np.float32)
        for mo, g in m.assign(v=x).groupby("mon"):
            s = MONTH[DAYS] == month.get(mo, -5) + 1        # used from the month after
            if s.any():
                a[np.ix_(s, g.j.values)] = g.v.values[None].astype(np.float32)
        out[n] = a
    for k, x in out.items():
        keep("managers", k, x)


def insiders():
    d = pd.read_csv(LONG + "insiders.csv.xz", dtype={"cik": str, "person": str})
    d = d[d.cik.isin(_col_of) & (d.usd >= 5000)]
    d["t"] = known_from(d.public, DATES)
    d = d[d.t < N]
    V = value()
    rows = [(t, j, u, c, pl, o, p) for c_, t, u, c, pl, o, p in zip(d.cik, d.t, d.usd, d.code, d.plan, d.officer, d.person) for j in _col_of[c_]]
    d = pd.DataFrame(rows, columns=["t", "j", "usd", "code", "plan", "officer", "person"])
    d["share"] = d.usd / V[d.t, d.j]
    d = d[np.isfinite(d.share)]
    d["one"] = 1.
    d["mo"] = d.t // 21
    B, S = d[d.code == "P"], d[(d.code == "S") & (d.plan == 0)]
    W = d[(d.code == "S") & (d.plan == 1)]
    r = lambda x, c, k: rolling(x.t.values, x.j.values, x[c].values.astype(np.float32), k)
    uniq = lambda x: x.drop_duplicates(["j", "person", "mo"])
    f = {}
    has = np.where(r(d, "one", 504) > 0, 1, np.nan)       # only where insiders ever trade
    for n, k in (("month", 21), ("3 months", 63), ("half year", 126), ("year", 252)):
        b, s = r(uniq(B), "one", k), r(uniq(S), "one", k)
        f[f"people buying, {n}"], f[f"people selling, {n}"], f[f"buyers less sellers, {n}"] = b * has, s * has, (b - s) * has
    for n, k in (("3 months", 63), ("year", 252)):
        f[f"dollars bought against size, {n}"], f[f"dollars sold against size, {n}"], f[f"officers buying, {n}"] = r(B, "share", k) * has, r(S, "share", k) * has, r(uniq(B[B.officer == 1]), "one", k) * has
    f["sold by a plan, half year"] = r(W, "share", 126) * has
    f["selling now against usual"] = (r(uniq(S), "one", 63) * 4 - r(uniq(S), "one", 504) / 2) * has
    for k, x in f.items():
        keep("insiders", k, x)


def congress():
    d = pd.read_csv(OUTSIDE + "officials_trades.csv.xz", low_memory=False)
    d = d[(d.form == "ptr") & (d.kind == "stock") & d.what.isin(["purchase", "buy", "sale_full", "sale_partial", "sale"]) & (d.replaced.isna() | (d.replaced == 0)) & d.ticker.notna()]
    d["t"] = known_from(d.noticed.fillna(d.filed), DATES)
    d = d[d.t < N]
    d["j"] = cols_of(d.ticker, d.t)
    d = d[d.j >= 0]
    d["one"], d["usd"], d["mo"] = 1., (d.low.astype(float) + d.high.astype(float).fillna(d.low.astype(float))) / 2, d.t // 21
    buy = d.what.isin(["purchase", "buy"])
    print("Congress", d.what.value_counts().to_dict())
    B, S = d[buy], d[~buy]
    r = lambda x, c, k: rolling(x.t.values, x.j.values, x[c].values.astype(np.float32), k)
    uniq = lambda x: x.drop_duplicates(["j", "member", "mo"])
    has = np.where((r(d, "one", 504) > 0) & (DAYS >= day("2015-01-02"))[:, None], 1, np.nan)
    f = {}
    for n, k in (("month", 21), ("3 months", 63), ("half year", 126), ("year", 252)):
        b, s = r(uniq(B), "one", k), r(uniq(S), "one", k)
        f[f"members buying, {n}"], f[f"members selling, {n}"], f[f"buyers less sellers, {n}"] = b * has, s * has, (b - s) * has
    f["dollars bought, half year"], f["dollars sold, half year"] = r(B, "usd", 126) * has, r(S, "usd", 126) * has
    f["senators buying, half year"], f["House members buying, half year"] = r(uniq(B[B.chamber == "senate"]), "one", 126) * has, r(uniq(B[B.chamber == "house"]), "one", 126) * has
    f["big buys ($50,000+), half year"] = r(B[B.low >= 50000], "one", 126) * has
    for k, x in f.items():
        keep("congress", k, x)


def against():
    sh = (np.nan_to_num(table()["shares_out"][:]) / SPLIT)                      # shares as they were counted that day
    f = {}
    if os.path.exists(SHORT):
        s = pd.concat([pd.read_csv(x, usecols=["settlementDate", "symbolCode", "currentShortPositionQuantity", "previousShortPositionQuantity", "daysToCoverQuantity", "marketClassCode", "averageDailyVolumeQuantity"], low_memory=False) for x in sorted(glob.glob(SHORT + "short_*.csv.xz"))])
        s = s[~s.marketClassCode.isin(["OTC", "OTCBB"])]
        out = {k: np.full((len(DAYS), M), np.nan, np.float32) for k in ("shorts, share of the company", "days to buy them back", "shorts, change in 2 weeks")}
        full = {}
        for d, g in s.groupby("settlementDate"):
            a = int(np.searchsorted(DATES, d, side="right")) - 1 + 10            # out about 8 business days later; 10 to be safe
            if a >= N:
                continue
            j = cols_of(g.symbolCode, np.full(len(g), a))
            ok = j >= 0
            x = np.full((3, M), np.nan)
            x[0, j[ok]] = g.currentShortPositionQuantity.values[ok] / np.where(sh[a, j[ok]] > 0, sh[a, j[ok]], np.nan)
            x[1, j[ok]] = g.daysToCoverQuantity.values[ok]
            x[2, j[ok]] = np.log(g.currentShortPositionQuantity.values[ok].clip(1) / g.previousShortPositionQuantity.values[ok].clip(1))
            full[a] = x
        days_, old = sorted(full), None
        for i, d in enumerate(DAYS):
            e = [a for a in days_ if a <= d]
            if e and d - e[-1] <= 15:
                for k, x in zip(out, full[e[-1]]):
                    out[k][i] = x
        c = out["shorts, share of the company"]
        for n, k in (("1 month", 1), ("3 months", 3), ("a year", 12)):
            out[f"shorts, change in {n}"] = np.r_[np.full((k, M), np.nan), c[k:] - c[:-k]]
        out["shorts against their usual level (year)"] = c - pd.DataFrame(c).rolling(12, min_periods=8).mean().values
        f.update({"FINRA " + k: v for k, v in out.items()})
    b = pd.concat([pd.read_csv(x) for x in sorted(glob.glob(OUTSIDE + "bets_fails_*.csv.xz"))])
    b["t"] = known_from(b.public, DATES)
    b = b[b.t < N]
    b["j"] = cols_of(b.stock, b.t)
    b = b[b.j >= 0]
    b["v"] = b.shares / np.where(sh[b.t, b.j] > 0, sh[b.t, b.j], np.nan)
    b = b[np.isfinite(b.v)]
    have = np.where((DAYS >= day("2017-09-01"))[:, None] & (CELL[DAYS] >= 0), 1, np.nan)
    f["failed deliveries, month"] = rolling(b.t.values, b.j.values, b.v.values.astype(np.float32), 21) * have
    f["failed deliveries, half year"] = rolling(b.t.values, b.j.values, b.v.values.astype(np.float32), 126) * have
    f["failed deliveries now against usual"] = f["failed deliveries, month"] - f["failed deliveries, half year"] / 6
    u = pd.read_csv(OUTSIDE + "bets_funds.csv.xz")
    u = u[u.usd < 0]
    u["t"] = known_from(u.public, DATES)
    u = u[u.t < N]
    u["j"] = cols_of(u.stock, u.t)
    u = u[u.j >= 0].drop_duplicates(["t", "j", "fund"])
    u["mo"] = u.t // 63
    u = u.drop_duplicates(["mo", "j", "fund"])
    f["mutual funds short it"] = rolling(u.t.values, u.j.values, np.ones(len(u), np.float32), 63) * np.where((DAYS >= day("2020-02-03"))[:, None] & (CELL[DAYS] >= 0), 1, np.nan)
    p = pd.concat([pd.read_csv(x) for x in sorted(glob.glob(OUTSIDE + "bets_puts_*.csv.xz"))])
    p["n"] = p.groupby(["manager", "quarter"]).stock.transform("nunique")
    p = p[p.n <= 100]
    p["t"] = known_from(p.public, DATES)
    p = p[p.t < N]
    p["j"] = cols_of(p.stock, p.t)
    p = p[p.j >= 0].drop_duplicates(["manager", "quarter", "j", "side"])
    r = lambda q: rolling(q.t.values, q.j.values, np.ones(len(q), np.float32), 63)
    P, C = r(p[p.side == "put"]), r(p[p.side == "call"])
    f["managers holding puts less calls"] = np.where((P + C >= 1) & (DAYS >= day("2017-06-01"))[:, None], (P - C) / (P + C + 1), np.nan)
    f["managers holding calls"] = np.where((P + C >= 1) & (DAYS >= day("2017-06-01"))[:, None], C, np.nan)
    for k, x in f.items():
        keep("against", k, x)


def news():
    import kit
    h, d = kit.news_mentions()
    h, d = np.asarray(h, np.float32), np.asarray(d, np.float32)
    kd = np.array(kit.DATES)
    f = {}
    ch, cd = np.cumsum(h, 0), np.cumsum(d, 0)
    look = np.searchsorted(kd, np.array(DATES)[DAYS])                    # days whose stories were out before that close: up to the day before
    col = np.full((len(DAYS), kit.M), -1)
    for i, s in enumerate(DAYS):
        if kd[0] <= DATES[s]:
            col[i] = cols_of(kit.STOCKS, np.full(kit.M, s))
    def put(name, make, need):
        a = np.full((len(DAYS), M), np.nan, np.float32)
        for i, e in enumerate(look - 1):
            if e >= need and col[i].max() >= 0:
                x = make(e)
                ok = col[i] >= 0
                a[i, col[i][ok]] = x[ok]
        f[name] = a
    s = lambda c, e, k: c[e] - c[e - k]
    for n, c in (("in the headline", ch), ("named in the story", cd)):
        for m, k in (("week", 5), ("month", 21), ("3 months", 63), ("year", 250)):
            put(f"{n}, {m}", lambda e, c=c, k=k: s(c, e, k), k)
        put(f"{n}, month against its usual", lambda e, c=c: np.log((s(c, e, 21) + 1) / (s(c, e, 250) / 12 + 1)), 251)
        put(f"{n}, week against its usual", lambda e, c=c: np.log((s(c, e, 5) + 1) / (s(c, e, 125) / 25 + 1)), 126)
        put(f"{n}, 3 months against the year", lambda e, c=c: np.log((s(c, e, 63) + 1) / (s(c, e, 250) / 4 + 1)), 251)
    put("share of stories with it in the headline", lambda e: s(ch, e, 125) / (s(cd, e, 125) + 5), 126)
    for k, x in f.items():
        keep("news", k, x)


BUCKETS = {"prices": prices, "results": results, "managers": managers, "insiders": insiders, "congress": congress, "against": against, "news": news}


@saved
def size_later():
    """Later return against stocks of the same size only (for the price bucket, whose numbers are the climb itself)."""
    cum = np.cumsum(np.log1p(returns()), 0, dtype=np.float64)
    out = np.full((len(SPANS), len(DAYS), M), np.nan, np.float32)
    for i, h in enumerate(SPANS.values()):
        for a, t in enumerate(DAYS):
            if t + 1 + h < N:
                r = np.minimum(np.expm1(cum[t + 1 + h] - cum[t + 1]), 3)
                ok = (CELL[t] >= 0) & (LR[t + 1] != 0)
                c = CELL[t] // 5
                m = np.bincount(c[ok], r[ok], 10) / np.maximum(np.bincount(c[ok], minlength=10), 1)
                out[i, a, ok] = r[ok] - m[c[ok]]
    return out


def files(b):
    return {os.path.basename(p)[len(b) + 2:-4]: np.load(p) for p in sorted(glob.glob(f"{BOX}/{b}__*.npy"))}


def link(x, y):
    """Rank correlation, highest tenth and lowest tenth, for every month."""
    out = np.full((len(x), 3), np.nan)
    for t in range(len(x)):
        g = np.isfinite(x[t]) & np.isfinite(y[t])
        if g.sum() < 150:
            continue
        a, b = x[t, g], y[t, g]
        ra, rb = a.argsort(kind="stable").argsort(), b.argsort().argsort()
        if a.std() < 1e-6:
            continue
        a_ = pd.Series(a).rank().values
        out[t, 0] = np.corrcoef(a_, rb)[0, 1]
        hi, lo = np.quantile(a, .9), np.quantile(a, .1)
        top, low = a >= hi, a <= lo
        out[t, 1] = b[top].mean() - b.mean() if top.mean() < .35 else np.nan
        out[t, 2] = b[low].mean() - b.mean() if low.mean() < .35 else np.nan
    return out


def tval(m, h):
    m = m[np.isfinite(m)]
    if len(m) < 18:
        return np.nan, np.nan
    e, L = m - m.mean(), max(h // 21, 1)
    v = (e @ e + 2 * sum((1 - q / (L + 1)) * (e[q:] @ e[:-q]) for q in range(1, min(L, len(m) - 2) + 1))) / len(m)
    return m.mean(), m.mean() / np.sqrt(max(v, 1e-12) / len(m))


BIG = CELL[DAYS] // 5 >= 8


def singles():
    Y1, Y0 = np.stack([LATER[i][DAYS] for i in range(len(SPANS))]), size_later()
    g, luck = np.random.default_rng(1), []
    for z in range(200):                         # made-up numbers, half of them slow to change like real ones
        e = g.random((len(DAYS), M)).astype(np.float32)
        x = e if z % 2 else np.repeat(e[::12], 12, 0)[:len(DAYS)]
        i = 1 + z % 4
        luck.append(abs(tval(link(np.where(CELL[DAYS] >= 0, x, np.nan), Y1[i])[:, 0], list(SPANS.values())[i])[1]))
    line = max(luck)
    print(f"best SURE of 200 made-up numbers: {line:.1f}")
    rows = []
    for b in BUCKETS:
        for n, x in files(b).items():
            for i, (sn, h) in enumerate(SPANS.items()):
                Y = (Y0 if b == "prices" else Y1)[i]
                r = link(x, Y)
                ok = np.where(np.isfinite(r[:, 0]))[0]
                if len(ok) < 40:
                    continue
                mid = ok[len(ok) // 2]
                m, s = tval(r[:, 0], h); a, sa = tval(r[:mid, 0], h); c, sc = tval(r[mid:, 0], h)
                big = tval(link(np.where(BIG, x, np.nan), Y)[:, 0], h)
                rows.append(dict(bucket=b, number=n, span=sn, months=len(ok), since=DATES[DAYS[ok[0]]][:7], link=m, sure=s, link1=a, sure1=sa, link2=c, sure2=sc, big_link=big[0], big_sure=big[1], top=100 * np.nanmean(r[:, 1]), bottom=100 * np.nanmean(r[:, 2]),
                                 counts=np.sign(a) == np.sign(c) and abs(sa) >= 2 and abs(sc) >= 2 and abs(s) > line))
        print(b, "done", flush=True)
    d = pd.DataFrame(rows)
    d.round(4).to_csv(os.path.join(HERE, "all_buckets_singles.csv"), index=False)
    for b in BUCKETS:
        q = d[d.bucket == b]
        print(f"\n{b.upper()}: {q.number.nunique()} numbers, {q[q.counts].number.nunique()} count. Strongest:")
        w = q.loc[q.sure.abs().groupby(q.number).idxmax()].sort_values("sure", key=abs, ascending=False).head(9)
        for z in w.itertuples():
            print(f"  {'*' if z.counts else ' '} {z.number:44} {z.span:9} link {z.link:+.3f} (sure {z.sure:+.1f}; halves {z.link1:+.3f} {z.link2:+.3f}; biggest {z.big_link:+.3f}, {z.big_sure:+.1f})  top tenth {z.top:+.1f}%  bottom {z.bottom:+.1f}%  since {z.since}")


def best():
    from sklearn.ensemble import HistGradientBoostingRegressor
    Y1, Y0 = np.stack([LATER[i][DAYS] for i in range(len(SPANS))]), size_later()
    yr = YEAR[DAYS]
    every = {b: files(b) for b in BUCKETS}
    sets = {**{b: [b] for b in BUCKETS}, "all but prices": [b for b in BUCKETS if b != "prices"], "all seven": list(BUCKETS)}
    old = os.path.join(HERE, "all_buckets_best.csv")
    if len(sys.argv) > 2:                        # only some of them again; the others keep their rows
        sets = {k: v for k, v in sets.items() if k in sys.argv[2:]}
    out = []
    for s, bs in sets.items():
        X = {f"{b}: {n}": x for b in bs for n, x in every[b].items()}
        names = list(X)
        known = np.zeros((len(DAYS), M), np.int16)
        for x in X.values():
            known += np.isfinite(x)
        use = (CELL[DAYS] >= 0) & (known >= max(1, len(names) // 4))
        Y = (Y0 if "prices" in bs else Y1)
        for sn, i, h in (("1 month", 1, 21), ("3 months", 2, 63), ("1 year", 4, 252)):
            t, j = np.where(use & np.isfinite(Y[i]))
            if not len(t):
                continue
            F = np.stack([X[n][t, j] for n in names], 1)
            y = pd.Series(Y[i][t, j]).groupby(t).rank(pct=True).values - .5
            first = max(yr[t].min() + 3, 2013)
            res = {}
            for kind in ("real", "scrambled"):
                G = F
                if kind == "scrambled":
                    G = F.copy(); g = np.random.default_rng(5)
                    for a in np.unique(t):
                        k = np.where(t == a)[0]
                        G[k] = F[g.permutation(k)]
                P = np.full((len(DAYS), M), np.nan, np.float32)
                for Yr in range(first, 2027):
                    te = yr[t] == Yr
                    tr = DAYS[t] + 1 + h < DAYS[yr == Yr].min()             # the later return was fully known before the year began
                    if te.sum() < 500 or tr.sum() < 5000:
                        continue
                    p, ok = 0, np.array([np.isfinite(G[tr, q]).any() for q in range(G.shape[1])])      # a number that didn't exist yet in the years before is left out
                    for q in range(2):
                        p = p + HistGradientBoostingRegressor(max_iter=120, learning_rate=.05, max_leaf_nodes=12, min_samples_leaf=1500, l2_regularization=50, max_features=.5, random_state=q).fit(G[tr][:, ok], y[tr]).predict(G[te][:, ok])
                    P[t[te], j[te]] = p
                res[kind] = P
            r = link(res["real"], Y[i]); z = link(res["scrambled"], Y[i])
            big = link(np.where(BIG, res["real"], np.nan), Y[i])
            m, sure_ = tval(r[:, 0], h); bm, bs_ = tval(big[:, 0], h); zm, zs = tval(z[:, 0], h)
            tm, ts = tval(r[:, 1], h); lm, ls = tval(r[:, 2], h); bt, bts = tval(big[:, 1], h)
            ys = {int(Yr): np.nanmean(r[yr == Yr, 0]) for Yr in range(first, 2027) if np.isfinite(r[yr == Yr, 0]).any()}
            out.append(dict(bucket=s, span=sn, since=first, numbers=len(names), link=m, sure=sure_, years_right=sum(v > 0 for v in ys.values()), years=len(ys), top=tm * 100, top_sure=ts, bottom=lm * 100, bottom_sure=ls, big_link=bm, big_sure=bs_, big_top=bt * 100, big_top_sure=bts, scrambled_link=zm, scrambled_sure=zs))
            print(f"{s:16} {sn:9} since {first}: link {m:+.3f} (sure {sure_:+.1f}), right in {out[-1]['years_right']} of {len(ys)} years | top tenth {tm * 100:+.1f}% ({ts:+.1f}), bottom {lm * 100:+.1f}% ({ls:+.1f}) | 800 biggest: link {bm:+.3f} ({bs_:+.1f}), top tenth {bt * 100:+.1f}% ({bts:+.1f}) | scrambled {zm:+.3f} ({zs:+.1f})", flush=True)
    d = pd.DataFrame(out).round(4)
    if len(sys.argv) > 2 and os.path.exists(old):
        e = pd.read_csv(old)
        d = pd.concat([e[~e.bucket.isin(d.bucket)], d])
    d.to_csv(old, index=False)


if __name__ == "__main__":
    if sys.argv[1] == "features":
        for b, f in BUCKETS.items():
            if len(sys.argv) < 3 or b in sys.argv[2:]:
                f()
                print(b, len(files(b)), "numbers", flush=True)
    else:
        {"singles": singles, "best": best}[sys.argv[1]]()
