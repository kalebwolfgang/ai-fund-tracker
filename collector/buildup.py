"""Build-ups and rotation: what managers chose to do, counted in shares owned.

Plain Python, no AI. For every manager-run fund (style "active" in funds.csv) it
compares today's file with the one 5 and 20 trading days earlier, so slow, steady
buying is caught too (the daily check only sees a 10%+ move in one day).

SHARES, NOT VALUE. A position can grow just because its price rose. Only a change
in the number of shares counts as buying or selling. The growth in a position's
weight is split into "from buying" and "from price".

NEW CASH OR ROTATION. When investors put money into a fund, the manager has to buy
something. Buying a little more of everything is not a choice, so a stock only
counts as bought when it grew more than its even share of the new cash, and only
counts as sold when it shrank more than its even share of money going out. What is
left was the manager's choice, and it is paid for in one of these ways:
  - rotation:  other holdings were sold to pay for it (money moving)
  - new cash:  nothing much was sold; new investor money was aimed at it
  - own cash:  nothing much was sold and no new money came in (cash on hand)
Each build records what share of the fund's buying was paid for by selling, so the
kinds can be scored apart. ROTATION_WEIGHT and CASH_WEIGHT below are a first guess,
to be replaced by what the paper trades show.

EVEN SHARE. The fund's shares outstanding say how much it grew or shrank, but some
companies post that number a day early or late. The middle (median) share change of
all the fund's holdings is a second reading. The band between the two (and no
change) is treated as "even share", so a late number can't create a false buy.

THEMES. A stock's theme here is the one whose funds hold the most of it on average,
if that is clearly ahead (THEME_LEAD); otherwise the website's usual label. The usual
label goes by dollars, so big AI funds pull in stocks like SpaceX or Eli Lilly.

MERGERS. Shares handed to a fund because a company it owned was bought with stock are
not a purchase, and the bought-out company leaving is not a sale (collector/mergers.py).

SWAPS. Some funds own part of a stock through swaps. Swap shares are added to the
stock's own shares, so moving from one to the other isn't a buy or a sale.
"""
import re
import statistics
from collections import Counter, defaultdict

WINDOWS = (5, 20)          # trading days looked back
MIN_POINTS = 2.0           # a build: buying alone added this many points of the fund ...
MIN_TIMES = 2.0            # ... and at least doubled the shares (beyond the even share)
THEME_POINTS = 1.0         # a fund is building a theme when net buying added this many points
THEME_COMPANIES = 3        # this many companies building the same theme is a signal
NOISE = 0.02               # share changes within 2% of the even share are rounding, not a choice
SHOW_POINTS = 0.5          # smallest move listed on the website
ROTATION_WEIGHT = 1.0      # how much a point paid for by selling something else counts
CASH_WEIGHT = 0.5          # how much a point paid for with cash counts
THEME_LEAD = 1.7           # a theme is clearly ahead when its funds hold this many times more than the next
BROAD = {"Broad tech", "Growth and innovation", "Whole market", "Other", ""}
MIN_HOLDINGS = 5           # holdings needed to trust the median share change


def is_manager(info):
    """A fund where a person (or model) picks the stocks, not an index."""
    if "style" not in info:
        return info.get("bucket") != "Confirmer"      # funds.csv without the style column
    return info["style"] == "active"


def stock_themes(stock_list, funds):
    """stock -> theme, by average weight across each theme's funds."""
    size = Counter(v.get("theme") or "" for v in funds.values())
    out = {}
    for st in stock_list:
        w = defaultdict(float)
        for h in st["holders"]:
            t = funds[h["fund"]].get("theme") or ""
            if t not in BROAD:
                w[t] += (h["weight"] or 0) / size[t]
        top = sorted(w.items(), key=lambda x: -x[1])
        if top and top[0][1] < 0.05:
            out[st["id"]] = "Other"                 # barely held by any theme's funds
        elif top and (len(top) == 1 or top[0][1] >= THEME_LEAD * top[1][1]):
            out[st["id"]] = top[0][0]
        else:
            out[st["id"]] = st.get("theme") or "Other"
    return out


