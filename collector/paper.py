"""Paper trading: log trading signals from the funds' moves and score them later.

No AI and no real money. Every daily build:
1. works out which signals fired on each collection day, using only data up to
   that day (no peeking ahead),
2. adds new ones to the ledger data/paper/signals.csv (old rows are never
   rewritten, so the record shows what fired at the time),
3. scores every signal: a pretend buy at the first market close AFTER the data
   behind it was actually in hand (no hindsight: some companies post days late),
   checked 1, 5, 10 and 20 collection days later against QQQ (SPY where QQQ has
   no price yet). A sell signal "wins" when the stock does worse than the benchmark.

WHEN A SIGNAL WAS KNOWN: each holdings file's collected_at (the moment the
tracker first saved it). A signal is known when the files that make it fire are
in: one fund's file for a single-fund signal, the 3rd company's file for
herding, the 2nd for an exit cluster, and every file of that day for holdings
and area signals. Days collected when the tracker first started (Dec 14-16, 2026)
show their setup time, which is later than they were really posted: a cautious
choice. The first build marks its rows "backfill"; later rows are "live".

Prices come from the funds' own files (the median price across the funds that
hold the stock that day). For a stock no fund holds anymore, collector/prices.py
saves Yahoo Finance closes (data/prices/outside.csv); a trade uses one source for
both ends, never a mix. Area signals are scored on the
area's theme funds (their average daily price change).

Index funds are left out of every signal, so their scheduled rebalances never
count; "manager" means a fund whose style in funds.csv is "active". The label is
per fund, not per company: many companies run both kinds. (Until Dec 21, 2026 it
was per company, and BlackRock's index funds made most of the "new buys". Rows
that only fired because of that stay in the ledger but aren't scored.) Moves on a day a whole
fund grew or shrank evenly (a resize) are left out too. Holdings-based signals
start once 90% of the funds have a file, so the first days don't fire everything.
"""
import csv
import datetime as dt
import glob
import os
import statistics
from collections import defaultdict
from zoneinfo import ZoneInfo

from collector import buildup, common, market, paused, prices

LEDGER = os.path.join(common.DATA, "paper", "signals.csv")
COLUMNS = ["signal", "date", "known_at", "logged", "side", "kind", "id", "ticker", "name", "detail"]
HORIZONS = (1, 5, 10, 20)
ET = ZoneInfo("America/New_York")
WINDOW = 5            # collection days looked back for herding, exits and area sums
COOLDOWN = 20         # collection days before the same signal can fire again on the same thing
STYLE_FIX = "2026-12-21"   # rows up to this date were logged with per-company labels
REFILL = 3            # collection days at the end of the ledger that may still get late rows

