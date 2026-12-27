"""Stress test for the headline collector (collector/headlines.py) on made-up news where things go wrong.

Run with:  python tests/stress_headlines.py 1 2 3     (one made-up world per number)

The main check: however badly the runs go (skipped for days, files late or gone for good, feeds that
break or repeat themselves, a crash halfway through saving), the saved headlines and counts must be
exactly what one perfect run over the same news would have saved. Touches no real data."""
import csv
import datetime as dt
import glob
import json
import os
import random
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collector import headlines as H  # noqa: E402

UTC, bad = dt.timezone.utc, []


def check(ok, what):
    if not ok:
        bad.append(what)
    print("ok      " if ok else "PROBLEM ", what)


def labels(folder):
    """A small made-up word list."""
    os.makedirs(folder)
    H._write(os.path.join(folder, "trend_phrases.csv"), ["trend", "phrases", "phrases_with_a_business_word"],
             [["Memory", "memory chips?|dram", ""], ["Drones", "drone makers?", "drones?"], ["Cyber", "cyber ?attacks?", ""]])
    H._write(os.path.join(folder, "company_words.csv"), ["id", "ticker", "company", "words"],
             [["A1", "MU", "Micron", "micron:alone"], ["A2", "TGT", "Target", "target:stock"], ["A3", "GS", "Goldman Sachs", "goldman sachs:bank"], ["A4", "AAPL", "Apple", "apple:business"]])
    H._write(os.path.join(folder, "trend_stocks.csv"), ["area", "trend", "ticker", "name", "on_the_list_since", "also_fits", "id"],
             [["x", "Memory", "MU", "Micron Technology Inc", "", "", "A1"], ["x", "Stores", "TGT", "Target Corp", "", "", "A2"], ["x", "Banks", "GS", "Goldman Sachs Group Inc", "", "", "A3"],
              ["x", "Phones", "AAPL", "Apple Inc", "", "", "A4"], ["x", "Drones", "NEWX", "Zephyrwing Inc", "", "", "A5"], ["x", "Drones", "RDC", "Red Cat Holdings Inc", "", "", "A6"], ["x", "Other", "ZZZ", "Oddball Corp", "", "", "A7"]])


def words(folder):
    m = H.Matcher(folder)
    f = lambda t: tuple(sorted(x) for x in m.headline(t)[:2])
    for title, want in {
        "Micron Soars After Earnings Beat": ([], ["Memory"]), "Micron\u2019s memory chip boom keeps going": (["Memory"], ["Memory"]),
        "Police target gang in raids across the city": ([], []), "Target stock slides after weak holiday sales": ([], ["Stores"]),
        "Goldman Sachs says buy these three stocks": ([], []), "Goldman Sachs profit jumps on trading": ([], ["Banks"]),
        "How to bake an apple pie at home": ([], []), "Apple shares fall on weak demand": ([], ["Phones"]),
        "Russian drones hit the city overnight": ([], []), "Drones are the hot new market for investors": (["Drones"], []),
        "Zephyrwing opens a new office in town": ([], []), "Zephyrwing stock doubles in a day": ([], ["Drones"]),
        "Red Cat wins big contract with army": ([], ["Drones"]), "Oddball Corp stock doubles again today": ([], []),
        "Cyber-attacks hit three hospitals": (["Cyber"], []), "Microns are very small units of length": ([], []), "Micron up": ([], []),
    }.items():
        check(f(title) == want, f"{title!r} -> {f(title)}")
    check(m.named(["micron technology inc", "facebook", "goldman sachs group"]) == {"Memory", "Banks"}, "companies named inside a story, without the page footer")
    check(H.clean_title("Chip stocks fall | Business | The Guardian") == "Chip stocks fall | Business" and H.clean_title("Chip stocks fall - CNBC") == "Chip stocks fall", "the site's name comes off the headline")
    check(H.outlet("https://feeds.notcnbc.com/x") == "" and H.outlet("https://www.cnbc.com:443/a") == "CNBC", "outlet names")
    check(not H.wanted("Best TV deals", "https://www.cnn.com/cnn-underscored/deals/tv") and not H.wanted("Derby ends level", "https://www.bbc.com/sport/football/123") and H.wanted("Chips rise again", "https://www.cnbc.com/2026/01/02/chips.html"), "sport and shopping pages are left out")
    feed = H.feed_rows("<rss><item><title><![CDATA[Micron&#8217;s big day &amp; more]]></title><link>https://www.ft.com/content/abc?x=1</link><pubDate>Sat, 26 Dec 2026 05:00:20 GMT</pubDate></item>"
                       "<item><title>No date here</title><link>https://www.ft.com/content/def</link></item><item><title>Bad date</title><link>https://a.b/c</link><pubDate>yesterday</pubDate></item></rss>")
    check(len(feed) == 3 and feed[0][1] == "Micron\u2019s big day & more" and feed[0][2] == "https://www.ft.com/content/abc" and feed[1][0] is None and feed[2][0] is None, "a feed is read, odd dates and all")
    t = "<item><title>America\u2019s chips \u2014 and caf\u00e9s</title>"
    check(H.feed_text(("<?xml version='1.0' encoding='UTF-8'?>" + t).encode())[-len(t):] == t and H.feed_text(t.encode()) == t
          and H.feed_text(('<?xml version="1.0" encoding="iso-8859-1"?><title>caf\u00e9</title>').encode("latin-1")).endswith("caf\u00e9</title>"), "apostrophes, dashes and accents in feeds")
    check(H.feed_rows("<html>Access denied</html>") == [], "a feed that turns into a web page gives nothing")


