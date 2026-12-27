"""Headlines from the main publications, matched to the 315 trends (added Dec 26, 2026).

  data/headlines/stories/{month}/{day}.csv   every headline that fits a trend: outlet, headline, link
  data/headlines/counts/{month}/{day}.csv    per outlet and trend: how many stories of each kind, plus
                                             each outlet's total for the day, so a gap in one outlet
                                             isn't mistaken for a quiet trend
  data/status/headlines.json                 how far the collector got, and files that were missing

THREE KINDS, counted separately because they may mean different things:
  trend     the headline is about the trend itself ("memory chip prices jump")
  company   the headline names a company in the trend ("Micron soars"), and isn't also a trend headline
  drop      a company in the trend is only named inside the article

WHERE FROM. GDELT, a free public news index (gdeltproject.org), puts out a file every 15 minutes with
each story's headline, link and the companies named in it. Outlets it covers poorly are read from
their own public feeds, only where the site's robots.txt allows it. The articles are never opened.
Only headlines, links and outlet names are kept. FT, Bloomberg, NYT, Washington Post and Economist
come from feeds, so they have no "drop" counts. WSJ, Reuters, Barron's, MarketWatch and Axios don't
allow it.

BLUESKY. Reuters, WSJ, MarketWatch, Bloomberg and FT also post their stories on their own verified
Bluesky accounts, an open network whose rules allow reading by program (added Dec 27, 2026). It is
what each outlet chose to post, not everything it published. Two sources, counted apart:
  bluesky       the post carries the story's own headline
  bluesky text  the post has only a sentence and a link; the first sentence is kept as the headline
Their all_stories number counts posts, so a story posted twice counts twice there, but it is saved
and counted for its trends once in 30 days. The same story can be in all_stories under two sources,
so never add an outlet's sources together. The links are often short ones (reut.rs) and are kept as
they are. Barron's stopped posting in Dec 2025 and Axios posts little, so neither is read there.

WHICH TREND. data/labels/trend_phrases.csv holds each trend's words and data/labels/company_words.csv
each company's; both are kept by hand. On Dec 27, 2026 the trends went from 130 to 315, and all of
2026 was read and matched again, so the whole year uses the same trends. A stock that joined after the list was made is matched by its
name, more strictly. Which companies belong to a trend comes from data/labels/trend_stocks.csv.

A missed run catches up by itself: every run goes on from where the last one stopped. Plain Python,
no AI. Nothing here touches the trend score or the pretend account.

Run with:  python -m collector.headlines            (since the last run)
           python -m collector.headlines 2026-01-01 2026-02-28 folder   (a past stretch, into a folder)
"""
import csv
import datetime as dt
import email.utils
import html
import io
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.robotparser
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from zoneinfo import ZoneInfo

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
LABELS = os.path.join(DATA, "labels")
STATE = os.path.join(DATA, "status", "headlines.json")
FOLDER = os.path.join(DATA, "headlines")
UA = "ai-fund-tracker/1.0 (+https://github.com/kalebwolfgang/ai-fund-tracker)"
ET, UTC = ZoneInfo("America/New_York"), dt.timezone.utc
STEP = dt.timedelta(minutes=15)
STORY = ["date", "time_utc", "outlet", "headline", "trends_by_words", "trends_by_company", "companies", "link", "source", "collected_at"]
COUNT = ["date", "outlet", "source", "trend", "trend_headlines", "company_headlines", "name_drops", "all_stories"]
WAIT = dt.timedelta(hours=6)        # how long a missing 15-minute file is waited for
RETRY = dt.timedelta(days=10)       # and how long after that it is still tried again
LATE = dt.timedelta(days=3)         # no news for this long turns the run red, once
MOST = 96 * 14                      # at most two weeks of files in one run

