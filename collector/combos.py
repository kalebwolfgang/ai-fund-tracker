"""Combos: when several managers' moves point the same way, pretend to buy what they point at.

Plain Python, no AI, no real money. Twelve combos, fixed on Dec 21, 2026 so the test stays honest
(trying dozens would make some look good by luck). Six buy a CATEGORY's ETF:

  same_stock   4+ companies bought the same stock within 20 trading days -> the stock's category
  same_theme   4+ companies bought anything in a category, at least 3 buying for each one selling
  quiet        3+ companies buying a category (2+ for each seller) while its ETF is even with or behind SPY
               over those 20 days: buying before the price moves
  relay        a niche company (Scout) started buying a category first, then 2+ bigger managers followed
  rotation     2+ companies each sold one category to buy another -> the one bought
  vs_crowd     3+ companies buying a category (2+ for each seller) while investors pulled 1%+ out of its funds

Three buy ONE STOCK, compared with SPY and with its own category's ETF (is the group's stock better
than just owning the category?):

  stock_same   4+ companies bought the same stock within 20 trading days -> that stock
  stock_pick   4+ companies are buying a category, and more than half of them (3+) bought the same
               stock in it -> the stock most of them picked
  stock_core   4+ companies are buying a category, and at least three quarters of them own the same
               stock, with no more of them selling it than buying -> the stock most of them own

Three more buy ONE STOCK by points, to learn how much a topic fund should count against a general one
(added the same day, before any real trade):

  points_mix      both kinds bought it and it has 5+ points -> that stock
  points_topic    3+ companies' topic funds bought it, no general fund did
  points_general  3+ companies' general funds bought it, no topic fund did

A TOPIC FUND (optics, space, health ...) can only own its topic. Buying there says which stock is
best, never that the topic itself is a good idea. A GENERAL FUND (growth, broad tech, AI) could
have bought anything. So for a stock: a topic fund inside its own topic is 1 point, a general fund
is 2, a topic fund outside its topic is 0. Each company counts once per kind, and sellers take away
the same points. For a CATEGORY only general funds count (Relay is the one exception: there the
niche company that goes first can be a topic fund).

"Buying" means shares bought by choice (collector/buildup.py): price gains and evenly spread new
cash don't count, and only manager-run funds count.

Three short ones buy ONE STOCK and hold it 5 trading days, compared with SPY and QQQ (added
Dec 24, 2026; rules in collector/dips.py): dip_buyer, breather and tug_of_war.

THE PRETEND TRADE. One ETF per category, fixed ahead of time in category_etfs.csv. Bought at the
first close after the tracker GOT the data (known_at), never by the date on the holdings: some
companies post days late, and those days count against the trade. Then checked 5, 10 and 21 trading days later (21 is about a
month, the main score), with dividends counted. Each trade is compared with SPY and with the
average of all the category ETFs over the same days: what picking a category at random would have
made. A combo is only worth something if it beats both. A second score sells early, at the first
close after half of the companies that started it are net sellers of the category.

data/paper/combos.csv is only ever added to. A trade that fired because of a mistake in the tracker (not
one that just lost money) is listed with its reason in data/paper/voided.csv: it stays visible, isn't
scored, and doesn't stop the same combo from firing for real.
 Rows from before the rules existed are marked
"practice" and never scored. known_at is when the rule actually fired, so the pretend buy can
only be at a close that hadn't happened yet.
"""
import csv
import datetime as dt
import os
import statistics
from collections import defaultdict

from collector import common, dips, market, paused, prices

