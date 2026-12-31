"""Builds the small data files the website reads (docs/data/).

Run with:  python -m collector.site_data

Plain Python, no AI. It reads what the collector saved (data/holdings,
data/fund_stats.csv, funds.csv) and writes, for the website:

    docs/data/k7.json        K7 Fresh, k7_continued.json: K7 Continuation (collector/k7.py)
    docs/data/moves.json     every buy and sale by every fund over about a month
    docs/data/summary.json   dates and counts

and to data/workings/ what the next run, the checks and the older accounts need.

How a change is decided (stock lines only, compared with the fund's own
previous file):
  - added:  the stock is in today's file and not in the previous one
  - sold:   the stock was in the previous file and is gone today
  - raised / cut: the fund's share count of the stock moved by 10% or more
    beyond the fund's own overall move that day. Shares handed over when a company
    was bought with stock are not a trade (collector/mergers.py). ETFs grow and shrink as
    investors buy and sell the ETF, which moves every position by the same
    amount; taking out the fund's typical (median) move keeps that from
    counting as buying or selling.

Overlap: over the last WINDOW collection days, count the different fund
companies that added or raised each stock. ALERT_AT companies or more is an
alert; WATCH_AT or more is on the watch list. The same is done for sales.
"""

import csv
import datetime as dt
import glob
import json
import os
import re
import statistics
import traceback
from collections import defaultdict

from collector import paper
from collector import baskets, buildup, combos, dips, market, mergers, papercheck, prices, common, health, insights, k7, labels, niches, pair, paused, trend_list, trends, trio, votes

DOCS = os.path.join(common.ROOT, "docs", "data")                # what the website shows, since Dec 30, 2026 only K7 and the funds' moves
WORKINGS = os.path.join(common.DATA, "workings")                  # what other steps need from the last run and no page shows
SITE = {"k7.json", "k7_continued.json", "k8.json", "k8_continued.json", "moves.json", "ranks.json", "summary.json"}
KEPT = {"stocks.json", "trend_list.json", "baskets.json", "trends.json", "niches.json", "votes.json", "pair.json", "trio.json"}
WINDOW = 5            # collection days counted for overlap
ALERT_AT = 5          # companies
WATCH_AT = 3          # companies
MOVE = 0.10           # 10% share change beyond the fund's own move
BROAD = 0.03          # the whole fund moved 3+ points more than money in or out explains
REBALANCE = 0.25      # a quarter or more of the holdings changed in one day
RESIZE = 0.10         # nearly every holding moved 10%+ the same way on one day
RESIZE_SHARE = 0.6    # ... where "nearly every" means 60% of holdings within BROAD of the median
CHANGE_DAYS = 10      # days of changes kept for the changes page
MOVE_DAYS = 22        # days of stock moves kept for the home page (about a month)
BUCKET_ORDER = ["Scout", "Picker", "Hybrid", "Confirmer"]


def num(v):
    try:
        return float(v) if v not in ("", None) else None
    except ValueError:
        return None