OUTLETS = {
    "bloomberg.com": "Bloomberg", "ft.com": "Financial Times", "nytimes.com": "New York Times", "wsj.com": "Wall Street Journal",
    "reuters.com": "Reuters", "cnbc.com": "CNBC", "economist.com": "The Economist", "barrons.com": "Barron's", "marketwatch.com": "MarketWatch",
    "fortune.com": "Fortune", "forbes.com": "Forbes", "businessinsider.com": "Business Insider", "washingtonpost.com": "Washington Post",
    "theguardian.com": "The Guardian", "bbc.com": "BBC", "bbc.co.uk": "BBC", "apnews.com": "AP", "axios.com": "Axios", "cnn.com": "CNN",
    "asia.nikkei.com": "Nikkei Asia", "latimes.com": "Los Angeles Times", "techcrunch.com": "TechCrunch", "theverge.com": "The Verge",
    "investors.com": "Investor's Business Daily", "morningstar.com": "Morningstar",
}
FEEDS = {
    "Bloomberg": ["https://feeds.bloomberg.com/markets/news.rss", "https://feeds.bloomberg.com/technology/news.rss", "https://feeds.bloomberg.com/industries/news.rss"],
    "Financial Times": ["https://www.ft.com/markets?format=rss", "https://www.ft.com/companies?format=rss", "https://www.ft.com/technology?format=rss"],
    "New York Times": ["https://rss.nytimes.com/services/xml/rss/nyt/Business.xml", "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
                       "https://rss.nytimes.com/services/xml/rss/nyt/Economy.xml"],
    "The Economist": ["https://www.economist.com/finance-and-economics/rss.xml", "https://www.economist.com/business/rss.xml"],
    "Washington Post": ["https://feeds.washingtonpost.com/rss/business"],
}
# The outlets' own accounts on Bluesky, and the addresses their story links go to.
BSKY = "https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed"
ACCOUNTS = {
    "Reuters": ("reuters.com", ("reut.rs", "reuters.com")),
    "Wall Street Journal": ("wsj.com", ("on.wsj.com", "wsj.com")),
    "MarketWatch": ("marketwatch.com", ("marketwatch.com", "trib.al")),
    "Bloomberg": ("bloomberg.com", ("bloom.bg", "bloomberg.com")),
    "Financial Times": ("financialtimes.com", ("ft.trib.al", "ft.com", "mrf.lu")),
}
POSTS_FROM = "2026-01-01T05:00:00Z"  # how far back an account is read the first time
MAY_BE_QUIET = {"MarketWatch"}       # posted nothing for weeks at a time before Dec 11, 2026, so silence is no alarm
OVERLAP = dt.timedelta(hours=6)      # read again each run, for posts that showed up late
AGAIN = 30                           # days in which the same headline is the same story, not a new one
# Parts of a site that are never about a stock trend: sport, recipes, TV, shopping guides, live blogs' tickers.
SKIP = re.compile(r"/(?:sports?|football|soccer|nfl|nba|mlb|athletic|music|movies|film|tv-and-radio|television|stage|books|artanddesign|games|crosswords|puzzles|"
                  r"food|recipes|style|fashion|lifestyle|lifeandstyle|travel|weather|obituaries|horoscopes?|theater|arts|iplayer|sounds|programmes|bitesize|newsround|"
                  r"forbes-personal-shopper|data-news|cnn-underscored|underscored|buy-?side|coupons?|deals|video|videos|pictures|picture|gallery|podcasts?|audio|quote|quotes)(?:/|$)", re.I)
SKIP_TITLE = re.compile(r"\b(?:crossword|wordle|quordle|connections hint|strands hint|hints? and answers?|recipe|horoscope|promo codes?|coupon|review:|best .{0,40} deals?|on sale (?:now|for)|% off)\b"
                        # Morningstar's automatic pages: price settlements, hourly digests, bare company pages
                        r"|data talk$|^dow jones top|^[A-Z0-9.]{1,9} - .* analysis$|^current price of|rates? today"
                        # Reuters' sports wire
                        r"|\b(?:nhl|nba|nfl|mlb|wnba|mls|nwsl|ncaa|pga) roundup\b|^reports?:"
                        # MarketWatch's automatic page for every stock, every day
                        r"|\bstock (?:\w+ ){0,3}(?:out|under)performs\b|\bstock (?:rises|falls|slips|sinks|climbs|gains|drops|slides) \w+day\b", re.I)