LEDGER = os.path.join(common.DATA, "paper", "combos.csv")
VOIDED = os.path.join(common.DATA, "paper", "voided.csv")          # combo, date, id, reason, noted
COLUMNS = ["combo", "kind", "date", "known_at", "logged", "theme", "etf", "id", "symbol", "name", "abroad", "companies", "detail"]
LOOK = 20                 # trading days looked back
CHECKS = (5, 10, 21)
MAIN = 21
COOLDOWN = 21             # trading days before the same combo can fire again on the same category
REFILL = 3                # late files can still complete a combo for the last few days
START = "2026-12-21"      # holdings from before this day are practice: the rules didn't exist yet
RELAY_DAYS = 30           # bigger managers must follow the niche company within this many trading days
STOCK_PTS = 0.1           # a company bought a stock when a fund added at least this % of itself
THEME_PTS = 0.25          # a company is buying (or selling) a category at this net % of a fund
ROTATE_PTS = 1.0          # a rotation: at least this % of a fund out of one category and into another
OUTFLOW = -0.01           # investors pulled this share out of a category's funds
GENERAL = {"AI and software", "Broad tech", "Growth and innovation"}      # fund themes that can own nearly anything
TOPIC_POINTS, GENERAL_POINTS, ENOUGH = 1, 2, 5       # first guesses: let the three groups' results settle them
ALONE = 3                 # companies needed when only one kind of fund is buying
OWN_PCT = 0.5             # a company owns a stock when it is at least this % of one of its funds
STOCK_COMBOS = [
    ("stock_same", "Same stock", "4 or more companies bought this stock within a month"),
    ("stock_pick", "Group favorite", "4 or more companies are buying the category, and more than half of them bought this stock"),
    ("stock_core", "Shared holding", "4 or more companies are buying the category, and at least 3 out of 4 of them own this stock"),
]
POINT_COMBOS = [
    ("points_mix", "Topic and general together", "Both kinds of fund bought it, adding up to 5 or more points"),
    ("points_topic", "Topic funds only", "Topic funds from 3 or more companies bought it, and no general fund did"),
    ("points_general", "General funds only", "General funds from 3 or more companies bought it, and no topic fund did"),
]
COMBOS = [
    ("same_stock", "Same stock", "4 or more companies bought the same stock within a month"),
    ("same_theme", "Same category, different stocks", "4 or more companies bought anything in the category, with few selling"),
    ("quiet", "Quiet build", "3 or more companies are buying while the category's ETF is even with or behind SPY"),
    ("relay", "Relay", "A niche company bought first, then 2 or more bigger managers followed"),
    ("rotation", "Rotation", "2 or more companies sold one category to buy this one"),
    ("vs_crowd", "Managers against the crowd", "3 or more companies are buying while investors pull money out of the category's funds"),
]


SHORT = {k for k, _, _ in dips.RULES}         # held 5 trading days, compared with QQQ instead of a category ETF
SHORT_MAIN = 5
BY_STOCK = {"stock_same", "points_mix", "points_topic", "points_general"} | SHORT     # these can fire for several stocks in a category


def main_check(combo):
    return SHORT_MAIN if combo in SHORT else MAIN


def cooldown(combo):
    return dips.AGAIN.get(combo, SHORT_MAIN) if combo in SHORT else COOLDOWN


def category_etfs():
    with open(os.path.join(common.ROOT, "category_etfs.csv"), encoding="utf-8") as f:
        return {r["theme"]: r["etf"] for r in csv.DictReader(f)}


def topic_owners(builds, d):
    """theme -> stock -> how many of our funds on that theme own it: a stock can be part of a topic
    even when its label says something else (a Chinese optics company is labeled China)."""
    out = defaultdict(lambda: defaultdict(set))
    for f, days in builds.all_held.items():
        t = builds.funds[f].get("theme") or ""
        ds = [x for x in days if x <= d] if t and t not in GENERAL else []
        if ds:
            for k in days[max(ds)]:
                out[t][k].add(f)
    return out


def points(p, k):
    """Points for a stock: buyers minus sellers."""
    n = lambda key: len(p[key].get(k, ()))
    return TOPIC_POINTS * (n("topic_buy") - n("topic_sell")) + GENERAL_POINTS * (n("gen_buy") - n("gen_sell"))