def _norm(name):
    n = re.sub(r"[^A-Z0-9 ]", " ", (name or "").upper())
    n = re.sub(r"\b(INC|CORP|CORPORATION|CO|LTD|LIMITED|PLC|NV|N V|SA|AG|CL|CLASS|A|B|C|THE|GROUP|HOLDINGS|HOLDING|ADR|SP|COM)\b", " ", n)
    return " ".join(n.split())


def swap_shares(swaps, names, ids=None):
    """fund -> date -> stock -> [shares, value] held through swaps, matched by the
    CUSIP or SEDOL that starts the line's ticker, else by company name, or by
    ticker for names like "TRS META 5/23/2028"."""
    ids = ids or {}
    by_name, by_tick = {}, {}
    for k, (n, t) in names.items():
        if _norm(n):
            by_name.setdefault(_norm(n), k)
        if t:
            by_tick.setdefault(t.split()[0], k)
    out = {}
    for f, days in swaps.items():
        for d, lines in days.items():
            got = out.setdefault(f, {}).setdefault(d, {})
            for name, shares, value, code in lines:
                m = re.match(r"TRS ([A-Z]+) \d", name or "")
                base = re.split(r"[- ]SWA?P", name or "")[0]
                k = ids.get(re.split(r"[- ]", code or "")[0]) or (by_tick.get(m.group(1)) if m else by_name.get(_norm(base)))
                if k and shares and value:
                    x = got.setdefault(k, [0.0, 0.0])
                    x[0] += shares
                    x[1] += value
    return out


def positions(held, swapped):
    """stock -> {shares, price, value, main} with swap shares added in."""
    out = {}
    for k, x in held.items():
        if x.get("shares") and x.get("value") and x["shares"] > 0:
            out[k] = {"shares": x["shares"], "price": x["value"] / x["shares"], "value": x["value"], "main": x.get("main")}
        elif x.get("value"):
            out[k] = {"shares": None, "price": None, "value": x["value"], "main": x.get("main")}
    for k, (sh, val) in (swapped or {}).items():
        p = val / sh
        if p <= 0 or sh <= 0:
            continue
        x = out.get(k)
        if x is None:
            out[k] = {"shares": sh, "price": p, "value": val, "main": True}
        elif x["shares"] and abs(p / x["price"] - 1) < 0.15:      # the same listing
            x["shares"] += sh
            x["value"] += val
        else:
            x["shares"] = None                                    # can't be added up safely
    return out


def _split_factor(splits, k, d0, d1):
    f = 1.0
    for d, r in splits.get(k, ()):
        if d0 < d <= d1:
            f *= r
    return f