BUSINESS = set("stock stocks share shares investor investors investing earnings revenue revenues profit profits sales ceo ceos cfo quarter quarterly q1 q2 q3 q4 forecast outlook ipo "
               "analyst analysts deal deals acquire acquires acquired acquisition merger merge buyout takeover stake billion bn trillion market markets price prices pricing demand supply "
               "industry sector maker makers company companies firm firms business businesses startup startups funding valuation tariff tariffs export exports import imports "
               "growth boom slump shortage layoffs orders contract contracts spending invest invests investment investments rally rallies surge surges soar soars soared plunge plunges plunged "
               "jump jumps tumble tumbles nasdaq dow wall economy economic manufacturer manufacturers manufacturing factory factories production antitrust regulator regulators "
               "partnership partners bankruptcy bankrupt lawsuit sues customers ounce".split())
STOCKISH = set("stock stocks share shares earnings revenue ceo inc corp q1 q2 q3 q4 investors profit".split())
# "Goldman Sachs says" is a bank talking about someone else, so it isn't news about the bank.
CALLS = set("says say said sees see upgrade upgrades downgrade downgrades recommends likes picks calls call analyst analysts strategist strategists thinks according bullish bearish target "
            "targets expects forecast forecasts predicts names top favorite buy rating warns economist economists hikes lifts".split())
LEGAL = set("inc incorporated corp corporation co ltd limited plc llc lp sa ag nv se ab asa oyj spa holdings holding class cl a b c com common stock shs shares ord ordinary adr ads the "
            "sponsored spon new usd npv par reg series unit".split())
# Named at the bottom of nearly every page (share buttons, photo credits), so a name drop says nothing.
FOOTER = set("facebook twitter instagram google youtube linkedin tiktok whatsapp reddit pinterest snapchat nasdaq netflix spotify getty images news corp new york times walt disney paramount "
             "comcast fox news associated press reuters bloomberg dow jones apple meta alphabet".split()) | {
    "getty images", "news corp", "new york times", "walt disney", "fox news", "dow jones", "meta platforms", "s p global", "google inc", "apple inc", "york times"}


# ---------------------------------------------------------------- words
def plain(s):
    """Lower case letters and digits with single spaces: what every match is made on."""
    s = unicodedata.normalize("NFKD", html.unescape(str(s)).replace("\u2019", "'")).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s.replace("'", " ")).split())