def picture(builds, d, first_buy):
    """What managers did in the 20 trading days up to d, by category."""
    in_topic = topic_owners(builds, d)
    company, bucket = {}, {}
    for f in builds.managers:
        company[f], bucket[f] = builds.funds[f]["company"], builds.funds[f]["bucket"]
    p = {"buy": defaultdict(set), "lead": defaultdict(set), "sell": defaultdict(set), "stock": defaultdict(set), "rotate": defaultdict(dict),
         "topic_buy": defaultdict(set), "topic_sell": defaultdict(set), "gen_buy": defaultdict(set), "gen_sell": defaultdict(set),
         "stock_sell": defaultdict(set), "own": defaultdict(dict),
         "themes": builds.area_of}
    for f in builds.managers:
        ds = [x for x in builds.dates[f] if x <= d]
        if not ds:
            continue
        r = builds.window(f, ds[-1], LOOK, partial=True)
        if not r:
            continue
        c = company[f]
        mine = builds.funds[f].get("theme") or ""
        general = mine in GENERAL
        for side, moved in (("buy", r["bought"]), ("sell", r["sold"])):
            for k, x in moved.items():
                if x["pts"] < STOCK_PTS:
                    continue
                if general:
                    p["gen_" + side][k].add(c)
                elif builds.area_of.get(k) == mine or len(in_topic[mine].get(k, set()) - {f}) >= 2:
                    p["topic_" + side][k].add(c)
        for k, x in r["bought"].items():
            if x["pts"] >= STOCK_PTS:
                p["stock"][k].add(c)
        for k, x in r["sold"].items():
            if x["pts"] >= STOCK_PTS:
                p["stock_sell"][k].add(c)
        held = builds.held(f, ds[-1])
        for k, w in held.items():
            if w >= OWN_PCT:
                p["own"][k][c] = max(w, p["own"][k].get(c, 0))
        net = builds.theme_moves(r, f)
        if not general:                                 # can only own its topic: no say on categories
            for t, v in net.items():
                if v >= THEME_PTS and bucket[f] == "Scout":
                    p["lead"][t].add(c)
                    first_buy.setdefault((c, bucket[f], t), d)
            continue
        for t, v in net.items():
            if v >= THEME_PTS:
                p["buy"][t].add(c)
                first_buy.setdefault((c, bucket[f], t), d)
            elif v <= -THEME_PTS:
                p["sell"][t].add(c)
        out = [t for t, v in net.items() if v <= -ROTATE_PTS]
        for t, v in net.items():
            if v >= ROTATE_PTS and out:
                p["rotate"][t].setdefault(c, set()).update(out)
    for kind in ("topic_", "gen_"):                   # a company on both sides counts on neither
        for k in set(p[kind + "buy"]) & set(p[kind + "sell"]):
            both = p[kind + "buy"][k] & p[kind + "sell"][k]
            p[kind + "buy"][k] -= both
            p[kind + "sell"][k] -= both
    for k in set(p["stock"]) & set(p["stock_sell"]):
        both = p["stock"][k] & p["stock_sell"][k]
        p["stock"][k] -= both
        p["stock_sell"][k] -= both
    for t in set(p["buy"]) | set(p["sell"]):          # a company on both sides counts on neither
        both = p["buy"][t] & p["sell"][t]
        p["buy"][t] -= both
        p["sell"][t] -= both
    for k in [k for k in first_buy if k[0] not in p["buy"][k[2]] and k[0] not in p["lead"][k[2]]]:
        del first_buy[k]                              # stopped buying: a later start is a new start
    return p