SIGNALS = [
    # key, side, kind (stock or area), name, what it means
    ("herding", "buy", "stock", "Herding",
     "3 or more fund companies (not index funds) bought it new within 5 days"),
    ("big_bet", "buy", "stock", "Big new bet",
     "A manager opened a new position at 2% or more of the fund"),
    ("against_flow", "buy", "stock", "Buying against the flow",
     "A manager bought or added while money was leaving the fund"),
    ("early", "buy", "stock", "Early before the crowd",
     "3 or more manager companies hold it and no index fund does yet"),
    ("area_turn", "buy", "area", "Area turning",
     "Managers' net dollars into an area flipped from out to in over 5 days"),
    ("new_buy", "buy", "stock", "Every new buy",
     "Any manager's new position; scored by fund company to find the best managers"),
    ("c_two_new", "buy", "stock", "Combo: 2+ new, no sellers",
     "2 or more companies bought it new within 5 days and no manager sold or cut it"),
    ("c_pickers", "buy", "stock", "Combo: 3+ buying with a Picker",
     "3 or more companies bought or added within 5 days, at least one a Picker fund, no sellers"),
    ("c_conviction", "buy", "stock", "Combo: conviction money",
     "Managers' net dollars in the last 5 days came to 5%+ of all the funds' holdings in it, from 2+ companies"),
    ("c_steady", "buy", "stock", "Combo: steady buying",
     "2 or more companies bought on 2+ separate days within 5 days, no sellers"),
    ("c_sell_setup", "sell", "stock", "Combo: sell setup",
     "3 or more companies cut or sold out within 5 days and net dollars fell 5%+ of the funds' holdings"),
    ("build_rot", "buy", "stock", "Build-up, paid by selling",
     "A manager's buying at least doubled a position and added 2%+ of the fund within 5 or 20 days, mostly paid for by selling other holdings"),
    ("build_cash", "buy", "stock", "Build-up, paid with cash",
     "The same build-up, but nothing much was sold: new investor money or cash on hand was aimed at it"),
    ("theme_build", "buy", "area", "Theme build-up",
     "3 or more companies' managers each moved 1%+ of a fund into the same theme within 5 or 20 days, and at least twice as many as moved out"),
    ("trim_down", "sell", "stock", "Trimmed down",
     "A manager sold at least half of a position worth 2%+ of the fund within 5 or 20 days, beyond paying investors back"),
    ("theme_trim", "sell", "area", "Theme sell-down",
     "3 or more companies' managers each moved 1%+ of a fund out of the same theme within 5 or 20 days, and at least twice as many as moved in"),
    ("exit_cluster", "sell", "stock", "Exit cluster",
     "2 or more fund companies (not index funds) sold out of it within 5 days"),
    ("crowding", "sell", "stock", "Crowding",
     "40% or more of the tracked dollars in it sit in funds losing money (5%+ over 5 days)"),
    ("money_in_mgr_out", "sell", "area", "Money in, managers selling",
     "New money came into an area's funds over 5 days while their managers were net sellers"),
]
SIG = {s[0]: s for s in SIGNALS}
# Only "every new buy" can fire more than once for the same stock (once per fund). Everything else fires
# once per stock or area in COOLDOWN days, however its "why" text changes when a late file comes in.
EACH_FUND = {"new_buy"}
ONE_A_DAY = {"build_rot", "build_cash", "theme_build", "trim_down", "theme_trim"}    # added later than the others


def _usable(c):
    # Index funds are left out everywhere, so a busy day only matters for them; a
    # manager's busy day is still real buying. A whole-fund resize is not a choice.
    return c.get("resize_pct") is None