def posts_checks():
    def item(text, title="", uri="", facet="", by="reuters.com", made="2026-12-14T10:00:00.000Z", seen="2026-12-14T10:00:01.000Z", reason=None):
        r = {"text": text, "createdAt": made, "facets": [{"features": [{"$type": "app.bsky.richtext.facet#link", "uri": facet}]}] if facet else []}
        x = {"post": {"uri": text, "author": {"handle": by}, "record": r, "indexedAt": seen, "embed": {"external": {"title": title, "uri": uri}} if title else {"images": []}}}
        return {**x, "reason": reason} if reason else x
    row = lambda *a, hosts=("reut.rs", "reuters.com"), **k: (H.post_row(item(*a, **k), "reuters.com", hosts) or (None,) * 4)[1:]
    check(row("x", "Micron&#8217;s chips sell out", "https://reut.rs/4a?accessToken=secret") == ("Micron\u2019s chips sell out", "https://reut.rs/4a", "bluesky"), "a post with a headline, and nothing private kept from its link")
    check(row("x", "Exclusive | Micron is buying a rival", "https://www.reuters.com/a")[0] == "Micron is buying a rival", "'Exclusive |' in front of a headline")
    check(row("x", "Watch this", "https://www.youtube.com/watch") == () or row("x", "Watch this", "https://www.youtube.com/watch")[0] is None, "a video elsewhere isn't a story")
    check(row("x", "Fake", "https://notreut.rs/1")[0] is None and row("x", "Fake", "https://reut.rs.evil.com/1")[0] is None, "a look-alike address isn't the outlet's")
    check(row("\U0001F4F0 Breaking news: The U.S. fined Micron $3.5 million on Monday. It plans to appeal. Read more: reut.rs/9", facet="https://reut.rs/9") == ("The U.S. fined Micron $3.5 million on Monday", "https://reut.rs/9", "bluesky text"), "a post without a headline keeps its first sentence")
    check(row("Listen to the podcast on chips reut.rs/9", facet="https://reut.rs/9")[0] is None and row("Just a thought about chips today")[0] is None, "podcasts and posts without a link are left out")
    check(row("x", "Micron up again today", "https://reut.rs/1", by="someone.else")[0] is None and row("x", "Micron up again today", "https://reut.rs/1", reason={"by": 1})[0] is None, "someone else's post, passed on, is left out")
    check(H.post_row(item("x", "Micron up again", "https://reut.rs/1", made="2027-05-01T00:00:00Z"), "reuters.com", ("reut.rs",))[0] == dt.datetime(2026, 12, 14, 10, 0, 1, tzinfo=UTC), "a post can't be dated in the future")
    check(not H.wanted("ServiceNow Inc. stock outperforms competitors on strong trading day", "https://trib.al/1") and not H.wanted("Aurora stock rises Thursday, outperforms market", "https://trib.al/1")
          and not H.wanted("Bitcoin declines", "https://www.marketwatch.com/data-news/x") and H.wanted("Micron stock rises after earnings beat", "https://trib.al/1"), "MarketWatch's automatic stock pages are left out")
    # Reading page by page, through trouble.
    pages = [[item(f"p{k}{i}", f"Micron news number {k} {i}", f"https://reut.rs/{k}{i}", made=f"2026-12-{14 - k}T{20 - i}:00:00Z", seen=f"2026-12-{14 - k}T{20 - i}:00:01Z") for i in range(3)] for k in range(4)]
    calls, fails = [], [0]

    class R:
        def __init__(self, code, body=None):
            self.status_code, self.body = code, body

        def json(self):
            return self.body

    def web(url, params=None, **k):
        calls.append(params.get("cursor"))
        if fails[0]:
            fails[0] -= 1
            return R(429)
        k = int(params.get("cursor") or 0)
        return R(200, {"feed": pages[k], "cursor": str(k + 1) if k < 3 else None})
    keep = H.requests.get, H.time.sleep, H.allowed
    H.requests.get, H.time.sleep, H.allowed = web, lambda s: None, lambda u: True
    rows, err = H.read_posts("reuters.com", dt.datetime(2026, 12, 13, tzinfo=UTC), ("reut.rs",))
    check(err == "" and len(rows) == 6 and rows == sorted(rows) and len(calls) == 3, f"reads back just far enough ({len(rows or [])} stories, {len(calls)} pages)")
    fails[0] = 3
    check(len(H.read_posts("reuters.com", dt.datetime(2026, 1, 1, tzinfo=UTC), ("reut.rs",))[0]) == 12, "asks again when told to slow down")
    fails[0] = 99
    check(H.read_posts("reuters.com", dt.datetime(2026, 1, 1, tzinfo=UTC), ("reut.rs",)) == (None, "429"), "a page that never comes: nothing is taken, so nothing is half counted")
    H.allowed = lambda u: False
    check(H.read_posts("reuters.com", dt.datetime(2026, 1, 1, tzinfo=UTC), ())[0] is None, "stops if Bluesky's rules ever change")
    H.requests.get, H.time.sleep, H.allowed = keep