def investor_flow(funds, stats, dates):
    """theme -> share of its funds' money that investors added or pulled over `dates`."""
    num, den = defaultdict(float), defaultdict(float)
    for f, v in funds.items():
        st = stats.get(f, {})
        ds = [x for x in dates if (st.get(x) or {}).get("shares_outstanding")]
        if len(ds) < 2:
            continue
        a, b = st[ds[0]], st[ds[-1]]
        size = b.get("net_assets_usd") or 0
        num[v.get("theme") or ""] += (1 - a["shares_outstanding"] / b["shares_outstanding"]) * size
        den[v.get("theme") or ""] += size
    return {t: num[t] / den[t] for t in den if den[t]}


def behind_spy(tr, etf, d):
    """The ETF's return minus SPY's over the 20 trading days up to d (in points), or None."""
    days = [x for x in sorted(tr.get("SPY", {})) if x <= d and x in tr.get(etf, {})]
    if len(days) <= LOOK:
        return None
    a, b = days[-LOOK - 1], days[-1]
    return ((tr[etf][b] / tr[etf][a]) - (tr["SPY"][b] / tr["SPY"][a])) * 100


def fires(p, first_buy, flow, tr, etfs, builds):
    """[(combo, theme, companies, detail)] true on this day."""
    out = []
    names = lambda cs: ", ".join(sorted(cs))
    best = {}
    for k, cs in p["stock"].items():
        t = builds.area_of.get(k)
        if len(cs) >= 4 and t in etfs and len(cs) > len(best.get(t, (0, ()))[1]):
            best[t] = (k, cs)
    for t, (k, cs) in best.items():
        n = builds.names.get(k, (k, ""))
        out.append(("same_stock", t, cs, f"{len(cs)} companies bought {n[1] or n[0]}"))
    for t in etfs:
        b, s = p["buy"].get(t, set()), p["sell"].get(t, set())
        note = f"{len(b)} companies buying, {len(s)} selling"
        if len(b) >= 4 and len(b) >= 3 * len(s):
            out.append(("same_theme", t, b, note))
        if len(b) >= 3 and len(b) >= 2 * len(s):
            gap = behind_spy(tr, etfs[t], d=p["date"])
            if gap is not None and gap <= 0:
                out.append(("quiet", t, b, note + f"; {etfs[t]} {gap:+.1f} points against SPY"))
            if flow.get(t) is not None and flow[t] <= OUTFLOW:
                out.append(("vs_crowd", t, b, note + f"; investors pulled {-flow[t] * 100:.1f}% out of its funds"))
        starts = {(c, bk): day for (c, bk, x), day in first_buy.items() if x == t}
        scouts = {c: day for (c, bk), day in starts.items() if bk == "Scout"}
        if scouts:
            lead = min(scouts.values())
            who = min(scouts, key=lambda c: (scouts[c], c))
            late = p["days"][min(p["days"].index(lead) + RELAY_DAYS, len(p["days"]) - 1)]
            follow = {c for (c, bk), day in starts.items() if bk != "Scout" and c != who and lead < day <= late}
            before = {c for (c, bk), day in starts.items() if bk != "Scout" and c != who and day <= lead}
            if len(follow) >= 2 and not before:
                out.append(("relay", t, follow | {who}, f"{who} started {lead}, then {names(follow)}"))
        rot = p["rotate"].get(t, {})
        if len(rot) >= 2:
            src = sorted({x for v in rot.values() for x in v})
            out.append(("rotation", t, set(rot), f"{len(rot)} companies sold {', '.join(src[:3])} to buy it"))
    return out


