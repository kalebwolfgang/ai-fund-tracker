"""How often each company is named inside the big outlets' articles (added Dec 27, 2026).

  data/headlines/companies/{month}.csv   date, ticker, name_drops: stories that day that name the company
                                         in the text but not in the headline. The row with no ticker is
                                         the day's total number of stories, so a day that couldn't be
                                         read is never mistaken for a quiet one.

The 24-vote account (collector/votes.py) uses the last 21 trading days of this as its news part. It
reads GDELT's one-file-a-day news index, the same file and the same matching its test used from 2018
on, so the numbers mean the same thing live as they did in the test. That is why it is separate from
collector/headlines.py, which reads the 15-minute files and counts trends, not companies.

A day's file comes out early the next morning. Every run asks for each day of the last KEEP that isn't
saved yet, so a missed run fixes itself. Articles are never opened. Plain Python, no AI.

NAMES. data/labels/company_names.csv: a name, the US tickers it stands for, and
  in_headline   0 = enough on its own, 1 = only next to a money word, 2 = only right before a stock word
  inside        yes = also looked for among the companies GDELT found in the story
A stock that joins the trend list later is looked for by its full name (two share classes count together).

Run with:  python -m collector.company_news
"""
import csv
import datetime as dt
import os
import re
import sys
from collections import Counter, defaultdict

from collector import news_history
from collector.headlines import FOOTER, _read, _write, core_name

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
FOLDER = os.path.join(DATA, "headlines", "companies")
LABELS = os.path.join(DATA, "labels")
COLUMNS = ["date", "ticker", "name_drops"]
KEEP = 45                 # days that are asked for again until they are in
MOST = 45                 # days read in one run
LATE = 4                  # nothing new for this many days turns the run red
FEW = 60                  # fewer stories than this is not a whole day (Christmas had 247)
NO_COUNT = {"sport", "sports", "football", "music", "tv-and-radio", "film", "lifestyle", "food", "recipes", "obituaries", "travel", "weather", "crossword"}
MONEY = set("stock stocks shares share earnings revenue profit profits sales ceo q1 q2 q3 q4 results guidance forecast ipo investors investor analyst analysts upgrade "
            "downgrade rally surge surges surged soar soars soared plunge plunges plunged tumble tumbles jumps jump falls drop drops buy sell bullish bearish market nasdaq "
            "valuation dividend buyback deal acquisition acquire merger wall street".split())
STOCK = set("stock stocks shares share earnings revenue ceo inc corp q1 q2 q3 q4 investors".split())
ENDING = re.compile(r" (?:inc|corp|corporation|ltd|limited|plc|llc|co|company|companies|holdings|group|incorporated|the)$")


class Names:
    def __init__(self, labels=LABELS):
        self.head, self.inside, have = {}, {}, set()
        for r in _read(os.path.join(labels, "company_names.csv")):
            who = tuple(r["tickers"].split()) or (r["name"],)       # a company nobody here follows still takes up its words
            have |= set(r["tickers"].split())
            if r["in_headline"]:
                self.head[r["name"]] = (int(r["in_headline"]), who)
            if r["inside"]:
                self.inside[r["name"]] = who
        self.follow = set(have)
        new = defaultdict(set)
        for s in _read(os.path.join(labels, "trend_stocks.csv")):
            if s.get("us_ticker") and s["us_ticker"] not in have:
                new[core_name(s["name"])].add(s["us_ticker"])
        for name, who in new.items():
            if " " in name and name not in self.inside and name not in self.head and name not in FOOTER:
                self.head[name], self.inside[name] = (0, tuple(sorted(who))), tuple(sorted(who))
                self.follow |= who

    def headline(self, words):
        """The companies a headline names."""
        t, out, have, i = words.split(), set(), None, 0
        if len(t) < 3:
            return out
        while i < len(t):
            for n in (4, 3, 2, 1):
                hit = self.head.get(" ".join(t[i:i + n])) if i + n <= len(t) else None
                if not hit:
                    continue
                if hit[0] == 2 and not set(t[i + n:i + n + 2]) & STOCK:
                    continue
                if hit[0] == 1:
                    have = have or set(t)
                    if not have & MONEY:
                        continue
                out.add(hit[1])
                i += n - 1
                break
            i += 1
        return out

    def named(self, orgs):
        """The companies among the ones GDELT found inside a story."""
        out = set()
        for q in orgs:
            while q and q not in self.inside and ENDING.search(q):
                q = ENDING.sub("", q)
            if q in self.inside:
                out.add(self.inside[q])
        return out


def count(rows, names):
    """(stories, {ticker: stories that name it only in the text}) of one day's file."""
    total, n = 0, Counter()
    for line in rows:
        x = line.split("\t")
        section, _, words = x[2].partition("|") if len(x) >= 4 else ("", "", "")
        if len(x) < 4 or section in NO_COUNT:
            continue
        total += 1
        for who in names.named(x[3].split(";")) - names.headline(words):
            for t in who:
                if t in names.follow:
                    n[t] += 1
    return total, n


def saved(folder=FOLDER):
    """{day: {ticker: name drops}}, only for days whose file was really read."""
    out = {}
    if os.path.isdir(folder):
        for f in sorted(os.listdir(folder)):
            if f.endswith(".csv"):
                for r in _read(os.path.join(folder, f)):
                    d = out.setdefault(r["date"], {})
                    if r["ticker"]:
                        d[r["ticker"]] = int(r["name_drops"])
    return out


def save(day, total, n, folder=FOLDER):
    p = os.path.join(folder, day[:7] + ".csv")
    old = [[r[c] for c in COLUMNS] for r in _read(p) if r["date"] != day]
    _write(p, COLUMNS, sorted(old + [[day, "", total]] + [[day, t, v] for t, v in n.items()], key=lambda r: (r[0], r[1])))


def run(today=None, get=news_history.day, folder=FOLDER, labels=LABELS):
    """Reads every missing day. Returns (days added, problem to raise or None)."""
    today = today or dt.datetime.now(dt.timezone.utc).date()
    have, names, added = saved(folder), Names(labels), []
    want = [today - dt.timedelta(n) for n in range(KEEP, 0, -1)]
    for d in [d for d in want if d.isoformat() not in have][-MOST:]:
        _, rows, err = get(d)
        if not rows:
            print(f"{d}: {err or 'empty'}")
            continue
        total, n = count(rows, names)
        if total < FEW and (today - d).days <= LATE:             # half a file? Asked for again, until it is clear there is no more
            print(f"{d}: only {total} stories so far")
            continue
        save(d.isoformat(), total, n, folder)
        added.append(d.isoformat())
    newest = max(list(have) + added, default="")
    late = not newest or (today - dt.date.fromisoformat(newest)).days > LATE
    return added, f"No company news from GDELT since {newest or 'the start'}" if late else None


if __name__ == "__main__":
    done, trouble = run()
    print("company news added for", ", ".join(done) or "no new day")
    if trouble:
        print(f"::error::{trouble}")
        sys.exit(1)
