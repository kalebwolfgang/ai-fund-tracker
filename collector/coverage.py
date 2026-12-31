"""Who is missing what (Kaleb, Dec 30, 2026: "we should have data for every single stock in our list"). Made every Saturday by collector/slow.py. Plain Python, no AI.

Every stock that funds we track own and that trades on the NYSE or Nasdaq (only those can be bought), and every other company among the 1,000 biggest.

  data/labels/all_companies.csv   one row per stock: exchange, price, size, and from its newest reports sales, profit and research of a year (in the report's currency), the report's day; news stories in a year; its place with managers; in_pool = K7 may buy it
  data/status/missing.csv         ticker, what is missing, why
  data/status/coverage.json       how many have each number, now and the week before
A number that was there last week and is gone now, for more than 1 in 100 stocks, turns the weekly run red.
in_pool: K7 only picks companies that report like US companies (10-K and 10-Q), as in the test; foreign ones (20-F, 40-F) have their numbers here but aren't picked. New companies come in after about a year on the market.
"""
import json
import os
import re

import numpy as np

from collector import common, market

P = lambda *a: os.path.join(common.DATA, *a)
OUT, MISSING, STATE = P("labels", "all_companies.csv"), P("status", "missing.csv"), P("status", "coverage.json")
NEWEST = "w1/data/fundamentals_wide/newest/part-0.parquet"
BUYABLE = {"NYQ": "NYSE", "NMS": "Nasdaq", "NGM": "Nasdaq", "NCM": "Nasdaq", "NAS": "Nasdaq", "ASE": "NYSE American", "NYS": "NYSE"}          # as Yahoo names them
SEC_NAMES = {"NYSE": "NYSE", "NASDAQ": "Nasdaq", "NYSEAMERICAN": "NYSE American"}
OTC = re.compile(r"[A-Z]{4}[FY]|.*\d.*")                         # a five-letter ticker that ends in F or Y is a foreign stock traded over the counter
plain = lambda s: re.sub(r"[^A-Z0-9]", "", str(s).upper())
NUMBERS = ("price", "size", "sales", "profit", "research", "news_year", "managers")


def exchanges():
    """{ticker: exchange}, from the price source, else the SEC's list; "" = not known."""
    out = {}
    path = P("long", "tickers_all.csv")
    if os.path.exists(path):
        for r in market._read(path):
            out[r["symbol"]] = SEC_NAMES.get(r["exchange"], "")          # the SEC's list sometimes names the exchange of another class of the company: only a yes counts
    for r in market._read(os.path.join(market.ROOT, "stocks_state.csv")):
        if r.get("exchange") and "." not in r["symbol"]:
            out[plain(r["symbol"])] = BUYABLE.get(r["exchange"], "other: " + r["exchange"])
    return out


def buyable(ticker, ex):
    """Can it be bought on the NYSE or Nasdaq? Not known counts as yes, unless the ticker says otherwise."""
    e = ex.get(plain(ticker), "")
    return not e.startswith("other") if e else not OTC.fullmatch(plain(ticker))


def newest_numbers():
    """cik -> sales, profit, research of the last full year (or four quarters), shares, currency, form and day of the newest report."""
    import pandas as pd                                        # only here: the daily run reads exchanges() and has no pandas
    w = pd.read_parquet(NEWEST)
    w["filed_date"], w["period_end"] = w.filed_date.astype(str).str[:10], w.period_end.astype(str).str[:10]
    w = w.sort_values(["period_end", "filed_date"])
    out = {}
    for k, z in w.groupby("cik"):
        last = z.sort_values("filed_date").iloc[-1]
        o = {"form": last.form, "report": last.filed_date, "currency": next((c for c in reversed(z.currency.tolist()) if isinstance(c, str)), "")}
        for name, col in (("sales", "revenue"), ("profit", "net_income"), ("research", "research_and_development")):
            y = z[(z.period_kind == "year") & z[col].notna()]
            q = z[(z.period_kind == "quarter") & z[col].notna()].drop_duplicates("period_end", keep="last").tail(4)
            part = z[z.period_kind.isin(["half_year", "nine_months", "quarter"]) & z[col].notna()]
            if len(q) == 4 and (pd.Timestamp(q.period_end.iloc[-1]) - pd.Timestamp(q.period_end.iloc[0])).days < 290 and (not len(y) or q.period_end.iloc[-1] > y.period_end.iloc[-1]):
                o[name] = q[col].sum()
                if name == "sales":
                    o["currency"] = q.currency.iloc[-1]
            elif len(y):
                o[name] = y[col].iloc[-1]
                if name == "sales":
                    o["currency"] = y.currency.iloc[-1]          # the money of that very number: some foreign reports add a column in dollars
            elif len(part):
                o[name], o["short"] = np.nan, True
                o[name + "_part"] = part[col].iloc[-1]
        so = z.shares_outstanding.dropna()
        o["shares"] = so.iloc[-1] if len(so) else z.shares_basic_weighted.dropna().iloc[-1] if z.shares_basic_weighted.notna().any() else np.nan
        out[k] = o
    return out