def stock_fires(p, etfs, builds):
    """[(combo, theme, companies, detail, stock ID)] true on this day."""
    out = []
    weight = lambda k: sum(p["own"].get(k, {}).values())
    for k, cs in p["stock"].items():
        if len(cs) >= 4 and builds.area_of.get(k) in etfs:
            out.append(("stock_same", builds.area_of[k], cs, f"{len(cs)} companies bought it, {len(p['stock_sell'].get(k, ()))} sold", k))
    for k in set(p["topic_buy"]) | set(p["gen_buy"]):
        t = builds.area_of.get(k)
        a, b = p["topic_buy"].get(k, set()), p["gen_buy"].get(k, set())
        if t not in etfs:
            continue
        note = f"{len(a)} topic and {len(b)} general; {points(p, k)} points"
        less = len(p["topic_sell"].get(k, ())) + len(p["gen_sell"].get(k, ()))
        note += f", {less} selling" if less else ""
        if a and b and points(p, k) >= ENOUGH:
            out.append(("points_mix", t, a | b, note, k))
        elif not b and not p["gen_sell"].get(k) and len(a) >= ALONE and points(p, k) >= ALONE * TOPIC_POINTS:
            out.append(("points_topic", t, a, note, k))
        elif not a and not p["topic_sell"].get(k) and len(b) >= ALONE and points(p, k) >= ALONE * GENERAL_POINTS:
            out.append(("points_general", t, b, note, k))
    for t in etfs:
        group = p["buy"].get(t, set())
        if len(group) < 4:
            continue
        mine = [k for k in sorted(set(p["stock"]) | set(p["own"])) if builds.area_of.get(k) == t]
        pick = max(mine, key=lambda k: (len(p["stock"].get(k, set()) & group), weight(k)), default=None)
        cs = p["stock"].get(pick, set()) & group
        if len(cs) >= 3 and 2 * len(cs) > len(group):
            out.append(("stock_pick", t, cs, f"{len(group)} companies are buying {t}; {len(cs)} of them bought this stock", pick))
        calm = [k for k in mine if len(p["stock_sell"].get(k, set()) & group) <= len(p["stock"].get(k, set()) & group)]
        core = max(calm, key=lambda k: (len(set(p["own"].get(k, {})) & group), weight(k)), default=None)
        cs = set(p["own"].get(core, {})) & group
        if len(cs) >= 3 and 4 * len(cs) >= 3 * len(group):
            out.append(("stock_core", t, cs, f"{len(group)} companies are buying {t}; {len(cs)} of them own this stock", core))
    return out


def _known(known, builds, d, companies):
    """When the last file behind this came in."""
    ts = [known[(f, x)] for f in builds.managers if builds.funds[f]["company"] in companies
          for x in [max((y for y in builds.dates[f] if y <= d), default=None)] if x and (f, x) in known]
    return max(ts, default="")


def voided():
    if not os.path.exists(VOIDED):
        return {}
    with open(VOIDED, newline="", encoding="utf-8") as f:
        return {(r["combo"], r["date"], r["id"]): r["reason"] for r in csv.DictReader(f)}