def compare(days, dates, i, n, so, assets, splits, got=None, gone=None):
    """One fund, file i against file i-n. Returns None when it can't be judged.
    `got` and `gone`: shares handed over by mergers and stocks bought out (collector/mergers.py), by date."""
    j = i - n
    if j < 0:
        return None
    d0, d1 = dates[j], dates[i]
    a, b = days[d0], days[d1]
    na = assets.get(d1)
    na0 = assets.get(d0)
    if not a or not b or not na or not na0:
        return None

    def before(k):
        x = a.get(k)
        return None if x is None or x["shares"] is None else x["shares"] * _split_factor(splits, k, d0, d1)

    span = [d for d in dates[j + 1:i + 1]]
    handed, bought_out = Counter(), set()
    for d in span:
        bought_out |= (gone or {}).get(d, set())
        for k, x in ((got or {}).get(d) or {}).items():
            handed[k] += x * _split_factor(splits, k, d, d1)
    ratios = []
    for k in a.keys() & b.keys():
        s0 = before(k) if k not in handed else None
        if s0 and b[k]["shares"] and a[k]["main"] == b[k]["main"]:
            ratios.append(b[k]["shares"] / s0)
    med = statistics.median(ratios) if len(ratios) >= MIN_HOLDINGS else 1.0
    q = so[d1] / so[d0] if so.get(d0) and so.get(d1) else med
    lo, hi = min(1.0, q, med), max(1.0, q, med)

    bought, sold = {}, {}
    for k in a.keys() | b.keys():
        x, y = a.get(k), b.get(k)
        if (x and x["shares"] is None) or (y and y["shares"] is None) or (x and y and x["main"] != y["main"]):
            continue
        s0, s1 = (before(k) if x else 0.0), (y["shares"] if y else 0.0)
        if k in bought_out and not y:
            continue                        # the company was bought out: not a sale
        if k in handed:                     # a merger's shares are not a purchase (and selling only those is not a sale)
            s0 += min(handed[k], max(0.0, s1 - s0))
        p1 = y["price"] if y else x["price"] / _split_factor(splits, k, d0, d1)
        w0 = x["value"] / na0 * 100 if x else 0.0
        w1 = y["value"] / na * 100 if y else 0.0
        if s1 > s0 * hi * (1 + NOISE):
            usd = (s1 - s0 * hi) * p1
            steps = 0                       # separate days with real buying
            for m in range(j + 1, i + 1):
                u, v = days[dates[m - 1]].get(k), days[dates[m]].get(k)
                if v and v["shares"]:
                    su = (u["shares"] or 0) * _split_factor(splits, k, dates[m - 1], dates[m]) if u else 0
                    su += ((got or {}).get(dates[m]) or {}).get(k, 0)
                    steps += v["shares"] > su * 1.005
            bought[k] = {"usd": usd, "pts": usd / na * 100, "times": s1 / (s0 * hi) if s0 else None, "w0": w0, "w1": w1,
                         "days": steps, "new": not s0}
        elif s1 < s0 * lo * (1 - NOISE):
            usd = (s0 * lo - s1) * p1
            sold[k] = {"usd": usd, "pts": usd / na * 100, "left": s1 / (s0 * lo), "w0": w0, "w1": w1, "gone": not s1}
    B, S = sum(x["usd"] for x in bought.values()), sum(x["usd"] for x in sold.values())
    cash_in = na * (1 - 1 / q) if q else 0.0
    # Small sales spread over many holdings pay for a big buy just as well, but they look
    # like an even share. When something was bought, count everything sold beyond the
    # investors' own withdrawals as what paid for it.
    if B and so.get(d0) and so.get(d1):
        S = max(S, sum(max(0.0, before(k) * min(1.0, q) - (b[k]["shares"] if k in b else 0)) * a[k]["price"]
                       for k in a if a[k]["shares"] and (k not in b or b[k]["shares"]) and not (k in bought_out and k not in b)))
    rot = min(1.0, S / B) if B else 0.0
    paid = "rotation" if rot >= 0.5 else "new cash" if cash_in >= 0.5 * (B - S) and cash_in > 0 else "own cash"
    return {"from": d0, "to": d1, "assets": na, "bought": bought, "sold": sold, "bought_usd": B, "sold_usd": S,
            "cash_in": cash_in, "rotated": rot, "paid": paid}


def score(pts, rot):
    return pts * (rot * ROTATION_WEIGHT + (1 - rot) * CASH_WEIGHT)


def is_build(x):
    """Buying alone doubled the position and added 2+ points of the fund. A stock that is
    new in the window counts once it was bought on 2+ separate days (else it is a new buy)."""
    return x["pts"] >= MIN_POINTS and (x["times"] >= MIN_TIMES if x["times"] else x["days"] >= 2)


def is_trim(x):
    return x["pts"] >= MIN_POINTS and x["left"] <= 1 / MIN_TIMES


def summary(r):
    """In words: how a fund paid for what it bought."""
    b, s, c, a = r["bought_usd"], r["sold_usd"], r["cash_in"], r["assets"]
    small = 0.005 * a
    if b < small and s < small:
        return "New cash, spread evenly" if c >= 0.01 * a else "Paying investors back evenly" if c <= -0.01 * a else "Little change"
    if b < small:
        return "Sold and held the cash" if c > -0.01 * a else "Picked what to sell to pay investors back"
    if r["paid"] == "rotation":
        return "Moved money: sold some holdings to buy others"
    if r["paid"] == "new cash":
        return "Nothing much sold: aimed new cash at its picks"
    return "Nothing much sold: used cash on hand"