def build(all_dates, recs, slim, seen_names, stats, funds, area_of, builds=None):
    """slim: fund -> date -> stock -> {price, value, ...}; seen_names: stock -> (name, ticker)."""
    dates = list(all_dates)
    pos = {d: i for i, d in enumerate(dates)}
    company = {f: v["company"] for f, v in funds.items()}
    bucket = {f: v["bucket"] for f, v in funds.items()}
    manager = {f: buildup.is_manager(v) for f, v in funds.items()}
    theme = {f: v.get("theme") or "" for f, v in funds.items()}

    # ---- prices ----
    px = defaultdict(dict)        # stock -> date -> price
    names = {}
    holders = defaultdict(lambda: defaultdict(list))   # date -> stock -> [(fund, value)]
    for k, (n, t) in seen_names.items():
        names[k] = (t or "", n or "")
    # Only the stock's main listing: a New York ADR and the home share have different prices.
    main = {k for by_d in slim.values() for stocks in by_d.values() for k, x in stocks.items() if x.get("price") and x.get("main")}
    splits = market.splits_by_id(recs)
    for f, by_d in slim.items():
        for d, stocks in by_d.items():
            for k, x in stocks.items():
                if x.get("price") and (x.get("main") or k not in main):
                    px[k].setdefault(d, []).append(x["price"] / market.before_splits(splits, k, d))
        # holdings carry forward to days a fund hasn't posted yet, so a late fund
        # doesn't look like it sold everything
        cur = None
        for d in dates:
            cur = by_d.get(d, cur)
            if cur:
                for k, x in cur.items():
                    holders[d][k].append((f, x.get("value") or 0))
    for k, by in px.items():
        for d, v in by.items():
            by[d] = statistics.median(v)
    bench = {}
    for b in ("QQQ", "SPY"):
        p = os.path.join(common.DATA, "benchmarks", b + ".csv")
        bench[b] = {}
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                bench[b] = {r["date"]: float(r["nav"]) for r in csv.DictReader(fh) if r["nav"]}
    # area baskets: average daily NAV change of each theme's funds, chained
    navs = defaultdict(dict)
    for f, by in stats.items():
        for d, s in by.items():
            if s.get("nav"):
                navs[f][d] = s["nav"]
    area_px = defaultdict(dict)
    for a in {theme[f] for f in funds}:
        fs = [f for f in funds if theme[f] == a]
        level = 100.0
        for i, d in enumerate(dates):
            if i:
                ch = [navs[f][d] / navs[f][dates[i - 1]] - 1 for f in fs
                      if navs[f].get(d) and navs[f].get(dates[i - 1])]
                if ch:
                    level *= 1 + statistics.mean(ch)
            area_px[a][d] = level

    # ---- when each fund's file for each day came in ----
    known = {}                     # (fund, date) -> collected_at (UTC text)
    for path in glob.glob(os.path.join(common.DATA, "holdings", "*", "*.csv")):
        f, d = os.path.basename(os.path.dirname(path)), os.path.basename(path)[:10]
        with open(path, encoding="utf-8") as fh:
            r = next(csv.DictReader(fh), None)
        if r and r.get("collected_at"):
            known[(f, d)] = r["collected_at"]
    day_known = defaultdict(str)   # date -> last file of that day in
    for (f, d), t in known.items():
        day_known[d] = max(day_known[d], t)

    # ---- moves by date (managers only, clean days) ----
    by_date = defaultdict(list)
    for c in recs:
        by_date[c["date"]].append(c)

    def area(sid, f):
        return area_of.get(sid) or theme.get(f) or "Other"

    fired = []
    last_fire = {}

    def fire(key, d, ident, detail, label=None, at=None):
        if (key, ident) in last_fire and pos[d] - pos[last_fire[(key, ident)]] < COOLDOWN:
            return
        last_fire[(key, ident)] = d
        s = SIG[key]
        t, n = names.get(ident, ("", label or ident)) if s[2] == "stock" else ("", ident)
        fired.append({"signal": key, "date": d, "known_at": at or day_known.get(d, ""), "side": s[1], "kind": s[2],
                      "id": ident, "ticker": t, "name": n, "detail": detail})

    flow_usd = defaultdict(dict)     # fund -> date -> dollars in (+) or out (-)
    for c in recs:
        na = (stats.get(c["fund"], {}).get(c["date"]) or {}).get("net_assets_usd")
        if c.get("flow_pct") is not None and na:
            flow_usd[c["fund"]][c["date"]] = c["flow_pct"] / 100 * na

    def area_net(win):
        net, buyers = defaultdict(float), defaultdict(set)
        for d in win:
            for c in by_date.get(d, []):
                f = c["fund"]
                if not manager[f] or not _usable(c):
                    continue
                for kind in ("added", "raised", "sold", "cut"):
                    for it in c[kind]:
                        a = area(it["id"], f)
                        u = it.get("usd") or 0
                        if kind in ("added", "raised"):
                            net[a] += u
                            buyers[a].add(company[f])
                        else:
                            net[a] -= u
        return net, buyers

    # the first day most funds have a file: holdings signals compare against it
    first_full = len(dates)
    for i, d in enumerate(dates):
        if len({f for f, _ in (h for hs in holders.get(d, {}).values() for h in hs)}) >= 0.9 * len(funds):
            first_full = i
            break
    prev_early, prev_crowd, prev_area, prev_mimo = set(), set(), None, set()
    for i, d in enumerate(dates):
        win = dates[max(0, i - WINDOW + 1): i + 1]
        today = [c for c in by_date.get(d, []) if manager[c["fund"]] and _usable(c)]

        # every new buy, big bets, against the flow
        for c in today:
            f = c["fund"]
            for it in c["added"]:
                at = known.get((f, d))
                fire("new_buy", d, it["id"], f + " (" + company[f] + "), " + str(round(it.get("weight") or 0, 2)) + "% of the fund", at=at)
                last_fire.pop(("new_buy", it["id"]), None)       # every new buy counts
                if (it.get("weight") or 0) >= 2:
                    fire("big_bet", d, it["id"], f + " (" + company[f] + ") opened it at " + str(round(it["weight"], 2)) + "%", at=at)
            for it in c["added"] + c["raised"]:
                if it.get("against_flow"):
                    fire("against_flow", d, it["id"], f + " (" + company[f] + ") bought while money left the fund ("
                         + str(c.get("flow_pct")) + "%)", at=known.get((f, d)))

        # herding and exit clusters (fire on a day the stock got one of the moves)
        new_by, out_by = defaultdict(dict), defaultdict(dict)    # stock -> company -> first time known
        for wd in win:
            for c in by_date.get(wd, []):
                if not manager[c["fund"]] or not _usable(c):
                    continue
                t = known.get((c["fund"], wd), "~")
                co = company[c["fund"]]
                for it in c["added"]:
                    new_by[it["id"]][co] = min(new_by[it["id"]].get(co, "~"), t)
                for it in c["sold"]:
                    out_by[it["id"]][co] = min(out_by[it["id"]].get(co, "~"), t)
        moved_today = {it["id"] for c in today for it in c["added"]}
        for k, cs in new_by.items():
            if len(cs) >= 3 and k in moved_today:
                fire("herding", d, k, str(len(cs)) + " companies: " + ", ".join(sorted(cs)), at=sorted(cs.values())[2])
        sold_today = {it["id"] for c in today for it in c["sold"]}
        for k, cs in out_by.items():
            if len(cs) >= 2 and k in sold_today:
                fire("exit_cluster", d, k, str(len(cs)) + " companies sold out: " + ", ".join(sorted(cs)), at=sorted(cs.values())[1])

        # basic combos (managers only, last 5 days, on a day the stock got a move)
        if i > first_full:
            moved = {it["id"] for c in today for kind in ("added", "raised", "sold", "cut") for it in c[kind]}
            agg = {}
            for wd in win:
                for c in by_date.get(wd, []):
                    f = c["fund"]
                    if not manager[f] or not _usable(c):
                        continue
                    t = known.get((f, wd), "~")
                    for kind in ("added", "raised", "sold", "cut"):
                        for it in c[kind]:
                            if it["id"] not in moved:
                                continue
                            a = agg.setdefault(it["id"], {"new": set(), "add": set(), "out": set(), "picker": False,
                                                          "net": 0.0, "days": defaultdict(set), "at": ""})
                            a["at"] = max(a["at"], t)
                            u = it.get("usd") or 0
                            if kind in ("added", "raised"):
                                a["new" if kind == "added" else "add"].add(company[f])
                                a["picker"] |= bucket[f] == "Picker"
                                a["days"][company[f]].add(wd)
                                a["net"] += u
                            else:
                                a["out"].add(company[f])
                                a["net"] -= u
            for k, a in agg.items():
                held = sum(v for _, v in holders.get(d, {}).get(k, []))
                buyers = a["new"] | a["add"]
                pct = a["net"] / held * 100 if held else 0
                at = a["at"] if a["at"][:1].isdigit() else None
                if len(a["new"]) >= 2 and not a["out"]:
                    fire("c_two_new", d, k, str(len(a["new"])) + " new buyers: " + ", ".join(sorted(a["new"])), at=at)
                if len(buyers) >= 3 and a["picker"] and not a["out"]:
                    fire("c_pickers", d, k, str(len(buyers)) + " companies buying, incl. a Picker", at=at)
                if pct >= 5 and len(buyers) >= 2:
                    fire("c_conviction", d, k, "Net $" + format(round(a["net"] / 1e6, 1), ",") + "M in, " + str(round(pct, 1)) + "% of holdings", at=at)
                if sum(1 for ds in a["days"].values() if len(ds) >= 2) >= 2 and not a["out"]:
                    fire("c_steady", d, k, "Bought on several days by " + ", ".join(sorted(c for c, ds in a["days"].items() if len(ds) >= 2)), at=at)
                if len(a["out"]) >= 3 and pct <= -5:
                    fire("c_sell_setup", d, k, str(len(a["out"])) + " companies selling, "
                         + str(round(100 * a["net"] / (a["net"] - held), 1)) + "% of what all the funds held", at=at)

        # build-ups: shares bought or sold by choice over 5 and 20 trading days (collector/buildup.py)
        if builds:
            t_in, t_out = defaultdict(dict), defaultdict(dict)     # theme -> company -> when known
            for f in builds.managers:
                for n in buildup.WINDOWS:
                    r = builds.window(f, d, n)
                    if not r:
                        continue
                    at, co, span = known.get((f, d)), company[f], " in " + str(n) + " days"
                    for k, x in r["bought"].items():
                        if buildup.is_build(x):
                            how = str(round(r["rotated"] * 100)) + "% paid by selling" if r["paid"] == "rotation" else "paid with " + r["paid"]
                            fire("build_rot" if r["paid"] == "rotation" else "build_cash", d, k, f + " (" + co + ") " + str(round(x["w0"], 1)) + "% to "
                                 + str(round(x["w1"], 1)) + "%" + span + ", " + str(round(x["pts"], 1)) + " points from buying, " + how, at=at)
                    for k, x in r["sold"].items():
                        if buildup.is_trim(x):
                            fire("trim_down", d, k, f + " (" + co + ") " + str(round(x["w0"], 1)) + "% to " + str(round(x["w1"], 1)) + "%" + span
                                 + ", " + str(round(x["pts"], 1)) + " points sold", at=at)
                    for a, pts in builds.theme_moves(r, f).items():
                        if abs(pts) >= buildup.THEME_POINTS:
                            side = (t_in if pts > 0 else t_out)[(a, n)]
                            side[co] = min(side.get(co, "~"), at or "~")
            for ins, outs, key, word in ((t_in, t_out, "theme_build", "into"), (t_out, t_in, "theme_trim", "out of")):
                for (a, n), cs in ins.items():
                    other = set(outs.get((a, n), ())) - set(cs)
                    if len(cs) >= buildup.THEME_COMPANIES and len(cs) >= 2 * len(other):
                        fire(key, d, a, str(len(cs)) + " companies moved " + word + " it in " + str(n) + " days: " + ", ".join(sorted(cs)),
                             at=sorted(cs.values())[buildup.THEME_COMPANIES - 1])

        # early before the crowd / crowding (from holdings; the first day is only a baseline)
        hold = holders.get(d, {})
        early, crowd = set(), set()
        shrinking = set()
        for f in funds:
            fl = [flow_usd[f].get(wd) for wd in win]
            na = (stats.get(f, {}).get(d) or {}).get("net_assets_usd")
            if na and sum(x for x in fl if x) <= -0.05 * na:
                shrinking.add(f)
        for k, hs in hold.items():
            mgr = {company[f] for f, _ in hs if manager[f]}
            idx = [f for f, _ in hs if not manager[f]]
            if len(mgr) >= 3 and not idx:
                early.add(k)
            tot = sum(v for _, v in hs)
            if len(hs) >= 3 and tot > 0 and sum(v for f, v in hs if f in shrinking) >= 0.4 * tot:
                crowd.add(k)
        if i > first_full:
            def seen(k):    # every holder's file for that day is in
                ts = [known[(f, d)] for f, _ in hold[k] if (f, d) in known]
                return max(ts) if ts else None
            for k in early - prev_early:
                fire("early", d, k, "Held by " + str(len({company[f] for f, _ in hold[k]})) + " manager companies, no index fund", at=seen(k))
            for k in crowd - prev_crowd:
                fire("crowding", d, k, "Most of its tracked dollars sit in funds losing money", at=seen(k))
        prev_early, prev_crowd = early, crowd

        # areas
        if i > first_full:
            net, buyers = area_net(win)
            if prev_area is not None:
                for a, v in net.items():
                    if v > 0 and prev_area.get(a, 0) <= 0 and len(buyers[a]) >= 2:
                        fire("area_turn", d, a, "Net $" + format(round(v / 1e6, 1), ",") + "M in from " + str(len(buyers[a])) + " companies")
            prev_area = net
            money = defaultdict(float)
            for f in funds:
                for wd in win:
                    money[theme[f]] += flow_usd[f].get(wd) or 0
            mimo = {a for a in money if money[a] > 0 and net.get(a, 0) < 0}
            for a in mimo - prev_mimo:
                fire("money_in_mgr_out", d, a, "$" + format(round(money[a] / 1e6, 1), ",") + "M into its funds, managers net $"
                     + format(round(-net[a] / 1e6, 1), ",") + "M out")
            prev_mimo = mimo

    ledger = _update_ledger(fired, dates)
    fits = {(r["signal"], r["date"], r["id"]) for r in fired}
    kept = [r for r in ledger if r["date"] > STYLE_FIX or (r["signal"], r["date"], r["id"]) in fits]
    early_rows = len(ledger) - len(kept)
    kept, repeats = _once(kept, pos)
    out = _score(kept, dates, pos, px, area_px, bench, company)
    out["set_aside"], out["repeats"] = early_rows, repeats
    # How late each company's files come in: collection days between a file's
    # date and the first market close after it was saved.
    lag = defaultdict(list)
    for (f, d), t in known.items():
        if f in company and d in pos:
            tt = dt.datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(ET)
            n = sum(1 for x in dates[pos[d]:] if x < tt.date().isoformat() or (x == tt.date().isoformat() and tt.hour >= 16))
            lag[company[f]].append(n)
    out["lag"] = sorted(({"company": c, "files": len(v), "median": statistics.median(v), "max": max(v)} for c, v in lag.items()),
                        key=lambda x: (-x["median"], x["company"]))
    return out


