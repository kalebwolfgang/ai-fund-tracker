"""Every stock the funds own, filed under a trend, and checked every day (added Dec 26, 2026).

  data/labels/trends.csv        the trends: 315 since Dec 27, 2026, when the whole market was split as finely as the AI side
                                (before that: the first 100, plus 30 broad ones for everything else)
  data/labels/trend_homes.csv   where each stock belongs, kept by hand. Edit `trend` to move a stock; the log notes the move.
                                `real_name`: the company's name now, where the funds' files still have an old one
  data/labels/trend_log.csv     every stock filed, taken out or moved, with the date. Only ever added to
  data/labels/trend_stocks.csv  what is in each trend right now, for reading. Written from the log. `us_ticker` is the stock's
                                own ticker in the US, blank when it has none. USE THAT ONE FOR US PRICES, never `ticker`:
                                funds write DG for Vinci in Paris, and DG in the US is Dollar General (7 such pairs, and
                                about 20 stocks in all, on Dec 27, 2026). `ticker` has the exchange added where that happens

THE RULE: only stocks a tracked fund owns right now are in a trend. "Owns" means it is in the newest file of
at least one fund. Every run compares that with the log:
  added     a fund owns a stock that wasn't on the list. Its home comes from trend_homes.csv, else from the main stocks
            in topics.csv. A stock in neither waits under "Needs a trend" with a few suggestions, because guessing from
            who owns it was right only about 1 time in 4 (tested Dec 26, 2026). It is never dropped into a trend by a guess.
            A shared ticker alone proves nothing: "BW" was Materion in one fund's file and is Babcock & Wilcox in the US.
            The official listing (data/securities.csv) or the name has to match too, and the price tracker must not have
            found a different company under that ticker (data/market/stocks_state.csv)
  sold out  the last fund that owned it sold all of it
  moved     its home in trend_homes.csv changed
  taken off its home was set to "Not a stock" (a leftover payout right, cash and the like)
  renamed   the same stock under a new ID (same ticker, or a buyout or name change), so it isn't a sale and a purchase
A stock is not called sold out while the file of a fund that owned it looks broken (it lost half its lines), and
if more than 5% of the list vanishes at once, nothing is taken out for 3 days. The first account, in collector/trends.py,
does not read this list (the second, in collector/niches.py, does): its 100 topics stay as they were when it started, so some have the name of a trend that has
since been split. Plain Python, no AI.
"""
import csv
import datetime as dt
import json
import os
import re
from collections import Counter, defaultdict

from collector import common, prices

FOLDER = os.path.join(common.DATA, "labels")
LOG = "trend_log.csv"
COLUMNS = ["date", "known_at", "action", "id", "ticker", "name", "trend", "funds", "note"]
WAITING, SKIP = "Needs a trend", "Not a stock"
MOST_GONE = 0.05


def _read(name):
    path = os.path.join(FOLDER, name)
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _plain(ticker):
    """One spelling for a ticker: "ABSI US" and "ABSI" are the same, and so are "3081 TT (Taipei...)" and "3081 TT"."""
    t = re.sub(r" \(.*", "", (ticker or "").strip())
    return re.sub(r" (US|UQ|UN|UW|UR|UA)$", "", t)


def _dots(t):
    return (t or "").upper().replace("/", ".").replace("-", ".").rstrip(".")


COUNTRY = {"C1": "CH", "C2": "CH", "JT": "JP", "UN": "US", "UW": "US", "UQ": "US", "UR": "US", "UA": "US"}
ABROAD = {v: COUNTRY.get(k, k) for k, v in reversed(prices.SUFFIX.items())}      # .AX -> AU
BULK = "the whole market split, Dec 27, 2026"      # moves made all at once: in the log, but not shown as news on the page
FILLER = {"the", "inc", "corp", "group", "holding", "holdings", "company", "international", "technologies", "technology",
          "china", "shanghai", "shenzhen", "beijing", "american", "first", "united", "national", "new", "global"}