def _read(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def core_name(name):
    """A company's name without Inc, Corp, Class A and so on."""
    w = plain(re.sub(r"\(.*?\)|/.*$", " ", str(name)).replace(".com", " com")).split()
    while w and (w[-1] in LEGAL or re.fullmatch(r"\d*|usd\d*", w[-1])):
        w.pop()
    return " ".join(w[1:] if w and w[0] == "the" else w)


class Matcher:
    """Which trends a headline, and the companies named in a story, belong to."""

    def __init__(self, labels=LABELS):
        wrap = lambda p: re.compile(rf"(?<![a-z0-9])(?:{p})(?![a-z0-9])")
        self.words, self.need = [], []
        for r in _read(os.path.join(labels, "trend_phrases.csv")):
            if r["phrases"]:
                self.words.append((r["trend"], wrap(r["phrases"])))
            if r["phrases_with_a_business_word"]:
                self.need.append((r["trend"], wrap(r["phrases_with_a_business_word"])))
        self.trends = [t for t, _ in self.words]
        self.quick = wrap("|".join(p.pattern[len(r"(?<![a-z0-9])(?:"):-len(r")(?![a-z0-9])")] for _, p in self.words + self.need)) if self.words else None
        known = {r["id"]: r for r in _read(os.path.join(labels, "company_words.csv"))}
        self.company = {}                        # words -> (rule, company, trends)
        self.org = {}                            # full name -> trends, for the companies named inside a story
        for s in _read(os.path.join(labels, "trend_stocks.csv")):
            if s["trend"] == "Other":
                continue
            r, core = known.get(s["id"] or s["ticker"]), core_name(s["name"])
            if r:
                rows = [w.rsplit(":", 1) for w in r["words"].split("|") if w]
                name = r["company"]
            else:                                # a stock that joined later: only its own name, and strictly
                rows, name = [[core, "stock" if " " not in core else "business"]] if len(core) > 2 else [], s["name"]
            for w, rule in rows:
                old = self.company.get(w)
                self.company[w] = (rule, name, (old[2] if old else set()) | {s["trend"]})
            for w in {core} | {w for w, rule in rows if rule == "alone" or " " in w}:
                if len(w) > 3 and w not in FOOTER:
                    self.org.setdefault(w, set()).add(s["trend"])
        self.longest = max((w.count(" ") + 1 for w in self.company), default=1)

    def headline(self, title):
        """(trends by words, trends by company, company names) for one headline."""
        w = plain(title)
        t = w.split()
        if len(t) < 3:
            return set(), set(), []
        have, business = set(t), None
        by_words = set()
        if self.quick and self.quick.search(w):
            by_words = {k for k, p in self.words if p.search(w)}
            if have & BUSINESS:
                by_words |= {k for k, p in self.need if p.search(w)}
        by_company, names, i = set(), [], 0
        while i < len(t):
            for n in range(min(self.longest, len(t) - i), 0, -1):
                hit = self.company.get(" ".join(t[i:i + n]))
                if hit and (hit[0] == "alone" or hit[0] == "business" and have & BUSINESS or hit[0] == "bank" and not have & CALLS
                            or hit[0] == "stock" and set(t[i + n:i + n + 2]) & STOCKISH):
                    by_company |= hit[2]
                    names.append(hit[1])
                    i += n - 1
                    break
            i += 1
        return by_words, by_company, list(dict.fromkeys(names))

    def named(self, orgs):
        """The trends of the companies GDELT found inside a story."""
        out = set()
        for q in set(orgs):
            while q and q not in self.org and " " in q and q.rsplit(" ", 1)[1] in LEGAL:
                q = q.rsplit(" ", 1)[0]
            if q not in FOOTER:
                out |= self.org.get(q, set())
        return out


# ---------------------------------------------------------------- stories
def outlet(url):
    h = urllib.parse.urlsplit(url).netloc.lower().split(":")[0]
    while h.count(".") >= 1:
        if h in OUTLETS:
            return OUTLETS[h]
        h = h.split(".", 1)[1]
    return ""


def clean_link(url):
    p = urllib.parse.urlsplit(url.strip())
    return f"https://{p.netloc.lower().split(':')[0]}{p.path}"


def clean_title(s):
    """The headline without the site's or section's name at the end."""
    s = " ".join(html.unescape(html.unescape(s)).split())
    s = re.sub(r"\s+[|]\s+[^|]{1,60}$", "", s)
    return re.sub(r"\s+[-\u2013\u2014]\s+(?:Business Insider|CNBC|BBC News|BBC|CNN|Fortune|Los Angeles Times|The New York Times|Bloomberg|Reuters|Barron's|MarketWatch|WSJ|Investor's Business Daily)$", "", s).strip()


def wanted(title, link):
    return bool(title) and " " in title and not SKIP.search(urllib.parse.urlsplit(link).path) and not SKIP_TITLE.search(title)


def gdelt_rows(text):
    """[(outlet, headline, link, [companies named])] in one 15-minute file."""
    out = []
    for line in text.split("\n"):
        x = line.split("\t")
        if len(x) < 27:
            continue
        o = outlet(x[4])
        if not o:
            continue
        m = re.search(r"<PAGE_TITLE>(.*?)</PAGE_TITLE>", x[26])
        out.append((o, clean_title(m[1]) if m else "", clean_link(x[4]), [plain(q) for q in x[13].split(";") if q]))
    return out


def gdelt_file(at):
    """One 15-minute file: (time, rows or None, what went wrong)."""
    url, err = f"http://data.gdeltproject.org/gdeltv2/{at:%Y%m%d%H%M%S}.gkg.csv.zip", ""
    for n in range(3):
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=90)
            if r.status_code == 404:
                return at, None, "missing"
            if r.status_code == 200:
                z = zipfile.ZipFile(io.BytesIO(r.content))
                return at, gdelt_rows(z.read(z.namelist()[0]).decode("utf-8", "replace")), ""
            err = str(r.status_code)
        except (requests.RequestException, zipfile.BadZipFile, IndexError) as e:
            err = type(e).__name__
        time.sleep(4 * (n + 1))
    return at, None, err