def make(prices):
    """prices: ticker -> last close."""
    import pandas as pd
    L = lambda n: market._read(P("labels", n))
    ex = exchanges()
    listed = {r["us_ticker"].replace("/", "-"): r["name"] for r in L("trend_stocks.csv") if r["us_ticker"]}
    size = {r["ticker"]: r for r in L("company_size.csv")}
    more = {r["ticker"]: r for r in L("k7_more.csv")}
    fame = {r["ticker"]: r for r in L("other_fame.csv") + L("company_fame.csv") + L("k7_more.csv")}
    ratio = {r["ticker"]: float(r["shares_in_one"]) for r in L("adr_ratio.csv")}
    number = {r["symbol"]: r["cik"].zfill(10) for r in market._read(P("long", "tickers_all.csv"))} if os.path.exists(P("long", "tickers_all.csv")) else {}
    got = newest_numbers() if os.path.exists(NEWEST) else {}
    rows, gaps, out_of_reach = [], [], []
    f = lambda v: float(v) if v not in ("", None) else np.nan
    for t in sorted(set(listed) | set(more)):
        if not buyable(t, ex):
            out_of_reach.append(t)
            continue
        pool = size.get(t) or more.get(t)
        cik = (pool or {}).get("cik") or number.get(plain(t), "")
        g, q = got.get(cik, {}), fame.get(t, {})
        name = listed.get(t) or more[t]["name"]
        adr = bool(re.search(r"\bADR\b|\bADS\b|SPON|DEPOSI", name.upper())) or g.get("form", "").startswith("20-F") and t in ratio
        price = prices.get(t, f(more[t]["price"]) if t in more else np.nan)
        shares = f(pool["shares"]) if pool else g.get("shares", np.nan) / ratio.get(t, 1) if not adr or t in ratio else np.nan
        usd = lambda v: v if v is not None else np.nan
        r = dict(ticker=t, name=name, exchange=ex.get(plain(t), ""), cik=cik, in_pool="yes" if pool else "no", price=price, size=price * shares, sales=usd(g.get("sales")), profit=usd(g.get("profit")), research=usd(g.get("research")), currency=g.get("currency", ""),
                 form=g.get("form", ""), report=g.get("report") or (pool or {}).get("public", ""), news_year=f(q.get("news_year", "")), managers=f(q.get("managers_place", "")))
        rows.append(r)
        foreign = r["form"].startswith(("20-F", "40-F", "6-K"))
        why = {"price": "the price source doesn't have it", "size": "its paper here stands for several shares, how many isn't known yet" if adr and t not in ratio else "no share count in its reports yet" if g else "no report at the SEC",
               "sales": "less than a year of reports so far" if g.get("short") else "no sales in its reports (a company without a product yet, or a bank)" if g else "", "profit": "less than a year of reports so far" if g.get("short") else "not given in its reports",
               "news_year": "its name can't be told apart in the news (a common word, a newspaper, or too new)", "managers": "no big manager reported owning it at the end of the last quarter, or it is newer than that"}
        none = ("it has no number at the SEC (banks that report to their bank regulator, or a stock too new)" if not cik else "nothing at the SEC with numbers yet") if not g and got else ""
        for k in NUMBERS:
            if not r[k] == r[k] and k != "research":             # most companies have no research: an empty field is an answer
                gaps.append(dict(ticker=t, name=name, missing=k, why=none if none and k in ("size", "sales", "profit") else why[k], in_pool=r["in_pool"], foreign="yes" if foreign else ""))
    t = pd.DataFrame(rows)
    g = pd.DataFrame(gaps)
    said = {"ran": common.COLLECTED_AT, "stocks": len(t), "not_on_nyse_or_nasdaq": len(out_of_reach), "in_pool": int((t.in_pool == "yes").sum()), "have": {k: int(t[k].notna().sum()) for k in NUMBERS},
            "have_in_pool": {k: int(t[t.in_pool == "yes"][k].notna().sum()) for k in NUMBERS}}
    return t, g, said, out_of_reach


def save(prices):
    """Writes the three files; returns what got worse since last week."""
    t, g, said, _ = make(prices)
    was, bad = {}, []
    if os.path.exists(STATE):
        with open(STATE) as f:
            was = json.load(f)
    for k, n in said["have"].items():
        old = was.get("have", {}).get(k)
        if old and n < .99 * old:
            bad.append(f"{k}: {n} stocks have it, {old} last week")
    said["week_before"] = {k: was.get(k) for k in ("ran", "stocks", "have", "have_in_pool")} if was else {}
    for path, x in ((OUT, t), (MISSING, g)):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        x.to_csv(path, index=False, lineterminator="\n", float_format="%.6g")
    with open(STATE, "w") as f:
        json.dump(said, f, indent=1)
    print("coverage:", {k: v for k, v in said.items() if k != "week_before"})
    return bad