def _listings():
    """stock ID -> its official (ticker, country) pairs."""
    out = defaultdict(set)
    path = os.path.join(common.DATA, "securities.csv")
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                code = (r["exch_code"] or "").split(" ")[0]
                if r["ticker"] and code:
                    out[r["security_id"]].add((r["ticker"], COUNTRY.get(code, code)))
    return out


def _wrong_prices():
    """Price symbols where the price tracker found a different company than the one the funds own."""
    path = os.path.join(common.DATA, "market", "stocks_state.csv")
    if not os.path.exists(path):
        return set()
    with open(path, newline="", encoding="utf-8") as f:
        return {r["symbol"] for r in csv.DictReader(f) if r["status"] == "different company"}


def _words(name):
    return [w for w in re.findall(r"[a-z0-9]+", (name or "").lower()) if w not in FILLER]


def _alike(a, b):
    a, b = _words(a), _words(b)
    return bool(a and b) and (a == b or a[0] == b[0] and len(a[0]) > 3)


def current(log):
    """id -> its last row in the log, for stocks that are on the list."""
    now = {}
    for r in log:
        if r["action"] in ("sold out", "renamed from", "taken off"):
            now.pop(r["id"], None)
        else:
            now[r["id"]] = r
    return now


class Homes:
    def __init__(self):
        self.trends = {r["trend"]: r for r in _read("trends.csv")}
        rows = [r for r in _read("trend_homes.csv") if r["trend"] in self.trends or r["trend"] == SKIP]
        self.by_id = {r["id"]: r["trend"] for r in rows}
        self.also = {r["id"]: [x for x in r["also"].split("; ") if x] for r in rows}
        self.names = {r["id"]: r["real_name"] for r in rows if r.get("real_name")}
        self.listing, self.wrong = _listings(), _wrong_prices()
        self.symbols = {r["id"]: r["symbol"] for r in _read("price_symbols.csv")}
        self.rows = defaultdict(list)
        self.by_ticker, twice = {}, set()
        for r in rows:
            t = _plain(r["ticker"])
            self.rows[t].append(r)
            if t and self.by_ticker.setdefault(t, r["trend"]) != r["trend"]:
                twice.add(t)                             # two companies share it (ORA is Orange and Ormat), so it proves nothing
        self.by_ticker = {t: x for t, x in self.by_ticker.items() if t not in twice}
        # A company on the first list of 100 that no fund owned yet goes where that list has it.
        self.listed = {}
        for t in _read("topics.csv"):
            if t["topic"] not in self.trends:
                continue                                 # that topic was split into finer trends, so a person has to choose
            for s in t["main"].split() + [x.strip() for x in t["foreign"].split("|") if x.strip()]:
                self.listed.setdefault(s, t["topic"])

    def us_ticker(self, i, ticker=""):
        """The stock's own ticker in the US, or "". The one the funds use when that is it, else one from a real
        exchange before a five-letter over-the-counter one (NVSEF)."""
        mine = sorted((t for t, c in self.listing.get(i, ()) if c == "US" and " " not in t),
                      key=lambda t: (_dots(t) != _dots(_plain(ticker)), len(t) == 5 and t[-1] in "FY", t))
        return mine[0] if mine else ""

    def shown(self, i, ticker):
        """The ticker to show. A foreign stock written without its exchange gets it added (Vinci: DG FP), so it can't be
        taken for the US company with the same letters. A ticker that is in no official listing of the stock (BW for
        Materion) becomes its US one, or the one its prices come under (MIN, a fund in the US, is MIN AU)."""
        t, pairs = (ticker or "").strip(), self.listing.get(i) or ()
        if not t or " " in t:
            return ticker
        here = sorted({c for x, c in pairs if _dots(x) == _dots(t)}, key=lambda c: (c not in prices.SUFFIX, c))
        if "US" in here:
            return t
        if here:
            return f"{t} {here[0]}"
        name, _, end = self.symbols.get(i, "").rpartition(".")
        return self.us_ticker(i) or (f"{name} {ABROAD['.' + end]}" if "." + end in ABROAD else t)

    def same(self, a, b):
        """Are these two rows with the same ticker the same company? By official listing first, then by name."""
        x, y = self.listing.get(a["id"]), self.listing.get(b["id"])
        return bool(x and y and x & y) or _alike(a["name"], b["name"])

    def trusted(self, s):
        """False when the price tracker found another company under this stock's ticker."""
        return prices.yahoo_symbol(s["ticker"] or "") not in self.wrong

    def of(self, s):
        """(trend, how it was found)"""
        if s["id"] in self.by_id:
            return self.by_id[s["id"]], "by hand"
        t = _plain(s["ticker"])
        known, listed = self.by_ticker.get(t, SKIP) != SKIP, t in self.listed
        if not t or not (known or listed):
            return WAITING, ""
        if self.trusted(s):
            if known and any(self.same(s, r) for r in self.rows[t]):
                return self.by_ticker[t], "same company as before"
            mine = tuple(t.rsplit(" ", 1)) if " " in t else (t, "US")
            if listed and (mine[0], COUNTRY.get(mine[1], mine[1])) in self.listing.get(s["id"], ()):
                return self.listed[t], "on the first list of 100"
        return WAITING, "Has the same ticker as another company, so check which one it is"