def feed_rows(text):
    """[(time or None, headline, link)] in one feed."""
    out = []
    for item in re.findall(r"<(?:item|entry)[ >].*?</(?:item|entry)>", text, re.S):
        def get(k):
            m = re.search(rf"<{k}(?:\s[^>]*)?>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</{k}>", item, re.S)
            return m[1].strip() if m else ""
        link = get("link") or (re.search(r'<link[^>]*href="([^"]+)"', item) or ["", ""])[1]
        when = None
        for k in ("pubDate", "published", "updated"):
            s = get(k)
            if s:
                try:
                    when = email.utils.parsedate_to_datetime(s) if "," in s else dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
                    when = (when if when.tzinfo else when.replace(tzinfo=UTC)).astimezone(UTC)
                    break
                except (ValueError, TypeError):
                    pass
        if link:
            out.append((when, clean_title(get("title")), clean_link(html.unescape(link))))
    return out


def feed_text(raw):
    """Feeds are UTF-8 unless they say otherwise; the web server's own label is often wrong or missing."""
    said = re.search(rb'<\?xml[^>]*encoding=["\']([\w-]+)', raw[:200])
    for code in (said[1].decode() if said else "utf-8", "utf-8"):
        try:
            return raw.decode(code)
        except (UnicodeDecodeError, LookupError):
            pass
    return raw.decode("latin-1")


def allowed(url, seen={}):
    """Does the site's robots.txt allow this? No file (404) means yes; anything unclear means no."""
    p = urllib.parse.urlsplit(url)
    if p.netloc not in seen:
        try:
            r = requests.get(f"{p.scheme}://{p.netloc}/robots.txt", headers={"User-Agent": UA}, timeout=30)
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
            seen[p.netloc] = rp if r.status_code == 200 else r.status_code == 404
        except requests.RequestException:
            seen[p.netloc] = False
    ok = seen[p.netloc]
    return ok if isinstance(ok, bool) else ok.can_fetch(UA, url)


def read_feed(url):
    if not allowed(url):
        return None, "not allowed"
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=40)
        return (feed_rows(feed_text(r.content)), "") if r.status_code == 200 else (None, str(r.status_code))
    except requests.RequestException as e:
        return None, type(e).__name__