def world(seed):
    rnd = random.Random(seed)
    start = dt.datetime(2026, 10, 28, 4, 0, tzinfo=UTC) if seed % 2 else dt.datetime(2027, 3, 12, 5, 0, tzinfo=UTC)      # across a clock change
    end = start + dt.timedelta(days=9)
    subjects = ["Micron soars on demand", "Memory chip prices jump", "Drone maker wins contract", "Rain expected this weekend", "Goldman Sachs profit climbs", "Cyberattack shuts port", "Mayor opens new park"]
    outlets = ["cnbc.com", "fortune.com", "bbc.com", "bbc.co.uk", "ft.com"]
    files, n = {}, 0
    t = start + H.STEP
    while t <= end:
        rows = []
        for _ in range(rnd.randint(0, 3)):
            n += 1
            o = rnd.choice(outlets)
            rows.append((H.OUTLETS[o], f"{rnd.choice(subjects)} no {n}", f"https://www.{o}/2026/{n}.html", rnd.choice([[], ["micron technology"], ["target corp", "facebook"]])))
        if rows and rnd.random() < .15:
            rows.append(rows[0])                                    # the same story twice
        files[t] = rows
        t += H.STEP
    gone = set(rnd.sample(sorted(files), 12))                       # never published
    late = {t: t + dt.timedelta(hours=rnd.choice([1, 3, 5, 30, 80])) for t in rnd.sample(sorted(files), 40)}
    outage = None
    if seed % 3 == 0:                                               # everything stops for 4 days, then all of it arrives
        a = start + dt.timedelta(days=3)
        outage = (a, a + dt.timedelta(days=4))
        late.update({t: outage[1] for t in files if outage[0] <= t < outage[1]})
    items = {u: sorted((start + dt.timedelta(minutes=rnd.randint(20, 9 * 1440 - 60)), f"{rnd.choice(subjects)} item {k} {i}", f"https://www.ft.com/{k}/{i}") for i in range(60))
             for k, u in enumerate(u for us in H.FEEDS.values() for u in us)}
    social = {}                                                     # handle -> [(when, headline, link, source, when it showed up)]
    for o, (h, hosts) in H.ACCOUNTS.items():
        L_ = social[h] = []
        for i in range(120):
            w = start + dt.timedelta(seconds=rnd.randint(600, 9 * 86400 - 100))
            s = rnd.choice(subjects)
            slow = "Rain" not in s and "Mayor" not in s and rnd.random() < .1
            L_.append((w, f"{s} {h} {i}", f"https://{hosts[0]}/{i}", rnd.choice(["bluesky", "bluesky", "bluesky text"]), w + dt.timedelta(minutes=rnd.randint(1, 300)) if slow else w))
            if rnd.random() < .15:                                  # posted again later, under a new short link
                w2 = min(w + dt.timedelta(hours=rnd.randint(1, 100)), end)
                L_.append((w2, f"{s} {h} {i}", f"https://{hosts[0]}/again{i}", "bluesky", w2))
    clock = {}

    def posts(handle, since, hosts):
        if rnd.random() < .1:
            return None, "500"
        return sorted(x[:4] for x in social[handle] if x[4] <= clock["now"] and x[0] >= since), ""

    def get(at):
        if at not in files or at in gone or late.get(at, at) > clock["now"]:
            return at, None, "missing"
        return at, files[at], ""

    def feed(u):
        if rnd.random() < .1:
            return None, "500"
        got = [i for i in items[u] if i[0] <= clock["now"]][-25:]
        return got + [(None, "No date", "https://www.ft.com/x")], ""

    def play(folder, times, crash=False):
        state = os.path.join(folder, "state.json")
        os.makedirs(folder)
        with open(state, "w") as f:
            json.dump({"through": H._iso(start), "feeds": {u: {"newest": H._iso(start)} for u in items}, "accounts": {o: {"newest": H._iso(start)} for o in H.ACCOUNTS}}, f)
        told = []
        for i, now in enumerate(times):
            clock["now"] = now
            if crash and i % 5 == 2 and i < len(times) - 1:                                # dies halfway: files half saved, then GitHub throws the lot away
                shutil.copytree(folder, folder + "_keep")
                old = os.replace
                left = [3]

                def broken(a, b):
                    left[0] -= 1
                    if left[0] < 0:
                        raise OSError("disk")
                    old(a, b)
                H.os.replace = broken
                try:
                    H.run(now, get, feed, posts, os.path.join(folder, "h"), state, L)
                except OSError:
                    pass
                H.os.replace = old
                shutil.rmtree(folder)
                os.rename(folder + "_keep", folder)
                continue
            _, problem = H.run(now, get, feed, posts, os.path.join(folder, "h"), state, L)
            if problem:
                told.append(problem)
        return told
    done = end + dt.timedelta(days=4)
    messy, t = [], start
    while t < done:
        t += dt.timedelta(hours=rnd.choice([1, 3, 3, 3, 4, 6, 9, 30]))
        messy.append(min(t, done))
    tmp = tempfile.mkdtemp()
    L = os.path.join(tmp, "labels")
    labels(L)
    if seed == 1:
        words(L)
        posts_checks()
    neat = [start + dt.timedelta(hours=1) * k for k in range(1, int((done - start).total_seconds() // 3600) + 1)]
    told = play(os.path.join(tmp, "messy"), messy, crash=True)
    told_neat = play(os.path.join(tmp, "neat"), neat)

    def load(kind, which):
        out = []
        for p in sorted(glob.glob(os.path.join(tmp, which, "h", kind, "*", "*.csv"))):
            for r in csv.DictReader(open(p, encoding="utf-8", newline="")):
                check(r["date"] == os.path.basename(p)[:10], "") if r["date"] != os.path.basename(p)[:10] else None
                out.append(tuple(v for k, v in r.items() if k != "collected_at"))
        return out
    a, b = load("stories", "messy"), load("stories", "neat")
    ga, gb = [r for r in a if r[8] == "gdelt"], [r for r in b if r[8] == "gdelt"]
    m = H.Matcher(L)
    truth = {(o, l) for t, rows in files.items() if t not in gone for o, h, l, _ in rows if any(m.headline(h)[:2])}
    check({(r[2], r[7]) for r in ga} == truth and len(ga) == len(truth), f"world {seed}: every headline saved once ({len(ga)} of {len(truth)}), whatever the runs did")
    check(sorted(ga) == sorted(gb), f"world {seed}: messy runs saved the same as hourly runs")
    ca, cb = [[r for r in load("counts", w) if r[2] == "gdelt"] for w in ("messy", "neat")]
    check(sorted(ca) == sorted(cb), f"world {seed}: the counts match too")
    total = sum(int(r[7]) for r in ca)
    check(total == len({(o, l) for t, rows in files.items() if t not in gone for o, h, l, _ in rows}), f"world {seed}: outlet totals add up ({total})")
    fa = [r for r in a if r[8] == "feed"]
    check(len(fa) == len({(r[2], r[7]) for r in fa}) and {(r[2], r[7]) for r in fa} <= {(o, l) for o, us in H.FEEDS.items() for u in us for _, _, l in items[u]}, f"world {seed}: feed stories saved once ({len(fa)})")
    pa, pb = [[r for r in x if r[8].startswith("bluesky")] for x in (a, b)]
    want_posts = {(o, h) for o, (k, _) in H.ACCOUNTS.items() for _, h, *_ in social[k] if any(m.headline(h)[:2])}
    check({(r[2], r[3]) for r in pa} == want_posts and len(pa) == len(want_posts), f"world {seed}: every Bluesky story saved once ({len(pa)} of {len(want_posts)}), reposts and late ones too")
    check({(r[2], r[3]) for r in pb} == want_posts and len(pb) == len(want_posts), f"world {seed}: the same with hourly runs")
    sums = [{}, {}]
    for k, w in enumerate(("messy", "neat")):
        for r in load("counts", w):
            if r[2].startswith("bluesky"):
                x = sums[k].setdefault((r[1], bool(r[3])), [0, 0])
                x[0] += int(r[4]) + int(r[5])
                x[1] += int(r[7])
    check(all(sums[0][k][0] == sums[1][k][0] for k in sums[1]), f"world {seed}: trend counts match")
    posted = {o: len(social[k]) for o, (k, _) in H.ACCOUNTS.items()}
    off = {o: (sums[1][o, False][1], n) for o, n in posted.items() if not n - 12 <= sums[1][o, False][1] <= n}
    check(not off, f"world {seed}: the number of posts adds up {off or ''}")
    news, quiet = [[t for t in x if "GDELT" in t] for x in (told_neat, told)], [sum(t.split("days from ")[1].count(",") + 1 for t in x if "days from" in t) for x in (told_neat, told)]
    check(quiet[0] == len(H.ACCOUNTS) - 1 and quiet[1] <= len(H.ACCOUNTS) - 1, f"world {seed}: an account that goes quiet is reported once {quiet}")
    told_neat, told = news
    s = json.load(open(os.path.join(tmp, "messy", "state.json")))
    check(set(s["lost"]) | set(s["missing"]) == {H._iso(t) for t in gone} | {x for x in s["missing"] if x > H._iso(end)}, f"world {seed}: the files that never came are listed ({len(gone)})")
    silent = [t for t in neat if outage and outage[0] + H.LATE < t < outage[1]]
    want = 1 + bool(silent)                      # the made-up news also stops for good 4 days before the last run
    check(len(told_neat) == want, f"world {seed}: a long silence raises one alarm, and nothing else does ({len(told_neat)} of {want})")
    check(len(told) <= want, f"world {seed}: skipped runs and crashes don't add alarms ({len(told)})")
    shutil.rmtree(tmp)


for n in [int(x) for x in sys.argv[1:]] or [1, 2, 3]:
    world(n)
print("\nALL GOOD" if not bad else f"\n{len(bad)} PROBLEMS")
sys.exit(bool(bad))