def suggestions(s, stock_list, place):
    """The trends that turn up most among what this stock's owners hold, for a person to choose from."""
    mine = {h["fund"] for h in s["holders"]}
    size, hits, base = Counter(), defaultdict(Counter), Counter(place.values())
    for x in stock_list:
        for h in x["holders"]:
            if h["fund"] in mine:
                size[h["fund"]] += 1
                hits[h["fund"]][place.get(x["id"], WAITING)] += 1
    score = Counter()
    for f in mine:
        for t, n in hits[f].items():
            if t not in (WAITING, SKIP, "Other"):
                score[t] += (n / size[f]) ** 2 / (size[f] ** .5 * (base[t] + 3) ** .5)
    return [t for t, _ in score.most_common(3)]


def _same_company():
    """ID of a second listing -> the ID its company goes by (listing_links.csv)."""
    path = os.path.join(common.ROOT, "listing_links.csv")
    if not os.path.exists(path):
        return {}
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.reader(x for x in f if not x.startswith("#")) if len(r) > 1]
    return {r[0]: r[1] for r in rows if r[0] != r[1]}


def _from_start(fund, stock, fund_dates):
    """Did a fund that was only just added to the tracker own this stock all along? Its first file has it.
    (A company's page can give two days at once, as Guinness Atkinson's does: day two isn't a purchase.)"""
    days = sorted(fund_dates.get(fund, []))
    if len(days) < 2:
        return True
    if len(days) > 3:
        return False
    path = common.holdings_path(fund, dt.date.fromisoformat(str(days[0])[:10]))
    if not os.path.exists(path):
        return False
    with open(path, newline="", encoding="utf-8") as f:
        return any(r.get("security_id") == stock for r in csv.DictReader(f))


def _broken(fund, fund_dates):
    """True when the fund's newest file has lost half its lines since the one before."""
    n = []
    for d in fund_dates.get(fund, [])[-2:]:
        path = os.path.join(common.DATA, "holdings", fund, f"{d}.csv")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                n.append(sum(1 for _ in f) - 1)
    return len(n) == 2 and n[1] < n[0] * .5