def load_funds():
    funds = {}
    with open(os.path.join(common.ROOT, "funds.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            funds[r["ticker"]] = {"company": r["company"], "bucket": r["bucket"], "name": (r.get("name") or "").strip(),
                                  "theme": (r.get("theme") or "").strip(), "style": (r.get("style") or "").strip(),
                                  "group": (r.get("group") or "").strip()}
    return funds


# Funds that cover the rest of the market (banks, energy, homes and so on) are marked "wide" in
# funds.csv. The website uses every fund. The paper trading keeps to the funds it started with,
# so adding coverage never changes a test that is already running.
WIDE = "wide"
BROAD_THEMES = {"Broad tech", "Growth and innovation", "Whole market", "Other", ""}


REAL_PART = 0.5       # a specialist theme's funds hold at least this % in a stock on average: it belongs there
FAR_MORE = 8          # ... unless another area's funds hold this many times more (Exxon is oil, not power gear)


def theme_of(holders, funds):
    """The theme most of a stock's tracked dollars sit in, narrow themes first."""
    by_theme = defaultdict(float)
    for h in holders:
        by_theme[funds[h["fund"]]["theme"]] += (h["value"] or 0) + 1      # +1 so funds with no values still count
    narrow = {t: v for t, v in by_theme.items() if t not in BROAD_THEMES}
    pool = narrow or by_theme
    return max(pool, key=pool.get) if pool else ""


def site_theme(holders, funds, size):
    """The theme shown on the website. The AI and tech specialists keep a stock that is a real part of their
    funds (a data center landlord stays with data centers). Otherwise the funds for the rest of the market
    decide, so JPMorgan is a bank and not AI software because one AI-run fund owns a little of it.
    size: theme -> how many tracked funds it has."""
    first, rest = [h for h in holders if funds[h["fund"]].get("group") != WIDE], defaultdict(float)
    old = theme_of(first, funds)
    held = sum(h["weight"] or 0 for h in first if funds[h["fund"]]["theme"] == old) / max(1, size.get(old, 1))
    for h in holders:
        f = funds[h["fund"]]
        if f.get("group") == WIDE and f["theme"] not in BROAD_THEMES:
            rest[f["theme"]] += (h["weight"] or 0) / max(1, size.get(f["theme"], 1))
    if old and old not in BROAD_THEMES and (not rest or held >= REAL_PART and max(rest.values()) < FAR_MORE * held):
        return old
    return max(rest, key=rest.get) if rest else theme_of(holders, funds)


def only(keep, stock_list, funds):
    """The stock list as it looks to these funds alone."""
    out = []
    for st in stock_list:
        mine = [h for h in st["holders"] if h["fund"] in keep]
        if mine:
            out.append(dict(st, holders=mine, funds=len(mine), companies=len({h["company"] for h in mine}),
                            theme=theme_of(mine, funds)))
    return out


def load_stats():
    stats, open_days = defaultdict(dict), {}
    path = os.path.join(common.DATA, "fund_stats.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                # VanEck's history file repeats Friday's numbers on weekends and holidays.
                if r["as_of"] not in open_days:
                    open_days[r["as_of"]] = common.is_trading_day(dt.date.fromisoformat(r["as_of"]))
                if not open_days[r["as_of"]]:
                    continue
                stats[r["fund"]][r["as_of"]] = {
                    "shares_outstanding": num(r["shares_outstanding"]),
                    "net_assets_usd": num(r["net_assets_usd"]),
                    "nav": num(r["nav"]),
                    "method": r["shares_method"],
                    "margin": r["shares_margin"],
                    "size_source": "reported" if r["net_assets_usd"] else "",
                }
    for by in stats.values():
        fund_splits(by)
    return stats


SPLITS = (1.5, 2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 50)


def fund_splits(by):
    """Puts a fund's own share splits on today's scale, in place (XLK, 2 for 1, Dec 5, 2025). Otherwise
    a split looks like investors doubling the fund overnight, and its price like a 50% crash. It is a split
    only when the price and the share count jump by the same round ratio in opposite directions, within
    3 days of each other (some companies update one before the other)."""
    days = sorted(by)
    price = lambda v: v["nav"] or (v["net_assets_usd"] / v["shares_outstanding"] if v["net_assets_usd"] and v["shares_outstanding"] else None)

    def jumps(get):
        out, last = [], None
        for i, d in enumerate(days):
            x = get(by[d])
            if x:
                if last and not 0.72 < x / last < 1.4:
                    out.append((i, x / last))
                last = x
        return out
    ps, ns = jumps(price), jumps(lambda v: v["shares_outstanding"])
    for i, p in ps:
        for j, n in ns:
            k = min((q for r in SPLITS for q in (r, 1 / r)), key=lambda q: abs(n / q - 1))
            if abs(i - j) <= 3 and abs(n / k - 1) < 0.15 and abs(p * k - 1) < 0.15:
                for m, d in enumerate(days):
                    if m < i and by[d]["nav"]:
                        by[d]["nav"] /= k
                    if m < j and by[d]["shares_outstanding"]:
                        by[d]["shares_outstanding"] *= k
                break


def load_links():
    """listing_links.csv: different listings of one company (ADR and home
    market, Hong Kong H shares and mainland A shares). Checked by hand."""
    links = {}
    path = os.path.join(common.ROOT, "listing_links.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(line for line in f if not line.startswith("#")):
                links[r["security_id"]] = r["same_company_as"]
    return links


LINKS = {}
US_EXCH = {"US", "UN", "UW", "UQ", "UA", "UR", "UP", "UF", "UV", "UD", "UX"}


def load_ids():
    """CUSIP and SEDOL -> security ID (from the lookup cache), to match swap lines to their stock."""
    out = {}
    path = os.path.join(common.DATA, "securities.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                kind, _, code = r["lookup"].partition(":")
                if r["security_id"] and kind in ("ID_CUSIP", "ID_SEDOL"):
                    out[code] = LINKS.get(r["security_id"], r["security_id"])
    return out


def load_figi_tickers():
    """OpenFIGI's ticker and exchange for each security ID (from the lookup cache)."""
    seen = defaultdict(lambda: defaultdict(int))
    path = os.path.join(common.DATA, "securities.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["security_id"] and r["ticker"]:
                    seen[r["security_id"]][(r["ticker"], r["exch_code"])] += 1
    return {k: max(v, key=v.get) for k, v in seen.items()}


def tidy_ticker(ticker, sid, figi):
    """Bare number codes (300124), ISINs and delisted-style codes get OpenFIGI's
    ticker with its exchange, so Asian stocks read like "300124 C2"."""
    t = (ticker or "").strip()
    odd = (not t or re.fullmatch(r"\d{3,6}", t) or re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}\d", t)
           or re.fullmatch(r"\d{6,7}D?", t) or t.startswith("."))
    if odd and sid in figi:
        ft, ex = figi[sid]
        if ft and not re.fullmatch(r"\d{6,7}D", ft):
            return ft if ex in US_EXCH or not ex else f"{ft} {ex}"
    return t


def load_link_names():
    """company_links.csv can give a stock a display name (private companies
    whose share classes are grouped, e.g. "OpenAI (private)")."""
    out = {}
    path = os.path.join(common.ROOT, "company_links.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("security_id") and r.get("name"):
                    out[r["security_id"]] = r["name"]
    return out


def tk_plain(t):
    """NVDA UQ -> NVDA (the ticker without a US exchange code)."""
    parts = (t or "").upper().split()
    return parts[0] if parts and (len(parts) == 1 or parts[1] in US_EXCH) else ""


def is_us(sid, figi):
    ex = (figi.get(sid, ("", ""))[1] or "").split(" ")[0]
    return ex in US_EXCH


def pick_name(names):
    """Most common name, preferring one in normal capitals over ALL CAPS."""
    mixed = {n: c for n, c in names.items() if n and n != n.upper()}
    pool = mixed or names
    return max(pool, key=pool.get)


def stock_key(r):
    k = r["security_id"] or ("NAME:" + (r["name"] or "").upper())
    return LINKS.get(k, k)


def load_day(path, net_assets=None):
    """All lines of one holdings file, plus the stock lines summed by stock.

    Some companies (State Street) don't put a dollar value on each line. When
    a line has a weight and the fund's size for that day is known, its value
    is worked out as weight x fund size and marked as estimated."""
    lines, stocks = [], {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            line = {
                "type": r["line_type"], "id": r["security_id"], "ticker": r["ticker"], "name": r["name"],
                "shares": num(r["shares"]), "value": num(r["market_value_usd"]),
                "weight": num(r["weight_pct"]), "price": num(r["price_usd"]),
                "currency": r["currency"], "restricted": r["restricted"] == "yes",
            }
            if line["value"] is None and line["weight"] is not None and net_assets:
                line["value"] = round(line["weight"] / 100 * net_assets, 2)
                line["value_est"] = True
                if line["price"] is None and line["shares"]:
                    line["price"] = round(line["value"] / line["shares"], 4)
            lines.append(line)
            if r["line_type"] != "stock":
                continue
            k = stock_key(r)
            line["listing"] = r["security_id"]
            if k != r["security_id"]:
                line["company_id"] = k
            s = stocks.get(k)
            if s is None:
                stocks[k] = dict(line, id=k)
            else:   # the same company on two lines: add them up
                if s["listing"] != line["listing"]:
                    s["shares"] = None          # shares of two different listings don't add up
                    s["listing"] = "several"
                    line_shares = None
                else:
                    line_shares = line["shares"]
                for f_, v in (("shares", line_shares), ("value", line["value"]), ("weight", line["weight"])):
                    if v is not None and not (f_ == "shares" and s["listing"] == "several"):
                        s[f_] = (s[f_] or 0) + v
    return lines, stocks


def share_moves(prev, cur):
    """Each stock's change in share count between two days (same listing only)."""
    pct = {}
    for k in prev.keys() & cur.keys():
        if prev[k]["listing"] != cur[k]["listing"]:
            continue                            # moved to another listing of the same company
        a, b = prev[k]["shares"], cur[k]["shares"]
        if a and b and a > 0:
            pct[k] = b / a - 1
    return pct


def compare(prev, cur, flow=None, got=None, gone=()):
    """Changes between two days of one fund's stock lines.

    An ETF that takes in or pays out money buys or sells a slice of every
    holding. That part is taken out before deciding what the manager chose.
    `flow` is the fund's own change in shares outstanding, when the company's
    timing is known (see insights.learn_offsets); otherwise the median move of
    the fund's holdings stands in for it. When the holdings all moved together
    by much more than the money did, the whole fund was resized on purpose:
    that is shown once (broad_change_pct) instead of as a change in every stock.
    `got` is shares a merger handed the fund since the file before and `gone` the stocks that
    were bought out (collector/mergers.py): neither is a trade."""
    pct = share_moves(prev, cur)
    median = statistics.median(pct.values()) if pct else 0.0
    base, broad = median, None
    if flow is not None:
        if abs(median - flow) <= BROAD:
            base = flow
        else:
            broad = round((median - flow) * 100, 2)
    # The whole fund grew or shrank on one day (a big investor coming or going, or a
    # resize), seen from the holdings themselves even when the share count lags or the
    # company's timing isn't learned yet. Lines that can't move with the rest (locked-up
    # or private holdings) then only look like trades; they aren't counted as one.
    together = sum(1 for p in pct.values() if abs(p - median) <= BROAD)
    resized = bool(pct) and abs(median) >= RESIZE and together >= RESIZE_SHARE * len(pct)
    out = {"added": [], "sold": [], "raised": [], "cut": [], "fund_move_pct": round(base * 100, 2),
           "flow_pct": None if flow is None else round(flow * 100, 2), "broad_change_pct": broad,
           "resize_pct": round(median * 100, 2) if resized else None, "held_back": []}
    big_flow = flow is not None and abs(flow) >= 0.01

    def item(k, s, extra=None):
        d = {"id": k, "ticker": s["ticker"], "name": s["name"]}
        d.update(extra or {})
        return d

    def usd(v):
        return round(abs(v)) if v is not None else None

    out["deals"] = []
    before = {}                                 # what the fund had, plus what a merger handed it
    for k, n in (got or {}).items():
        out["deals"].append(item(k, cur[k], {"shares": round(n)}))
        old = (prev[k]["shares"] if k in prev else 0) or 0
        if not cur[k]["shares"] or (k in prev and k not in pct):
            continue
        before[k] = old + n
        pct[k] = cur[k]["shares"] / before[k] - 1
    for k in cur.keys() - prev.keys() - before.keys():
        out["added"].append(item(k, cur[k], {"weight": cur[k]["weight"], "against_flow": big_flow and flow < 0,
                                             "usd": usd(cur[k].get("value"))}))
    for k in prev.keys() - cur.keys() - set(gone):
        out["sold"].append(item(k, prev[k], {"weight_before": prev[k]["weight"], "against_flow": big_flow and flow > 0,
                                             "usd": usd(prev[k].get("value"))}))
    out["splits"] = []
    for k, p in list(pct.items()):
        if k in before:
            continue
        # A stock split or reverse split: shares jump by a round ratio, the price moves the
        # other way and the value hardly changes. Not a trade.
        pa, pb = prev[k].get("price"), cur[k].get("price")
        r = 1 + p
        if pa and pb and (r >= 1.4 or r <= 0.7) and abs(r * pb / pa - 1) < 0.05:
            nice = min((2, 3, 4, 5, 8, 10, 15, 20, 25, 50, 100), key=lambda q: min(abs(r - q), abs(r - 1 / q)))
            if min(abs(r / nice - 1), abs(r * nice - 1)) < 0.03:
                out["splits"].append({"id": k, "ticker": cur[k]["ticker"], "name": cur[k]["name"], "ratio": round(r, 4)})
                del pct[k]
    for k, p in pct.items():
        adj = (1 + p) / (1 + base) - 1
        if abs(adj) < MOVE:
            continue
        if resized and (adj > 0) != (median > 0) and not (p * median < 0 and abs(p) >= 0.02):
            # Stayed put or moved only part way while the rest of the fund moved: not a buy
            # (or sale). It counts only if the share count really went the other way.
            out["held_back"].append(item(k, cur[k], {"change_pct": round(p * 100, 1), "weight": cur[k]["weight"]}))
            continue
        # Dollars traded: the part of the share move beyond the fund's own growth or
        # shrinking, at today's price (or the share of the old value when shares aren't known).
        was = prev.get(k) or {}
        sh, px = before.get(k) or was.get("shares"), cur[k].get("price") or was.get("price")
        traded = adj * sh * px if sh and px else (adj * was["value"] if was.get("value") is not None else None)
        extra = {"change_pct": round(adj * 100, 1), "weight": cur[k]["weight"], "weight_before": was.get("weight"),
                 "against_flow": big_flow and (adj > 0) != (flow > 0), "usd": usd(traded)}
        out["raised" if adj > 0 else "cut"].append(item(k, cur[k], extra))
    n = sum(len(out[x]) for x in ("added", "sold", "raised", "cut"))
    out["rebalance"] = n >= 5 and n >= REBALANCE * max(len(prev), len(cur), 1)
    for key in ("added", "raised"):
        out[key].sort(key=lambda d: -(d.get("weight") or 0))
    for key in ("sold", "cut"):
        out[key].sort(key=lambda d: -(d.get("weight_before") or 0))
    return out


def dumps(obj):
    """Lists are written one record per line, so a day's changes stay small in
    the project's history."""
    one = lambda o: json.dumps(o, separators=(",", ":"), default=str, ensure_ascii=False)
    if isinstance(obj, list):
        return "[\n" + ",\n".join(one(o) for o in obj) + "\n]\n"
    return one(obj) + "\n"


def write_history(fund, daily):
    """docs/data/history/{FUND}.json: each stock's weight, shares and value on
    every day we have, for the "holding history" chart on the fund page.
    A day the fund didn't hold the stock is null."""
    dates = [d for d, _ in daily]
    ids = {}
    for _, stocks in daily:
        for k, s in stocks.items():
            ids.setdefault(k, s)
            ids[k] = s                     # keep the latest name and ticker
    out = {"fund": fund, "dates": dates, "stocks": {}}
    for k, s in ids.items():
        rows = [stocks.get(k) for _, stocks in daily]
        r = lambda x, n: None if x is None else round(x, n)
        out["stocks"][k] = {
            "name": s["name"], "ticker": s["ticker"],
            "w": [r(x["weight"], 4) if x else None for x in rows],
            "s": [r(x["shares"], 2) if x else None for x in rows],
            "v": [r(x["value"], 0) if x else None for x in rows],
        }
    write(f"history/{fund}.json", out)


def load_benchmarks():
    """{ticker: [(date, nav)]} from data/benchmarks/ (SPY from State Street's
    NAV history, QQQ from Invesco through the Chrome add-on)."""
    out = {}
    for t in common.BENCHMARKS:
        path = os.path.join(common.DATA, "benchmarks", t + ".csv")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                out[t] = [(r["date"], float(r["nav"])) for r in csv.DictReader(f)]
    return out


def write(name, obj, ignore=()):
    """Write a file only if its content really changed (keys in `ignore`,
    like the build time, don't count). Unchanged files are left alone, so a
    run with no new data saves nothing. A page nobody looks at anymore (not in SITE or KEPT) isn't written."""
    if name not in SITE | KEPT:
        return False
    path = os.path.join(DOCS if name in SITE else WORKINGS, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = dumps(obj)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            old = f.read()
        if old == text:
            return False
        if ignore:
            try:
                o = json.loads(old)
                if {k: v for k, v in o.items() if k not in ignore} == {k: v for k, v in obj.items() if k not in ignore}:
                    return False
            except ValueError:
                pass
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return True



def build_moves(recs, stock_list, funds):
    """Home page data: every stock move (date, fund, kind, stock, weight %, dollars) (new buy, added more, sold out, cut back)
    by every fund over about a month, kept small so the page can add them up
    per stock and per area for any window. Area = the stock's theme (the
    narrowest theme among the funds holding it); a stock no fund holds anymore
    takes the theme of the fund that sold it."""
    area_of = {st["id"]: st.get("theme") or "" for st in stock_list}
    areas, area_ix = [], {}
    stocks = {}
    moves = []
    kinds = ("added", "raised", "sold", "cut")
    for c in recs:
        f = c["fund"]
        for k, kind in enumerate(kinds):
            for it in c[kind]:
                sid = it["id"]
                if sid not in stocks:
                    a = area_of.get(sid) or funds[f]["theme"] or "Other"
                    if a not in area_ix:
                        area_ix[a] = len(areas)
                        areas.append(a)
                    stocks[sid] = [it.get("ticker") or "", it.get("name") or "", area_ix[a]]
                w = it.get("weight") if kind != "sold" else it.get("weight_before", it.get("weight"))
                moves.append([c["date"], f, k, sid, round(w, 2) if w is not None else None, it.get("usd")])
    moves.sort()
    return {"kinds": list(kinds), "areas": areas, "stocks": stocks,
            "funds": {f: [funds[f]["company"], funds[f].get("name") or "", int(funds[f].get("style") == "active")] for f in sorted({m[1] for m in moves})},
            "moves": moves}

def build():
    from collector import listings
    print("listing links:", listings.update())
    LINKS.clear()
    LINKS.update(load_links())
    funds = load_funds()
    stats = load_stats()
    companies = sorted({v["company"] for v in funds.values()},
                       key=lambda c: (BUCKET_ORDER.index(next(v["bucket"] for v in funds.values() if v["company"] == c)), c))

    fund_dates = {}
    for fund in funds:
        files = sorted(glob.glob(os.path.join(common.DATA, "holdings", fund, "*.csv")))
        fund_dates[fund] = [os.path.basename(p)[:-4] for p in files]
    all_dates = sorted({d for ds in fund_dates.values() for d in ds})
    # The site's "latest day" (Today page, header): the newest day at least half
    # the funds have, so one company posting early (or with an odd date) can't
    # take over the page with only its own funds.
    per_day = defaultdict(int)
    for ds in fund_dates.values():
        for d in ds:
            per_day[d] += 1
    main_date = max((d for d in all_dates if per_day[d] * 2 >= len(fund_dates)), default=None) or \
        (all_dates[-1] if all_dates else None)
    window_dates = set(all_dates[-WINDOW:])
    change_dates = set(all_dates[-CHANGE_DAYS:])
    move_dates = set(all_dates[-MOVE_DAYS:])
    move_recs = []         # fund-day comparisons for the home page (moves.json)
    all_recs = []          # every fund-day comparison, for the month files (moves/YYYY-MM.json)

    latest = {}            # fund -> (date, lines, stocks)
    changes = []           # one record per fund per day (recent days)
    events = defaultdict(lambda: {"in": defaultdict(list), "out": defaultdict(list)})   # stock -> companies -> events
    fund_pages = {}
    slim = {}              # fund -> {date: {stock: few numbers}} for the Signals page
    private_lines = []     # (fund, date, stock, line name, shares, value) for private-company marks
    seen_names = {}        # stock -> (name, ticker), latest seen anywhere
    tested = {f for f, v in funds.items() if v["group"] != WIDE}      # the funds the paper trading runs on
    tested_names = {}      # the same names, from those funds only
    histories = {}
    swaps = defaultdict(dict)   # fund -> {date: [(line name, shares, value, code)]}, for build-ups

    # First pass: read every file once; note each fund's median share move per day.
    loaded = {}
    medians = {}
    for fund, dates in fund_dates.items():
        loaded[fund] = []
        prev = None
        for d in dates:
            st_d = stats[fund].get(d)
            if st_d and not st_d["net_assets_usd"] and st_d["shares_outstanding"] and st_d["nav"]:
                # Fund size not in the company's file: shares out x price per share (NAV).
                st_d["net_assets_usd"] = round(st_d["shares_outstanding"] * st_d["nav"], 2)
                st_d["size_source"] = "shares x NAV"
            na = (st_d or {}).get("net_assets_usd")
            lines, stocks = load_day(os.path.join(common.DATA, "holdings", fund, d + ".csv"), na)
            if not na:
                total = sum(x["value"] for x in lines if x["value"] is not None)
                if total > 0:
                    # Last resort: add up the holdings (stocks, cash and everything else).
                    st_d = stats[fund].setdefault(d, {"shares_outstanding": None, "net_assets_usd": None, "nav": None,
                                                      "method": "", "margin": ""})
                    st_d["net_assets_usd"] = round(total, 2)
                    st_d["size_source"] = "holdings total"
            if prev is not None:
                mv = share_moves(prev, stocks)
                medians[(fund, d)] = statistics.median(mv.values()) if mv else None
            swaps[fund][d] = [(ln["name"], ln["shares"], ln["value"], ln["ticker"]) for ln in lines if ln["type"] == "swap"]
            for ln in lines:
                if ln["type"] == "stock" and (ln["restricted"] or ln["id"].startswith(("PRIVATE:", "UNMATCHED:"))) \
                        and not ln.get("value_est"):
                    private_lines.append((fund, d, ln.get("company_id") or ln["id"], ln["name"], ln["shares"], ln["value"],
                                          ln["restricted"]))
            slim.setdefault(fund, {})[d] = {k: {"shares": x["shares"], "weight": x["weight"], "value": x["value"],
                                                "price": x["price"], "main": x["listing"] == k, "currency": x["currency"]}
                                            for k, x in stocks.items()}
            for k, x in stocks.items():
                if x["listing"] == k or k not in seen_names:
                    seen_names[k] = (x["name"], x["ticker"])
                if fund in tested and (x["listing"] == k or k not in tested_names):
                    tested_names[k] = (x["name"], x["ticker"])
            loaded[fund].append((d, lines, stocks))
            prev = stocks
    # A company's posting habit is learned from the funds the paper trading started with, if it has any.
    begun = {v["company"] for f, v in funds.items() if f in tested}
    offsets = insights.learn_offsets(funds, {f: ds for f, ds in fund_dates.items() if f in tested or funds[f]["company"] not in begun},
                                     stats, medians)
    windows = health.review_windows(all_dates)
    recent_files = {}

    # Companies bought with stock: the shares a fund was handed are not a purchase.
    held_days = {f: [(d, {k: x["shares"] for k, x in stocks_.items()}) for d, _, stocks_ in rows] for f, rows in loaded.items()}
    deals = mergers.known(held_days, {f: v["company"] for f, v in funds.items()}, seen_names)
    handed = {f: mergers.handed(deals, rows) for f, rows in held_days.items()} if deals else {}
    held_days = None

    # Second pass: compare each day with the one before.
    for fund, dates in fund_dates.items():
        info = funds[fund]
        history = []
        daily = []           # (date, stocks) for the holding-history charts
        prev = None
        for d, lines, stocks in loaded[fund]:
            if prev is not None:
                flow = insights.flow_for(fund, d, dates, stats[fund], offsets.get(info["company"]))
                got, gone = handed.get(fund, ({}, {}))
                c = compare(prev[1], stocks, flow, got.get(d), gone.get(d, ()))
                c.update({"fund": fund, "bucket": info["bucket"], "date": d, "previous_date": prev[0],
                          "review_window": windows.get(d)})
                history.append(c)
                if d in change_dates:
                    changes.append(c)
                if d in move_dates:
                    move_recs.append(c)
                all_recs.append(c)
                if d in window_dates:
                    for kind, side in (("added", "in"), ("raised", "in"), ("sold", "out"), ("cut", "out")):
                        for it in c[kind]:
                            events[it["id"]][side][info["company"]].append(
                                {"fund": fund, "date": d, "kind": kind, "change_pct": it.get("change_pct"),
                                 "rebalance": c["rebalance"], "against_flow": it.get("against_flow")})
            daily.append((d, stocks))
            prev = (d, stocks)
            recent_files.setdefault(fund, []).append((d, lines, stocks))
            recent_files[fund] = recent_files[fund][-2:]
            if d == dates[-1]:
                latest[fund] = (d, lines, stocks)
        loaded[fund] = None
        histories[fund] = history

        write_history(fund, daily)
        st = stats.get(fund, {})
        stat_rows = [dict(v, date=k) for k, v in sorted(st.items())]
        fund_pages[fund] = {
            "fund": fund, "name": info["name"], "company": info["company"], "bucket": info["bucket"], "dates": dates,
            "latest_date": dates[-1] if dates else None,
            "holdings": latest[fund][1] if fund in latest else [],
            "stats": stat_rows,
            "changes": list(reversed(history))[:60],
        }

    # ---- stocks held today (each fund's latest file) ----
    stocks = {}
    for fund, (d, lines, held) in latest.items():
        info = funds[fund]
        for k, s in held.items():
            e = stocks.setdefault(k, {"id": k, "names": defaultdict(int), "tickers": defaultdict(int),
                                      "holders": [], "prices": [], "listings": defaultdict(lambda: defaultdict(int))})
            main_listing = s["listing"] in (k, "several")
            if main_listing or not e["names"]:
                e["names"][s["name"]] += 1
                if s["ticker"]:
                    e["tickers"][s["ticker"]] += 1
            if s["price"] and s["listing"] == k:
                e["prices"].append(s["price"])
            if s["listing"] not in (k, "several") and s["ticker"]:
                e["listings"][s["listing"]][s["ticker"]] += 1
            e["holders"].append({"fund": fund, "company": info["company"], "bucket": info["bucket"], "date": d,
                                 "listing": ("several listings" if s["listing"] == "several"
                                             else s["ticker"] if s["listing"] != k else ""),
                                 "weight": s["weight"], "shares": s["shares"], "value": s["value"],
                                 "value_est": bool(s.get("value_est"))})
    stock_list = []
    figi = load_figi_tickers()
    link_names = load_link_names()
    for k, e in stocks.items():
        name = link_names.get(k) or pick_name(e["names"])
        ticker = max(e["tickers"], key=e["tickers"].get) if e["tickers"] else ""
        ticker = tidy_ticker(ticker, k, figi)
        ev = events.get(k, {"in": {}, "out": {}})
        e["holders"].sort(key=lambda h: -(h["weight"] or 0))
        stock_list.append({
            "id": k, "name": name, "ticker": ticker,
            "price": round(statistics.median(e["prices"]), 4) if e["prices"] else None,
            "funds": len(e["holders"]), "companies": len({h["company"] for h in e["holders"]}),
            "listings": sorted(max(c, key=c.get) for c in e["listings"].values()),
            "value": round(sum(h["value"] or 0 for h in e["holders"])) if any(h["value"] is not None for h in e["holders"]) else None,
            "value_est": any(h["value_est"] for h in e["holders"]),
            "holders": e["holders"],
            "moved_in": sorted(ev["in"].keys()), "moved_out": sorted(ev["out"].keys()),
        })
    stock_list.sort(key=lambda s: (-s["companies"], -(s["value"] or 0)))

    # ---- overlap alerts ----
    company_bucket = {v["company"]: v["bucket"] for v in funds.values()}
    names = {s["id"]: (s["name"], s["ticker"]) for s in stock_list}
    held_by = {s["id"]: sorted({h["company"] for h in s["holders"]}) for s in stock_list}
    alerts = []
    for k, ev in events.items():
        for side in ("in", "out"):
            comps = ev[side]
            if len(comps) < WATCH_AT:
                continue
            nm, tk = names.get(k, (None, None))
            if nm is None:   # sold everywhere: take the name from the events
                nm, tk = k, ""
                for c in changes:
                    for it in c["sold"] + c["cut"]:
                        if it["id"] == k:
                            nm, tk = it["name"], it["ticker"]
            buckets = {b: sum(1 for c in comps if company_bucket[c] == b) for b in BUCKET_ORDER}
            lead = buckets["Scout"] + buckets["Picker"]
            # An alert needs 5+ companies and at least one Scout or Picker:
            # index funds (Confirmers) rebalancing together is not a signal.
            level = "alert" if len(comps) >= ALERT_AT and lead >= 1 else "watch"
            alerts.append({
                "id": k, "name": nm, "ticker": tk, "side": side, "companies": sorted(comps.keys()),
                "lead": lead, "index_only": lead == 0,
                "held_by": held_by.get(k, []),
                "count": len(comps), "level": level, "buckets": buckets,
                "events": [dict(x, company=c) for c, xs in comps.items() for x in xs],
            })
    alerts.sort(key=lambda a: (a["side"] != "in", -a["count"], a["name"] or ""))

    # ---- fund list ----
    fund_list = []
    for fund, page in fund_pages.items():
        st = page["stats"]
        last = st[-1] if st else {}
        before = st[-2] if len(st) > 1 else {}
        so, so_b = last.get("shares_outstanding"), before.get("shares_outstanding")
        held = latest.get(fund, (None, [], {}))[2]
        behind = len([x for x in all_dates if page["latest_date"] and x > page["latest_date"]])
        fund_list.append({
            "behind": behind,
            "fund": fund, "name": page["name"], "company": page["company"], "bucket": page["bucket"], "latest_date": page["latest_date"],
            "days": len(page["dates"]), "stocks": len(held),
            "net_assets_usd": last.get("net_assets_usd"),
            "size_source": last.get("size_source"),
            "shares_change_pct": round((so / so_b - 1) * 100, 2) if so and so_b else None,
            "shares_method": last.get("method"),
        })

    # ---- prices for the performance charts: each fund's NAV and the benchmarks ----
    perf = {"benchmarks": {t: [[d, v] for d, v in rows] for t, rows in load_benchmarks().items()}, "funds": {}}
    for fund, st in stats.items():
        pts = []
        for d, v in sorted(st.items()):
            if d < "2023-01-01":
                continue                       # same start as the SPY line
            nav = v.get("nav")
            if not nav and v.get("net_assets_usd") and v.get("shares_outstanding"):
                nav = v["net_assets_usd"] / v["shares_outstanding"]   # price per share when the NAV itself isn't given
            if nav:
                pts.append([d, round(nav, 4)])
        if pts:
            perf["funds"][fund] = pts
    write("perf.json", perf)

    # ---- premium/discount and spreads (data/fund_trading.csv, SEC Rule 6c-11 figures) ----
    trading = defaultdict(list)
    tpath = os.path.join(common.DATA, "fund_trading.csv")
    if os.path.exists(tpath):
        with open(tpath, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                trading[r["fund"]].append([r["as_of"], num(r["premium_discount_pct"]), num(r["median_spread_pct"]),
                                           num(r["market_price"])])
        for v in trading.values():
            v.sort()

    # ---- Signals (collector/insights.py) ----
    names = dict(seen_names)
    for st_ in stock_list:
        names[st_["id"]] = (st_["name"], st_["ticker"])
    for k, (n, t) in list(names.items()):
        names[k] = (link_names.get(k) or n, tidy_ticker(t, k, figi))
    data = insights.Data(funds, fund_dates, slim, stats, all_dates, histories, load_benchmarks(), private_lines,
                         figi, names, market.splits_by_id(all_recs))
    holders_now = {st_["id"]: {h["company"] for h in st_["holders"]} for st_ in stock_list}
    seen = insights.first_seen(data)
    bench = insights.index_weights(data)
    tilts, consensus = insights.conviction(data, bench)
    active = insights.active_share(data, bench)
    flows = insights.fund_flow_dollars(data)
    flow5 = insights.fund_flow_pct(data, flows, 5)
    near = insights.neighbors(data, holders_now)
    sec = insights.sec_shares()
    fund_style, geo = insights.styles(data, active)
    crowd = []
    for st_ in stock_list:
        k = st_["id"]
        st_["first_seen"] = sorted([[c, company_bucket[c], seen[(k, c)][0], seen[(k, c)][1]]
                                    for c in holders_now[k] if (k, c) in seen], key=lambda x: (x[2], x[0]))
        st_["index_weight"] = round(bench.get(k, 0), 3)
        st_["neighbors"] = [[j, n, names.get(j, (j, ""))[1] or names.get(j, (j, ""))[0]] for j, n, _ in near.get(k, [])]
        dollars = sum(h["value"] or 0 for h in st_["holders"])
        out_d = sum(h["value"] or 0 for h in st_["holders"] if flow5.get(h["fund"], 0) <= insights.OUTFLOW)
        st_["outflow_share"] = round(out_d / dollars * 100, 1) if dollars else None
        t = tk_plain(st_["ticker"])
        held_sh = sum(h["shares"] or 0 for h in st_["holders"] if not h["listing"])
        if t in sec and held_sh and is_us(k, figi):
            st_["owned_pct"] = round(held_sh / sec[t][0] * 100, 3)
            crowd.append({"id": k, "name": st_["name"], "ticker": st_["ticker"], "owned_pct": st_["owned_pct"],
                          "sec_shares": sec[t][0], "sec_as_of": sec[t][1], "companies": st_["companies"],
                          "outflow_share": st_["outflow_share"]})
    crowd.sort(key=lambda r: -r["owned_pct"])
    for fl in fund_list:
        f = fl["fund"]
        fl["theme"] = funds[f]["theme"]
        fl["active_share"] = active.get(f)
        fl["flow_5d_pct"] = round(flow5[f] * 100, 2) if f in flow5 else None
        fund_pages[f]["theme"] = funds[f]["theme"]
        fund_pages[f]["style"] = fund_style.get(f)
        fund_pages[f]["tilts"] = tilts.get(f, [])
        fund_pages[f]["flow_5d_pct"] = fl["flow_5d_pct"]
        fund_pages[f]["flow_timing"] = offsets.get(funds[f]["company"])
        fund_pages[f]["trading"] = trading.get(f, [])[-60:]
    # ---- Maps page: theme per stock, company look-alike grid, stock network ----
    theme_size = defaultdict(int)
    for v in funds.values():
        theme_size[v["theme"]] += 1
    for st_ in stock_list:
        st_["theme"] = site_theme(st_["holders"], funds, theme_size)
    write("moves.json", build_moves(move_recs, stock_list, funds))
    # Every move ever, one file per month, for any date range on a stock page.
    # Old months stop changing, so they don't churn the repo.
    by_month = defaultdict(list)
    for c in all_recs:
        by_month[c["date"][:7]].append(c)
    for mo, recs in by_month.items():
        write("moves/" + mo + ".json", build_moves(recs, stock_list, funds))
    # Build-ups and rotation: what managers chose to buy and sell over 5 and 20 days, in shares.
    everyone = buildup.Builds(funds, fund_dates, slim, stats, all_recs, stock_list, names, swaps, load_ids(), handed)
    write("signals/buildups.json", everyone.page(all_dates, flows))
    # Paper trading: signals logged to data/paper/signals.csv and scored (no AI, no real money).
    # Everything from here down to the trend list sees only the funds the tests started with.
    t_funds, t_dates, t_slim, t_recs, t_stocks, builds = funds, fund_dates, slim, all_recs, stock_list, everyone
    if len(tested) < len(funds):
        t_funds = {f: v for f, v in funds.items() if f in tested}
        t_dates, t_slim = {f: v for f, v in fund_dates.items() if f in tested}, {f: v for f, v in slim.items() if f in tested}
        t_recs, t_stocks = [c for c in all_recs if c["fund"] in tested], only(tested, stock_list, funds)
        builds = buildup.Builds(t_funds, t_dates, t_slim, stats, t_recs, t_stocks, {k: v for k, v in names.items() if k in tested_names},
                                {f: v for f, v in swaps.items() if f in tested}, load_ids(), handed)
    t_stats = {f: v for f, v in stats.items() if f in tested}
    t_all = sorted({d for ds in t_dates.values() for d in ds})
    area_of = {st["id"]: st.get("theme") or "" for st in t_stocks}
    write("paper.json", paper.build(t_all, t_recs, t_slim, tested_names, t_stats, t_funds, area_of, builds))
    # Combos: managers' moves point at a category, and its ETF is the pretend buy (collector/combos.py).
    known = {}
    for fund in t_funds:
        for d in t_dates[fund]:
            with open(os.path.join(common.DATA, "holdings", fund, d + ".csv"), encoding="utf-8") as f:
                known[(fund, d)] = (next(csv.DictReader(f), None) or {}).get("collected_at") or ""
    symbol = market.symbols_by_id()
    px, traded = dips.load_prices(t_slim, prices.exchanges(), symbol)
    # A bug in one paper-trading page must not stop the rest of the site. Its old page stays up and
    # collector/alarm.py turns the run red until it is fixed.
    crashes = []

    def paper_page(name, make):
        try:
            write(name, make())
        except Exception as e:
            traceback.print_exc()
            crashes.append(f"{name}: {type(e).__name__}: {e}")
    paper_page("combos.json", lambda: combos.build(t_all, builds, t_funds, t_stats, known, t_slim, px, traded))
    # Baskets: rules that pick a group of stocks or funds every day (collector/baskets.py).
    paper_page("baskets.json", lambda: baskets.build(px, traded, builds, t_funds, t_stats, symbol))
    # Trends: a score for each of the 100 topics and one account that trades them (collector/trends.py).
    paper_page("trends.json", lambda: trends.build(t_funds, t_dates))
    # Every owned stock under its trend, with what was added and sold out (collector/trend_list.py).
    paper_page("trend_list.json", lambda: trend_list.audit(
        stock_list, trend_list.previous(os.path.join(WORKINGS, "stocks.json")), funds, fund_dates,
        trend_list.previous(os.path.join(WORKINGS, "trend_list.json"))))
    # The second pretend account, on those trends (collector/niches.py). After the list, so it uses today's.
    paper_page("niches.json", lambda: trends.build(t_funds, t_dates, niches))
    # The three-team account: the one being tested, everything above is paused (collector/votes.py, collector/paused.py).
    paper_page("votes.json", lambda: votes.build(trends.coverage(t_funds, t_dates)))
    # A second account next to it, for comparison: two teams side by side (collector/pair.py).
    paper_page("pair.json", pair.build)
    # A third one, since Dec 28, 2026: the same two teams with two helpers, news and managers (collector/trio.py).
    paper_page("trio.json", trio.build)
    # K7, the account on the website (collector/k7.py).
    pages = []
    paper_page("k7.json", lambda: pages.extend(k7.build()) or pages[0])
    for name, page_ in zip(("k7_continued.json", "k8.json", "k8_continued.json"), pages[1:]):          # K8: the same with doubling down (collector/k8.py)
        write(name, page_)
    if k7.RANKS:                                               # every stock with its score (collector/ranking.py)
        paper_page("ranks.json", lambda: k7.RANKS)
    if crashes:
        with open(papercheck.CRASH_LOG, "w", encoding="utf-8") as f:
            f.write("; ".join(crashes) + "\n")
    elif os.path.exists(papercheck.CRASH_LOG):
        os.remove(papercheck.CRASH_LOG)
    labels.log(everyone.area_of)
    comp_w = defaultdict(lambda: defaultdict(float))
    for st_ in stock_list:
        for h in st_["holders"]:
            comp_w[h["company"]][st_["id"]] += h["value"] or 0
    for c, w in comp_w.items():
        tot = sum(w.values()) or 1
        for k in w:
            w[k] = w[k] / tot * 100
    sim = [[None if a == b else round(sum(min(v, comp_w[b].get(k, 0)) for k, v in comp_w[a].items()), 1)
            for b in companies] for a in companies]
    write("signals/similarity.json", {"companies": companies, "buckets": [company_bucket[c] for c in companies], "overlap": sim})
    lead_n = {st_["id"]: len({h["company"] for h in st_["holders"] if h["bucket"] in insights.NOT_INDEX}) for st_ in stock_list}
    pick = sorted((st_ for st_ in stock_list if lead_n[st_["id"]] >= 3), key=lambda x: (-lead_n[x["id"]], -(x["value"] or 0)))[:160]
    ids_ = {x["id"] for x in pick}
    edges = set()
    for x in pick:
        for j, n, sc in near.get(x["id"], [])[:4]:
            if j in ids_ and n >= 3 and sc >= 0.6:
                edges.add(tuple(sorted((x["id"], j))) + (n, sc))
    write("signals/network.json", {
        "nodes": [{"id": x["id"], "ticker": x["ticker"], "name": x["name"], "theme": x["theme"], "lead": lead_n[x["id"]],
                   "companies": x["companies"], "value": x["value"]} for x in pick],
        "edges": [list(e) for e in sorted(edges)]})

    write("signals/health.json", health.build(funds, fund_dates, stats, all_dates, recent_files, histories))
    write("signals/diffusion.json", insights.diffusion(data, seen, holders_now))
    write("signals/conviction.json", consensus)
    write("signals/herding.json", {"short": insights.herding(data, 5), "long": insights.herding(data, 20)})
    write("signals/marks.json", insights.private_marks(data))
    write("signals/flows.json", insights.theme_flows(data, flows))
    write("signals/launches.json", insights.launches())
    write("signals/newbuys.json", insights.new_positions(data, seen, handed))
    write("signals/exits.json", insights.exits(data))
    write("signals/crowding.json", {"rows": crowd[:300],
                                     "outflow": sorted(({"id": x["id"], "name": x["name"], "ticker": x["ticker"],
                                                         "outflow_share": x["outflow_share"], "companies": x["companies"]}
                                                        for x in stock_list if (x["outflow_share"] or 0) >= 25 and x["companies"] >= 2),
                                                       key=lambda r: -r["outflow_share"])[:100]})
    write("signals/styles.json", {"funds": [dict(fund=f, company=funds[f]["company"], bucket=funds[f]["bucket"],
                                                 theme=funds[f]["theme"], **v) for f, v in sorted(fund_style.items())],
                                  "countries": geo,
                                  "timing": {c: offsets.get(c) for c in companies}})

    summary = {
        "built_at": common.COLLECTED_AT,
        "latest_date": main_date,
        "move_months": sorted({c["date"][:7] for c in all_recs}),
        "newest_date": all_dates[-1] if all_dates else None,
        "dates": all_dates,
        "window_dates": sorted(window_dates),
        "funds": len(funds), "companies": companies,
        "company_bucket": {c: next(v["bucket"] for v in funds.values() if v["company"] == c) for c in companies},
        "buckets": BUCKET_ORDER,
        "rules": {"window": WINDOW, "alert_at": ALERT_AT, "watch_at": WATCH_AT, "move_pct": MOVE * 100},
        "funds_with_two_days": sum(1 for ds in fund_dates.values() if len(ds) > 1),
        # funds whose newest file is more than 2 collection days older than the newest data
        "behind": sorted(f["fund"] for f in fund_list if f["behind"] > 2),
        "stocks_held": len(stock_list),
        "paused": {"since": paused.SINCE, "what": sorted(paused.OFF)},
    }

    write("summary.json", summary, ignore=("built_at",))
    write("alerts.json", alerts)
    changes.sort(key=lambda c: (c["date"], c["fund"]), reverse=True)
    write("changes.json", changes)
    write("stocks.json", stock_list)
    write("funds.json", sorted(fund_list, key=lambda f: (BUCKET_ORDER.index(f["bucket"]), f["company"], f["fund"])))
    for fund, page in fund_pages.items():
        write(f"funds/{fund}.json", page)
    return summary, len(alerts), len(changes)


if __name__ == "__main__":
    s, a, c = build()
    print(f"site data built: latest {s['latest_date']}, {s['stocks_held']} stocks, {a} alerts, {c} fund-day changes")
