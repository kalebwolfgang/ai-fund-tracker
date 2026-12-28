"""Do good or bad headlines line up with what the stock does next? (Dec 28, 2026) WORD LISTS SAVED BEFORE THE RUN. Plain words, no AI. Only 2026 has headlines with their text (data/headlines/stories), so this is a first look, not proof.
For each stock and day: headlines about it with more good than bad words less those with more bad than good. Bought the close after the first close after the news; against similar stocks; the average of weekly averages, SURE allows for overlap."""
from all_buckets import *

GOOD = """surge surges surged soar soars soared jump jumps jumped rally rallies rallied gain gains gained rise rises rose climb climbs climbed beat beats tops topped record strong stronger growth grows boost boosts boosted upgrade upgrades upgraded
raises raised win wins won approval approved approves breakthrough profit profits expands expansion outperform bullish best buyback partnership deal success successful rebound rebounds optimism higher""".split()
BAD = """fall falls fell drop drops dropped plunge plunges plunged slump slumps slumped sink sinks sank tumble tumbles tumbled slide slides slid miss misses missed weak weaker loss losses cut cuts cutting layoffs layoff lawsuit sues sued probe investigation
recall recalls fraud downgrade downgrades downgraded warns warning warned fears concern concerns bankruptcy bankrupt default delay delays delayed halt halts halted decline declines declined worst bearish fine fined breach hack hacked crash crashes strike lower struggles struggling scandal""".split()
G, B_ = set(GOOD), set(BAD)
d = pd.concat([pd.read_csv(f, usecols=["time_utc", "headline", "companies", "outlet"], low_memory=False) for f in sorted(glob.glob(os.path.join(HERE, "..", "data", "headlines", "stories", "2026-*", "*.csv")))])
d = d[d.companies.notna()].drop_duplicates(["headline", "outlet"])
w = d.headline.astype(str).str.lower().str.findall(r"[a-z]+")
d["tone"] = np.sign([sum(x in G for x in q) - sum(x in B_ for x in q) for q in w])
ny = pd.to_datetime(d.time_utc, utc=True, format="ISO8601").dt.tz_convert("America/New_York")
d["t"] = known_from(ny.dt.strftime("%Y-%m-%d %H:%M"), DATES)
d = d.assign(one=d.companies.astype(str).str.split(r"[;,|]\s*")).explode("one")
d["one"] = d.one.str.strip()
d = d[(d.t < N - 6) & (d.one != "")].reset_index(drop=True)
# headlines name companies, not tickers (first run matched almost nothing): the project's own name list, then the plain company name
nm = pd.read_csv(os.path.join(HERE, "..", "data", "labels", "company_names.csv"))
short = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\b(inc|corp|corporation|co|company|companies|plc|ltd|limited|holdings?|group|the|class [a-c]|com|sa|nv|ag|se)\b", "", str(s).lower().replace(".com", " ")))
to = {}
name_cols = [c for c in nm.columns if nm[c].dtype == object and "tick" not in c]
tick = [c for c in nm.columns if "tick" in c][0]
for r in nm.itertuples(index=False):
    r = dict(zip(nm.columns, r))
    for c in name_cols:
        for q in str(r[c]).split(";"):
            if short(q):
                to.setdefault(short(q), r[tick])
tr = pd.read_csv(os.path.join(HERE, "..", "data", "labels", "trend_stocks.csv"))
for a, b in zip(tr.name, tr.us_ticker):
    if isinstance(b, str) and short(a):
        to.setdefault(short(a), b)
d["who"], raw = d.one, d.one
d["one"] = d.one.map(short).map(to)
print("names not found, most common:", raw[d.one.isna()].value_counts().head(12).to_dict())
d = d[d.one.notna()]
d["j"] = cols_of(d.one, d.t)
print("headlines with a company", len(d), "| matched to a stock", int((d.j >= 0).sum()), "| good", int((d.tone > 0).sum()), "bad", int((d.tone < 0).sum()), "| example", d.one.head(5).tolist())
d = d[d.j >= 0]
e = d.groupby(["t", "j"]).tone.agg(["sum", "size"]).reset_index()
out = []
for name, s in (("good headlines (net 1+)", e["sum"] >= 1), ("very good (net 3+)", e["sum"] >= 3), ("bad headlines (net 1+)", e["sum"] <= -1), ("very bad (net 3+)", e["sum"] <= -3), ("in the news, neither", e["sum"] == 0)):
    q = e[s]
    line = []
    for i, (sn, h) in enumerate(list(SPANS.items())[:3]):
        x = LATER[i, q.t.values, q.j.values]; ok = np.isfinite(x)
        k = (q.t.values // 5)[ok]
        m = pd.Series(x[ok]).groupby(k).agg(["mean", "size"]); m = m[m["size"] >= 5]["mean"].values
        def tv(m):
            if len(m) < 6: return np.nan, np.nan
            z, L = m - m.mean(), max(h // 5, 1)
            v = (z @ z + 2 * sum((1 - a / (L + 1)) * (z[a:] @ z[:-a]) for a in range(1, min(L, len(m) - 2) + 1))) / len(m)
            return m.mean() * 100, m.mean() / np.sqrt(max(v, 1e-12) / len(m))
        c = len(m) // 2
        a, b, z = tv(m), tv(m[:c]), tv(m[c:])
        line.append(f"{sn} {a[0]:+.2f}% ({a[1]:+.1f}; {b[0]:+.2f}/{z[0]:+.2f})")
        out.append(dict(what=name, span=sn, times=int(ok.sum()), extra=a[0], sure=a[1], first_half=b[0], second_half=z[0]))
    print(f"{name:26} {len(q):6}  " + "   ".join(line))
lk = {}
for i, (sn, h) in enumerate(list(SPANS.items())[:3]):          # link: among the stocks in the news that week, tone against later return
    x = LATER[i, e.t.values, e.j.values]
    f = pd.DataFrame(dict(k=e.t // 5, tone=e["sum"] / e["size"], x=x)).dropna()
    r = f.groupby("k").apply(lambda g: g.tone.rank().corr(g.x.rank()) if len(g) >= 30 else np.nan, include_groups=False).dropna().values
    print(f"link, tone with return {sn}: {r.mean():+.3f}, first half {r[:len(r) // 2].mean():+.3f}, second {r[len(r) // 2:].mean():+.3f}, weeks {len(r)}, sure about {r.mean() / r.std() * np.sqrt(len(r) / max(h / 5, 1)):+.1f}")
    out.append(dict(what="link", span=sn, times=len(f), extra=r.mean(), sure=r.mean() / r.std() * np.sqrt(len(r) / max(h / 5, 1)), first_half=r[:len(r) // 2].mean(), second_half=r[len(r) // 2:].mean()))
pd.DataFrame(out).round(4).to_csv(os.path.join(HERE, "news_tone.csv"), index=False)