def audit(stock_list, before, funds, fund_dates, page=None):
    """Compares what the funds own with the log and writes down every difference.
    before: the stock list of the run before (docs/data/stocks.json), page: what that run returned.
    Returns docs/data/trend_list.json."""
    homes, log = Homes(), _read(LOG)
    now = current(log)
    owned = {s["id"]: s for s in stock_list if homes.by_id.get(s["id"]) != SKIP}
    old = {s["id"]: s for s in before or []}
    today, new = common.COLLECTED_AT[:10], []
    was_held, held_back = (page or {}).get("held_back") or {}, {}         # stock -> [its last owners, since when]

    def note(action, i, ticker, name, trend, n, text=""):
        new.append({"date": today, "known_at": common.COLLECTED_AT, "action": action, "id": i, "ticker": ticker,
                    "name": name, "trend": trend, "funds": n, "note": text})
    for i in [i for i in now if homes.by_id.get(i) == SKIP]:
        note("taken off", i, now[i]["ticker"], now[i]["name"], now[i]["trend"], 0, "Not a stock")
        del now[i]
    joined, merged = _same_company(), {}                 # merged: a company's main ID -> the listing it was in the log as
    for i in [i for i in now if i not in owned and joined.get(i) in owned]:      # still owned, under its company's main ID
        to = owned[joined[i]]
        note("taken off", i, now[i]["ticker"], now[i]["name"], now[i]["trend"], 0, f"Another listing of {to['name']}, which is on the list")
        merged[to["id"]] = now[i]["ticker"] or now[i]["name"]
        del now[i]
    gone = [i for i in now if i not in owned]
    fresh = [i for i in owned if i not in now]
    by_ticker = {_plain(now[i]["ticker"]): i for i in gone if _plain(now[i]["ticker"])}
    same = {}                                            # new ID -> the old one it replaces
    for i in fresh:
        j = by_ticker.get(_plain(owned[i]["ticker"]))
        if j and j not in same.values() and homes.trusted(owned[i]) and not (
                homes.listing.get(i) and homes.listing.get(j) and not homes.same(owned[i], now[j])):
            same[i] = j
    left = [i for i in gone if i not in same.values()]
    owners = {i: [h["fund"] for h in old[i]["holders"]] if i in old else was_held.get(i, [[]])[0] for i in left}
    dropped_all = {i for i in left if owners[i] and all(f not in funds for f in owners[i])}
    too_many = len(left) - len(dropped_all) > max(10, MOST_GONE * len(now))
    broken = {f for f in {f for w in owners.values() for f in w} if f in funds and _broken(f, fund_dates)}
    for i in left:
        r, who = now[i], owners[i]
        since_ = was_held.get(i, [[], today])[1]
        waited = (dt.date.fromisoformat(today) - dt.date.fromisoformat(since_)).days
        dropped = i in dropped_all
        if not dropped and (broken & set(who) or too_many and waited < 3):
            held_back[i] = [who, since_]
            continue
        note("sold out", i, r["ticker"], r["name"], r["trend"], 0,
             ("Only in funds that aren't tracked anymore: " if dropped else "Last owner: ") + ", ".join(who[:5]) if who else "")
    place = {i: r["trend"] for i, r in now.items()}
    for i in fresh:
        s = owned[i]
        trend, how = homes.of(s)
        n = len(s["holders"])
        if i in same:
            r = now[same[i]]
            note("renamed from", same[i], r["ticker"], r["name"], r["trend"], 0, f"Now {i}")
            note("renamed", i, s["ticker"], s["name"], trend if trend != WAITING else r["trend"], n, f"Was {same[i]}")
        elif not log:
            note("start", i, s["ticker"], s["name"], trend, n, how)
        else:
            who = ", ".join(sorted({h["company"] for h in s["holders"]})[:5])
            # A fund that was just added to the tracker owned its stocks already: that isn't a purchase.
            how_in = "Owned by funds just added to the tracker: " if all(_from_start(h["fund"], i, fund_dates) for h in s["holders"]) else "Bought by "
            if i in merged:                              # already on the list as its other listing: nobody bought anything
                note("added", i, s["ticker"], s["name"], trend, n, f"Was on the list as {merged[i]}, now under the company's main listing")
                continue
            note("added", i, s["ticker"], s["name"], trend, n, how_in + who + (f". {how}" if trend == WAITING and how else ""))
    for i, r in now.items():
        if i in owned:
            trend, _ = homes.of(owned[i])
            if trend != r["trend"] and trend != WAITING:
                note("moved", i, owned[i]["ticker"], owned[i]["name"], trend, len(owned[i]["holders"]), f"From {r['trend']}")
    if new:
        os.makedirs(FOLDER, exist_ok=True)
        first = not log
        with open(os.path.join(FOLDER, LOG), "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, COLUMNS, lineterminator="\n")
            if first:
                w.writeheader()
            w.writerows(new)
        log += new
    now = current(log)
    since = {}
    for r in log:
        if r["action"] in ("start", "added"):
            since[r["id"]] = r["date"]
        elif r["action"] == "renamed":
            since[r["id"]] = since.get(r["note"][4:], r["date"])
    _write_list(now, since, homes)
    waiting = [i for i, r in now.items() if r["trend"] == WAITING and i in owned]
    place = {i: r["trend"] for i, r in now.items()}
    if held_back:
        print(f"trend list: {len(held_back)} stocks vanished but were not called sold out yet (a fund file looks broken)")
    print(f"trend list: {len(now)} stocks in {len(set(place.values()))} trends, {len(new)} changes noted, {len(waiting)} waiting for a trend")
    groups = defaultdict(list)
    for i, r in now.items():
        s = owned.get(i, {})
        groups[r["trend"]].append([i, homes.shown(i, s.get("ticker", r["ticker"])), homes.names.get(i) or s.get("name", r["name"]), len(s.get("holders", [])), since.get(i, today)])
    order = list(homes.trends) + [WAITING]
    return {"through": max((ds[-1] for ds in fund_dates.values() if ds), default=today), "start": log[0]["date"] if log else today, "held_back": held_back, "stocks": len(now),
            "trends": [{"trend": t, "area": homes.trends.get(t, {}).get("area", ""), "help": homes.trends.get(t, {}).get("description", ""),
                        "first": "first 100" in homes.trends.get(t, {}).get("added", ""), "stocks": sorted(groups[t], key=lambda x: (-x[3], x[2]))}
                       for t in order if groups.get(t) or t in homes.trends],
            "waiting": [{"id": i, "ticker": homes.shown(i, owned[i]["ticker"]), "name": owned[i]["name"], "funds": len(owned[i]["holders"]), "since": since.get(i, today),
                         "maybe": suggestions(owned[i], stock_list, place)} for i in waiting],
            "log": [{**{k: r[k] for k in ("date", "action", "id", "note")}, "ticker": homes.shown(r["id"], r["ticker"]), "name": homes.names.get(r["id"]) or r["name"],
                     "trend": r["trend"] if r["trend"] in homes.trends or r["id"] not in now else now[r["id"]]["trend"]}
                    for r in reversed(log) if r["action"] not in ("start", "renamed from") and not r["note"].endswith(BULK)][:300]}


def _write_list(now, since, homes):
    area = {t: r["area"] for t, r in homes.trends.items()}
    rows = [[area.get(r["trend"], ""), r["trend"], homes.shown(i, r["ticker"]), homes.names.get(i) or r["name"], since.get(i, ""),
             "; ".join(homes.also.get(i, [])), i, homes.us_ticker(i, r["ticker"])]
            for i, r in now.items()]
    order = {t: n for n, t in enumerate(homes.trends)}
    rows.sort(key=lambda r: (order.get(r[1], 999), r[3].lower(), r[6]))
    path = os.path.join(FOLDER, "trend_stocks.csv")
    with open(path + ".new", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["area", "trend", "ticker", "name", "on_the_list_since", "also_fits", "id", "us_ticker"])
        w.writerows(rows)
    os.replace(path + ".new", path)


def previous(path):
    """What the last run wrote, read before this run replaces it."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)