def post_row(item, handle, hosts):
    """(time, headline, link, source) of one Bluesky post, or None when it isn't one of the outlet's stories."""
    p, r = item["post"], item["post"]["record"]
    if item.get("reason") or p["author"]["handle"] != handle:        # someone else's post, passed on
        return None
    when = min(_time(r["createdAt"]), _time(p["indexedAt"])).astimezone(UTC)
    own = lambda u: any(h == x or h.endswith("." + x) for h in [urllib.parse.urlsplit(u).netloc.lower()] for x in hosts)
    e = p.get("embed") or {}
    card = e.get("external") or (e.get("media") or {}).get("external") or {}
    if card.get("title") and own(card.get("uri", "")):
        title = re.sub(r"^\s*\w+(?: \w+)?\s*\|\s*(?=.{20})", "", html.unescape(card["title"]))
        return when, clean_title(title), clean_link(card["uri"]), "bluesky"
    links = [x["uri"] for f in r.get("facets") or () for x in f.get("features", ()) if own(x.get("uri", ""))]
    text = r.get("text", "").strip()
    if card or not links or re.search(r"\bpodcast|\blisten\b|newsletter|^\W*good (?:morning|evening)", text, re.I):
        return None
    text = re.split(r"\n|https?://|\b(?:" + "|".join(re.escape(h) for h in hosts) + r")/", text)[0]
    text = re.sub(r"\s*\b(?:read more|read our \w+ story|tap here[^:]*|full story)[^.]*:?\s*$", "", text, flags=re.I)
    text = re.sub(r"^\W*(?:ft exclusive|breaking news|breaking|just in|exclusive|opinion|from the archive)\s*:\s*", "", re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", "", text).strip(), flags=re.I)
    first = re.match(r".{25,}?(?<!\b[A-Z])(?<!\b(?:Mr|Ms|Dr|St|vs|Co))(?<!\b(?:Mrs|Inc|Gen|Sen|Rep|Gov))[.?!](?=\s+[\"\u201c\u2018A-Z]|$)", text, re.S)
    return when, clean_title(first[0] if first else text).rstrip(" .:"), clean_link(links[0]), "bluesky text"


def read_posts(handle, since, hosts=()):
    """Every story an outlet posted on Bluesky since then, oldest first: (rows, what went wrong).
    All or nothing: if one page can't be had, the next run starts from the same place."""
    if not allowed(BSKY):
        return None, "not allowed"
    out, cursor = [], None
    while True:
        r, err = None, ""
        for n in range(5):
            try:
                r = requests.get(BSKY, params={"actor": handle, "limit": 100, "filter": "posts_no_replies", **({"cursor": cursor} if cursor else {})}, headers={"User-Agent": UA}, timeout=40)
                if r.status_code == 200:
                    page = r.json()
                    break
                err = str(r.status_code)
            except (requests.RequestException, ValueError) as e:
                err = type(e).__name__
            r = None
            time.sleep(5 * (n + 1))
        if r is None:
            return None, err
        times = [min(_time(x["post"]["record"]["createdAt"]), _time(x["post"]["indexedAt"])) for x in page.get("feed", ()) if not x.get("reason")]
        out += [y for y in (post_row(x, handle, hosts) for x in page.get("feed", ())) if y and y[0] >= since]
        old, cursor = cursor, page.get("cursor")
        if not cursor or cursor == old or times and max(times) < since:
            return sorted(set(out)), ""


# ---------------------------------------------------------------- saving
class Book:
    """The day files. A story is saved once per outlet, by link or by headline."""

    def __init__(self, folder, at):
        self.folder, self.at = folder, at
        self.new, self.count, self.total = defaultdict(list), defaultdict(Counter), defaultdict(Counter)
        self.seen, self.loaded = set(), set()
        self.days = defaultdict(set)             # link or headline -> the days it was saved

    def path(self, kind, day):
        return os.path.join(self.folder, kind, day[:7], day + ".csv")

    def _load(self, day, back=3):
        d = dt.date.fromisoformat(day)
        for n in range(-back, 4):
            x = (d + dt.timedelta(n)).isoformat()
            if x not in self.loaded:
                self.loaded.add(x)
                for r in _read(self.path("stories", x)):
                    for k in ((r["outlet"], r["link"]), (r["outlet"], plain(r["headline"]))):
                        self.seen.add(k)
                        self.days[k].add(x)

    def add(self, match, when, o, title, link, orgs, source, late=False):
        day = when.astimezone(ET).date().isoformat()
        if not wanted(title, link):
            return
        post = source.startswith("bluesky")
        self._load(day, AGAIN if post else 3)
        keys = {(o, link), (o, plain(title))}
        if not post and keys & self.seen:
            return
        words, company, names = match.headline(title)
        if post:
            d = dt.date.fromisoformat(day)
            old = any(abs((d - dt.date.fromisoformat(x)).days) <= AGAIN for k in keys for x in self.days.get(k, ()))
            if old or not (words or company):
                self.total[day][o, source] += not late
                return
            late = False
        self.seen |= keys
        if late and not (words or company):
            return                               # can't tell if it was in the total already
        drops = match.named(orgs) - words - company
        self.total[day][o, source] += 1
        for t in words:
            self.count[day][o, source, t, 0] += 1
        for t in company - words:
            self.count[day][o, source, t, 1] += 1
        for t in drops:
            self.count[day][o, source, t, 2] += 1
        if words or company:
            for k in keys:
                self.days[k].add(day)
            self.new[day].append([day, f"{when.astimezone(UTC):%Y-%m-%dT%H:%M:%SZ}", o, title, "; ".join(sorted(words)), "; ".join(sorted(company - words)),
                                  "; ".join(names), link, source, self.at])

    def save(self):
        for day, rows in sorted(self.new.items()):
            p = self.path("stories", day)
            old = [[r[c] for c in STORY] for r in _read(p)]
            _write(p, STORY, sorted(old + rows, key=lambda r: (r[1], r[2], r[3])))
        for day in sorted(self.total):
            p, sums = self.path("counts", day), {}
            for r in _read(p):
                sums[r["outlet"], r["source"], r["trend"]] = [int(r[c] or 0) for c in COUNT[4:]]
            for (o, s), n in self.total[day].items():
                sums.setdefault((o, s, ""), [0, 0, 0, 0])[3] += n
            for (o, s, t, k), n in self.count[day].items():
                sums.setdefault((o, s, t), [0, 0, 0, 0])[k] += n
            _write(p, COUNT, [[day, *k, *v] for k, v in sorted(sums.items())])
        return sum(map(len, self.new.values()))


def _write(path, cols, rows):
    """Written next to the old file and then swapped in, so a crash can't leave half a file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)
    os.replace(path + ".tmp", path)


# ---------------------------------------------------------------- runs
def _iso(t):
    return f"{t:%Y-%m-%dT%H:%M:%SZ}"


def _time(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def run(now=None, get=gdelt_file, feed=read_feed, posts=read_posts, folder=FOLDER, state_path=STATE, labels=LABELS, pool=None):
    """Everything since the last run. Returns (stories saved, problem to raise or None)."""
    now = (now or dt.datetime.now(UTC)).replace(microsecond=0)
    state = {}
    if os.path.exists(state_path):
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    match, book = Matcher(labels), Book(folder, _iso(now))
    last = _time(state["through"]) if state.get("through") else now.replace(minute=0, second=0) - dt.timedelta(days=1)
    todo, t = [], last + STEP
    while t <= now - STEP and len(todo) < MOST:
        todo.append(t)
        t += STEP
    holes = [_time(h) for h in state.get("missing", [])]
    again = [h for h in holes if now - h <= RETRY]
    got = {at: (rows, err) for at, rows, err in (pool or map)(get, again + todo)}
    through, gone = last, [h for h in holes if now - h > RETRY]
    lost = state.get("lost", [])[-200:] + [_iso(h) for h in gone]
    missing = [h for h in again if got[h][0] is None]
    stuck = False
    for at in again + todo:
        rows, _ = got[at]
        if at in holes:
            pass
        elif stuck:
            continue
        elif rows is None and now - at <= WAIT:      # may still be on its way: the next run starts here
            stuck = True
            continue
        else:
            through = at
            if rows is None:
                missing.append(at)
        for o, title, link, orgs in rows or ():
            book.add(match, at, o, title, link, orgs, "gdelt")
    feeds, marks = {}, state.get("feeds", {})
    for o, urls in FEEDS.items():
        for u in urls:
            rows, err = feed(u)
            mark = marks.get(u, {})
            newest = _time(mark["newest"]) if mark.get("newest") else None
            fresh = sorted((r for r in rows or () if r[0] and r[0] <= now + STEP), key=lambda r: r[0])
            for w, h, l in fresh:
                # Older than the newest one read last time: either read already, or put in the feed late.
                book.add(match, w, o, h, l, [], "feed", late=newest is not None and w <= newest)
            top = max([w for w, _, _ in fresh] + ([newest] if newest else []), default=None)
            feeds[u] = {"newest": _iso(top) if top else None, "problem": err or ("" if rows else "empty"), "worked": _iso(now) if rows else mark.get("worked")}
    accounts, quiet = {}, []
    for o, (handle, hosts) in ACCOUNTS.items():
        mark = state.get("accounts", {}).get(o, {})
        newest = _time(mark["newest"]) if mark.get("newest") else None
        rows, err = posts(handle, newest - OVERLAP if newest else _time(POSTS_FROM), hosts)
        fresh = [r for r in rows or () if r[0] <= now + STEP]
        for w, h, l, source in fresh:
            book.add(match, w, o, h, l, [], source, late=newest is not None and w <= newest)
        top = max([r[0] for r in fresh] + ([newest] if newest else []), default=None)
        silent = top is not None and now - top > LATE and o not in MAY_BE_QUIET
        if silent and not mark.get("told"):
            quiet.append(o)
        accounts[o] = {"newest": f"{top.astimezone(UTC):%Y-%m-%dT%H:%M:%S.%fZ}" if top else None, "problem": err, "told": silent}
    saved = book.save()
    # The newest file that really came. `through` moves on past files that never do.
    news = max([at for at, (rows, _) in got.items() if rows is not None] + [_time(state["news"]) if state.get("news") else last])
    behind = now - news
    problem = None
    if behind > LATE:
        if not state.get("told"):
            problem = f"No new headline files from GDELT since {_iso(news)}"
    if quiet:
        problem = "; ".join(([problem] if problem else []) + [f"Nothing new on Bluesky for 3 days from {', '.join(quiet)}"])
    out = {"through": _iso(through), "news": _iso(news), "ran": _iso(now), "saved": saved, "missing": [_iso(h) for h in sorted(missing)], "lost": lost, "told": behind > LATE, "feeds": feeds, "accounts": accounts}
    os.makedirs(os.path.dirname(state_path), exist_ok=True)
    with open(state_path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    os.replace(state_path + ".tmp", state_path)
    return saved, problem


def past(first, last, folder):
    """A past stretch, straight from GDELT, for days before the collector started."""
    t = dt.datetime.combine(first, dt.time(), ET).astimezone(UTC)
    end = min(dt.datetime.combine(last + dt.timedelta(1), dt.time(), ET).astimezone(UTC), dt.datetime.now(UTC).replace(microsecond=0) - STEP)
    times = []
    while t < end:
        times.append(t)
        t += STEP
    match, book, gone = Matcher(), Book(folder, _iso(dt.datetime.now(UTC))), []
    with ProcessPoolExecutor(8) as p:
        for at, rows, err in p.map(gdelt_file, times, chunksize=8):
            if rows is None:
                gone.append(f"{_iso(at)} {err}")
            for o, title, link, orgs in rows or ():
                book.add(match, at, o, title, link, orgs, "gdelt")
    n = book.save()
    print(f"{n} headlines from {len(times)} files, {len(gone)} files missing", gone[:20])
    with open(os.path.join(folder, f"missing_{first}.json"), "w", encoding="utf-8") as f:
        json.dump(gone, f)


if __name__ == "__main__":
    if len(sys.argv) == 4:
        past(dt.date.fromisoformat(sys.argv[1]), dt.date.fromisoformat(sys.argv[2]), sys.argv[3])
    else:
        with ProcessPoolExecutor(8) as p:
            n, trouble = run(pool=p.map)
        print(f"{n} new headlines saved")
        if trouble:
            print(f"::error::{trouble}")
            sys.exit(1)