def _once(rows, pos):
    """(rows, how many were left out). Until Dec 24, 2026 a signal was logged again when a late file changed
    its wording, so one trade could be counted two or three times. The first one logged is scored."""
    last, keep = {}, set()
    order = sorted(range(len(rows)), key=lambda i: (rows[i]["date"], rows[i]["known_at"], i))
    for i in order:
        r = rows[i]
        k = (r["signal"], r["id"])
        if r["signal"] not in EACH_FUND and r["date"] in pos:
            if k in last and pos[r["date"]] - last[k] < COOLDOWN:
                continue
            last[k] = pos[r["date"]]
        keep.add(i)
    return [r for i, r in enumerate(rows) if i in keep], len(rows) - len(keep)


def _update_ledger(fired, dates):
    """Append new signals; never rewrite old ones. The last few days may still
    get rows, since some companies post a day late."""
    rows = []
    if os.path.exists(LEDGER):
        with open(LEDGER, encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
    key = lambda r: (r["signal"], r["date"], r["id"], r["detail"] if r["signal"] in EACH_FUND else "")
    have = {key(r) for r in rows}
    pos = {d: i for i, d in enumerate(dates)}
    before = defaultdict(list)
    for r in rows:
        if r["signal"] not in EACH_FUND and r["date"] in pos:
            before[(r["signal"], r["id"])].append(pos[r["date"]])
    again = lambda r: any(abs(pos[r["date"]] - p) < COOLDOWN for p in before.get((r["signal"], r["id"]), ()))
    logged = "live" if os.path.exists(LEDGER) else "backfill"
    last = max((r["date"] for r in rows), default=None)
    cutoff = None
    if last and last in dates:
        cutoff = dates[max(0, dates.index(last) - REFILL)]
    # A signal added later is backfilled over all the history once, marked "backfill".
    old_sigs = {r["signal"] for r in rows}
    new = [r for r in fired if key(r) not in have and not again(r) and (cutoff is None or r["date"] >= cutoff or r["signal"] not in old_sigs)]
    if paused.off("signals"):
        new = []
    if new or not os.path.exists(LEDGER):
        rows += [dict({k: r.get(k, "") for k in COLUMNS}, logged=logged if r["signal"] in old_sigs or logged == "backfill"
                  or (r["signal"] in ONE_A_DAY and cutoff and r["date"] >= cutoff) else "backfill")
                 for r in new]
        rows.sort(key=lambda r: (r["date"], r["signal"], r["id"]))
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(rows)
    return rows


def _outside():
    """data/prices/outside.csv (collector/prices.py): Yahoo closes for stocks no fund holds anymore."""
    out = defaultdict(dict)
    p = os.path.join(common.DATA, "prices", "outside.csv")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r["close"]:
                    out[r["id"]][r["date"]] = float(r["close"])
    return out


def _score(rows, dates, pos, px, area_px, bench, company):
    outside = _outside()

    def price(r, d):
        return (area_px.get(r["id"], {}) if r["kind"] == "area" else px.get(r["id"], {})).get(d)

    def pair(r, d0, d1):
        """Entry and later price from ONE source (the funds' files, else outside
        prices), so a fund price in dollars never meets a local-currency price."""
        a, b = price(r, d0), price(r, d1)
        if a and b:
            return a, b, "funds"
        o = outside.get(r["id"], {}) if r["kind"] == "stock" else {}
        if o.get(d0) and o.get(d1):
            return o[d0], o[d1], "outside"
        return None

    listed = prices.exchanges()

    def entry_day(r):
        """First collection day whose close could be traded once the data was in hand."""
        abroad = r["kind"] == "stock" and "US" not in listed.get(r["id"], {"US"})
        return prices.first_close(r.get("known_at"), dates, abroad)

    trades = []
    for r in rows:
        if r["date"] not in pos:
            continue
        t = dict(r)
        t["entry_date"] = entry_day(r)
        i = pos[t["entry_date"]] - 1 if t["entry_date"] else None
        t["results"] = {}
        e = (price(r, t["entry_date"]) or (outside.get(r["id"], {}).get(t["entry_date"]) if r["kind"] == "stock" else None)) \
            if t["entry_date"] else None
        if e:
            for h in HORIZONS:
                j = i + 1 + h
                if j >= len(dates):
                    continue
                pr_ = pair(r, t["entry_date"], dates[j])
                if not pr_:
                    continue
                e, x, src = pr_
                b = "QQQ" if bench["QQQ"].get(t["entry_date"]) and bench["QQQ"].get(dates[j]) else "SPY"
                b0, b1 = bench[b].get(t["entry_date"]), bench[b].get(dates[j])
                ret = (x / e - 1) * 100
                ex = ret - (b1 / b0 - 1) * 100 if b0 and b1 else None
                win = None if ex is None else (ex > 0 if r["side"] == "buy" else ex < 0)
                t["results"][str(h)] = {"ret": round(ret, 2), "vs": None if ex is None else round(ex, 2), "bench": b, "win": win,
                                        "src": src}
        t["lag_days"] = (pos[t["entry_date"]] - pos[r["date"]]) if t["entry_date"] else None
        t["status"] = ("unknown time" if not (r.get("known_at") or "")[:1].isdigit() else "waiting") if not t["entry_date"] else ("no price" if not e else ("scored" if t["results"] else "open"))
        trades.append(t)

    def summarize(ts):
        out = {"fired": len(ts)}
        for h in HORIZONS:
            done = [t["results"][str(h)] for t in ts if str(h) in t["results"] and t["results"][str(h)]["vs"] is not None]
            out[str(h)] = {"n": len(done),
                           "ret": round(statistics.mean(x["ret"] for x in done), 2) if done else None,
                           "vs": round(statistics.mean(x["vs"] for x in done), 2) if done else None,
                           "win": round(100 * sum(1 for x in done if x["win"]) / len(done)) if done else None}
        return out

    sigs = []
    for key, side, kind, name, help_ in SIGNALS:
        ts = [t for t in trades if t["signal"] == key]
        sigs.append(dict(key=key, side=side, kind=kind, name=name, help=help_, **summarize(ts)))
    by_company = []
    nb = [t for t in trades if t["signal"] == "new_buy"]
    for co in sorted({t["detail"].split("(")[1].split(")")[0] for t in nb if "(" in t["detail"]}):
        ts = [t for t in nb if "(" + co + ")" in t["detail"]]
        by_company.append(dict(company=co, **summarize(ts)))
    recent = sorted((t for t in trades if t["signal"] != "new_buy"), key=lambda t: (t["date"], t["signal"]), reverse=True)[:400]
    return {"horizons": list(HORIZONS), "first_date": dates[0] if dates else None, "latest_date": dates[-1] if dates else None,
            "signals": sigs, "by_company": by_company, "trades": recent}