def build(all_dates, builds, funds, stats, known, slim=None, px=None, traded=None):
    etfs = category_etfs()
    tr = market.total_returns(set(etfs.values()) | {"SPY", "QQQ"})
    days = sorted(tr.get("SPY", {}))
    rows, fresh = [], not os.path.exists(LEDGER)
    if not fresh:
        with open(LEDGER, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    void = voided()
    good = [r for r in rows if (r["combo"], r["date"], r["id"]) not in void]
    pos = {d: i for i, d in enumerate(all_dates)}
    first_buy, sellers, added, now = {}, {}, [], None
    symbol, listed = market.symbols_by_id(), prices.exchanges()
    if px is None:
        px, traded = dips.load_prices(slim or {}, listed, symbol)
    short_days = [d for d in sorted(px) if common.is_trading_day(dt.date.fromisoformat(d))]
    ready = dips.ready_day(px, short_days)
    for i, d in enumerate(all_dates):
        p = picture(builds, d, first_buy)
        p["date"], p["days"] = d, all_dates
        sellers[d] = {**p["sell"], **p["stock_sell"]}
        now = p
        if i == 0 or i < len(all_dates) - REFILL and not fresh or d < START and not fresh:
            continue
        flow = investor_flow(funds, stats, all_dates[max(0, i - LOOK):i + 1])
        p["flow"] = flow
        if paused.off("combos"):
            continue
        found = [(*x, "") for x in fires(p, first_buy, flow, tr, etfs, builds)] + stock_fires(p, etfs, builds)
        if d == ready and d >= dips.START:
            found += dips.fires(px, traded, builds, d, short_days)
        for combo, t, cs, detail, k in found:
            live = d >= START
            if any(live == (r["logged"] == "live") and r["combo"] == combo and r["theme"] == t and (combo not in BY_STOCK or r["id"] == k) and r["date"] in pos and abs(pos[r["date"]] - i) < cooldown(combo)
                   for r in good + added):
                continue
            if combo in ("points_topic", "points_general") and any(     # keeps the three groups apart
                    r["combo"] == "points_mix" and r["id"] == k and r["date"] in pos and i - pos[r["date"]] < COOLDOWN
                    for r in good + added):
                continue
            name = (builds.names.get(k) or ("",))[0] if k else ""
            added.append({"combo": combo, "kind": "stock" if k else "category", "id": k, "name": name,
                          "symbol": symbol.get(k, "") if k else etfs[t],
                          "abroad": "yes" if k and "US" not in listed.get(k, {"US"}) else "", "date": d, "known_at": common.COLLECTED_AT,
                          "logged": "live" if live else "practice", "theme": t, "etf": "QQQ" if combo in SHORT else etfs[t],
                          "companies": "|".join(sorted(cs)), "detail": detail})
    if added or fresh:
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            if fresh:
                w.writeheader()
            w.writerows(added)
        rows += added
    own = market.carry_stopped(market.total_returns({r["symbol"] for r in rows if r["kind"] == "stock"}, "stocks"), days)
    tr = {**own, **tr}
    trades = [_score(r, tr, days, etfs, all_dates, sellers, known, builds, void) for r in rows]
    return {"checks": list(CHECKS), "main": MAIN, "combos": [_total(k, n, h, trades) for k, n, h in COMBOS],
            "point_combos": [_total(k, n, h, trades) for k, n, h in POINT_COMBOS],
            "short_combos": [_total(k, n, h, trades) for k, n, h in dips.RULES], "short_main": SHORT_MAIN,
            "points": _point_board(now, builds) if now else [], "enough": ENOUGH,
            "stock_combos": [_total(k, n, h, trades) for k, n, h in STOCK_COMBOS],
            "trades": sorted(trades, key=lambda t: (t["date"], t["combo"]), reverse=True)[:300],
            "board": _board(now, etfs, tr) if now else [], "prices_to": days[-1] if days else None,
            "start": START, "through": all_dates[-1] if all_dates else None}


def _change(tr, s, a, b):
    x = tr.get(s, {})
    return (x[b] / x[a] - 1) * 100 if a in x and b in x else None


def _against(tr, trade, etfs, a, b):
    """The trade's return, and its lead on SPY and on `any`: for a category the average of all the
    category ETFs, for a stock its own category's ETF (QQQ for the short trades)."""
    r, spy = _change(tr, trade["symbol"], a, b), _change(tr, "SPY", a, b)
    peers = [trade["etf"]] if trade["kind"] == "stock" else sorted(set(etfs.values()))
    rest = [v for v in (_change(tr, e, a, b) for e in peers) if v is not None]
    if r is None or spy is None:
        return None
    return {"ret": round(r, 2), "spy": round(r - spy, 2), "any": round(r - statistics.mean(rest), 2) if rest else None}


def _score(r, tr, days, etfs, all_dates, sellers, known, builds, void=()):
    t = dict(r, companies=r["companies"].split("|"), buy=None, results={}, early=None)
    if r["logged"] == "practice":
        t["status"] = "practice"
        return t
    if (r["combo"], r["date"], r["id"]) in void:
        t["status"], t["why"] = "voided", void[(r["combo"], r["date"], r["id"])]
        return t
    if r["kind"] == "stock" and r["symbol"] not in tr and prices.first_close(r["known_at"], days):
        t["status"] = "no price"             # fetched on the next run, unless the source can't find it
        return t
    # Days both the stock and SPY traded (see market.carry_stopped for one that stopped), so every comparison covers the same days.
    days = [d for d in days if d in tr.get(r["symbol"], {})] if r["symbol"] in tr else days
    buy = prices.first_close(r["known_at"], days, bool(r["abroad"]))
    if not buy:
        t["status"] = "waiting"
        return t
    i = days.index(buy)
    t["buy"] = buy
    for n in CHECKS:
        if i + n < len(days):
            t["results"][str(n)] = _against(tr, r, etfs, buy, days[i + n])
    end = days[i + MAIN] if i + MAIN < len(days) else None
    for d in [] if r["combo"] in SHORT else all_dates:                      # did half of the companies behind it turn into sellers?
        if d <= r["date"]:
            continue
        left = set(t["companies"]) & sellers.get(d, {}).get(r["id"] or r["theme"], set())
        if 2 * len(left) >= len(t["companies"]):
            out = prices.first_close(_known(known, builds, d, left), days, bool(r["abroad"]))
            if out and out > buy and (end is None or out < end):
                t["early"] = dict(_against(tr, r, etfs, buy, out) or {}, sold=out)
            break
    t["late"] = sum(1 for d in days if r["date"] < d <= buy) - 1      # days lost to late files
    t["status"] = "done" if t["results"].get(str(main_check(r["combo"]))) else "sold early" if t["early"] else "holding"
    return t


def _total(key, name, help_, trades):
    ts = [t for t in trades if t["combo"] == key and t["logged"] != "practice" and t["status"] != "voided"]
    out = {"key": key, "name": name, "help": help_, "fired": len(ts)}
    for n in CHECKS:
        done = [t["results"][str(n)] for t in ts if t["results"].get(str(n))]
        both = [x for x in done if x["any"] is not None]
        out[str(n)] = {"n": len(done),
                       "ret": round(statistics.mean(x["ret"] for x in done), 2) if done else None,
                       "spy": round(statistics.mean(x["spy"] for x in done), 2) if done else None,
                       "any": round(statistics.mean(x["any"] for x in both), 2) if both else None,
                       "beat": round(100 * sum(x["spy"] > 0 and x["any"] > 0 for x in both) / len(both)) if both else None}
    return out


def _point_board(p, builds):
    """The stocks with the most points now, two companies or more."""
    out = []
    for k in set(p["topic_buy"]) | set(p["gen_buy"]):
        a, b = p["topic_buy"].get(k, set()), p["gen_buy"].get(k, set())
        if len(a | b) < 2:
            continue
        name, tick = (list(builds.names.get(k) or ("", "")) + [""])[:2]
        out.append({"id": k, "ticker": tick, "name": name, "theme": builds.area_of.get(k) or "", "points": points(p, k),
                    "topic": sorted(a), "general": sorted(b),
                    "selling": sorted(p["topic_sell"].get(k, set()) | p["gen_sell"].get(k, set()))})
    return sorted(out, key=lambda x: (-x["points"], x["name"], x["id"]))[:40]


def _board(p, etfs, tr):
    """Where every category stands today, to see what is close to firing."""
    out = []
    for t, e in etfs.items():
        top = max((len(cs) for k, cs in p["stock"].items() if p["themes"].get(k) == t), default=0)
        gap = behind_spy(tr, e, p["date"])
        flow = p.get("flow", {}).get(t)
        out.append({"theme": t, "etf": e, "buying": sorted(p["buy"].get(t, ())), "selling": sorted(p["sell"].get(t, ())),
                    "top_stock": top, "rotating": len(p["rotate"].get(t, {})),
                    "gap": None if gap is None else round(gap, 1), "flow": None if flow is None else round(flow * 100, 1)})
    return sorted(out, key=lambda x: (len(x["selling"]) - len(x["buying"]), x["theme"]))