class Builds:
    """Works out every manager-run fund's moves once; the paper trades and the website share it."""

    def __init__(self, funds, fund_dates, slim, stats, recs, stock_list, names, swaps, ids, handed=None):
        self.handed = handed or {}            # fund -> (shares handed over by mergers, stocks bought out), by date
        self.funds, self.area_of, self.names = funds, stock_themes(stock_list, funds), names
        self.managers = [f for f in funds if is_manager(funds[f])]
        splits = defaultdict(lambda: defaultdict(list))
        for c in recs:
            for s in c.get("splits") or []:
                splits[c["fund"]][s["id"]].append((c["date"], s["ratio"]))
        sw = swap_shares({f: swaps.get(f, {}) for f in self.managers}, names, ids)
        self.dates = {f: list(fund_dates.get(f, [])) for f in self.managers}
        self._days, self._so, self._na, self._splits = {}, {}, {}, splits
        for f in self.managers:
            self._days[f] = {d: positions(slim.get(f, {}).get(d, {}), sw.get(f, {}).get(d)) for d in self.dates[f]}
            st = stats.get(f, {})
            self._so[f] = {d: v["shares_outstanding"] for d, v in st.items() if v.get("shares_outstanding")}
            self._na[f] = {d: v["net_assets_usd"] for d, v in st.items() if v.get("net_assets_usd")}
        # What every fund on our list owns each day, index funds too: stocks at 0.5% or more.
        self.all_held = {f: {d: {k for k, x in slim.get(f, {}).get(d, {}).items() if (x.get("weight") or 0) >= 0.5}
                             for d in fund_dates.get(f, [])} for f in funds}
        # Every stock each fund holds, to see when an index fund adds a new one.
        self.every_stock = {f: {d: set(slim.get(f, {}).get(d, {})) for d in fund_dates.get(f, [])} for f in funds}
        self._memo = {}

    def theme(self, k, f):
        return self.area_of.get(k) or self.funds[f].get("theme") or "Other"

    def held(self, f, d):
        """stock -> % of the fund on date d (swaps included)."""
        x = self._days[f].get(d, {})
        size = self._na[f].get(d) or sum(v["value"] for v in x.values())
        return {k: v["value"] / size * 100 for k, v in x.items()} if size else {}

    def window(self, f, d, n, partial=False):
        """Fund f on date d against n files earlier (or as far back as there is, if partial)."""
        ds = self.dates[f]
        if d not in self._days[f]:
            return None
        i = ds.index(d)
        n = min(n, i) if partial else n
        if n < 1 or i < n:
            return None
        key = (f, i, n)
        if key not in self._memo:
            self._memo[key] = compare(self._days[f], ds, i, n, self._so[f], self._na[f], self._splits[f],
                                      *self.handed.get(f, ({}, {})))
        return self._memo[key]

    def theme_moves(self, r, f):
        """theme -> net points of the fund moved in (+) or out (-) by choice."""
        net = defaultdict(float)
        for k, x in r["bought"].items():
            net[self.theme(k, f)] += x["pts"]
        for k, x in r["sold"].items():
            net[self.theme(k, f)] -= x["pts"]
        return net

    def page(self, all_dates, all_flows):
        """docs/data/signals/buildups.json: the latest 5- and 20-day windows."""
        out = {"windows": {}, "rules": {"points": MIN_POINTS, "times": MIN_TIMES, "theme_points": THEME_POINTS,
                                        "theme_companies": THEME_COMPANIES}}
        recent = set(all_dates[-3:])          # a fund more than 2 days behind is left out
        for n in WINDOWS:
            builds, trims, rows = [], [], []
            themes = defaultdict(lambda: {"in": set(), "out": set(), "net": 0.0, "rot": 0.0, "cash": 0.0})
            pairs = defaultdict(lambda: [0.0, set()])
            spans = []
            for f in self.managers:
                ds = self.dates[f]
                if not ds or ds[-1] not in recent:
                    continue
                r = self.window(f, ds[-1], n, partial=True)
                if not r:
                    continue
                co = self.funds[f]["company"]
                spans.append((r["from"], r["to"], ds.index(r["to"]) - ds.index(r["from"])))
                for k, x in r["bought"].items():
                    if x["pts"] >= SHOW_POINTS:
                        nm, t = self.names.get(k, (k, ""))
                        builds.append({"id": k, "ticker": t, "name": nm, "fund": f, "company": co, "theme": self.theme(k, f),
                                       "w0": round(x["w0"], 2), "w1": round(x["w1"], 2), "pts": round(x["pts"], 2),
                                       "price_pts": round(x["w1"] - x["w0"] - x["pts"], 2), "days": x["days"], "new": x["new"],
                                       "times": round(x["times"], 2) if x["times"] else None, "rotated": round(r["rotated"] * 100),
                                       "paid": r["paid"], "score": round(score(x["pts"], r["rotated"]), 2), "big": is_build(x)})
                for k, x in r["sold"].items():
                    if x["pts"] >= SHOW_POINTS:
                        nm, t = self.names.get(k, (k, ""))
                        trims.append({"id": k, "ticker": t, "name": nm, "fund": f, "company": co, "theme": self.theme(k, f),
                                      "w0": round(x["w0"], 2), "w1": round(x["w1"], 2), "pts": round(x["pts"], 2),
                                      "left": round(x["left"] * 100), "big": is_trim(x)})
                for t, pts in self.theme_moves(r, f).items():
                    e = themes[t]
                    usd = pts / 100 * r["assets"]
                    e["net"] += usd
                    if pts > 0:
                        e["rot"] += usd * r["rotated"]
                        e["cash"] += usd * (1 - r["rotated"])
                    if abs(pts) >= THEME_POINTS:
                        e["in" if pts > 0 else "out"].add(co)
                # money that moved from one theme to another inside this fund
                tin, tout = defaultdict(float), defaultdict(float)
                for t, pts in self.theme_moves(r, f).items():
                    (tin if pts > 0 else tout)[t] += abs(pts) / 100 * r["assets"]
                I, O = sum(tin.values()), sum(tout.values())
                if I and O:
                    for t0, o in tout.items():
                        for t1, u in tin.items():
                            v = min(I, O) * (o / O) * (u / I)
                            if v >= 0.0025 * r["assets"]:
                                pairs[(t0, t1)][0] += v
                                pairs[(t0, t1)][1].add(co)
                rows.append({"fund": f, "company": co, "cash_in": round(r["cash_in"]),
                             "cash_pct": round(r["cash_in"] / r["assets"] * 100, 1),
                             "bought": round(r["bought_usd"]), "sold": round(r["sold_usd"]),
                             "bought_pct": round(r["bought_usd"] / r["assets"] * 100, 1),
                             "sold_pct": round(r["sold_usd"] / r["assets"] * 100, 1), "what": summary(r)})
            if not spans:
                continue
            days = max(s[2] for s in spans)
            cash = defaultdict(float)         # investor money into every tracked fund, index funds too
            start = statistics.mode(s[0] for s in spans)
            for f, by in all_flows.items():
                for d, v in by.items():
                    if d > start:
                        cash[self.funds[f].get("theme") or "Other"] += v
            for t in cash:
                themes[t]
            out["windows"][str(n)] = {
                "from": start, "to": max(s[1] for s in spans), "days": days, "full": days >= n, "funds": len(rows),
                "themes": sorted(({"theme": t, "building": sorted(e["in"]), "trimming": sorted(e["out"]), "net": round(e["net"]),
                                   "rotation": round(e["rot"]), "from_cash": round(e["cash"]), "investors": round(cash.get(t, 0))}
                                  for t, e in themes.items()), key=lambda x: (len(x["trimming"]) - len(x["building"]), -x["net"])),
                "rotations": sorted(({"from": a, "to": b, "usd": round(v[0]), "companies": sorted(v[1])}
                                     for (a, b), v in pairs.items() if a != b), key=lambda x: -x["usd"])[:25],
                "builds": sorted(builds, key=lambda x: -x["score"])[:200],
                "trims": sorted(trims, key=lambda x: -x["pts"])[:200],
                "fund_rows": sorted(rows, key=lambda x: -(x["bought_pct"] + x["sold_pct"]))}
        return out
