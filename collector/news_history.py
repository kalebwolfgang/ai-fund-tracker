"""One-time job, run by hand: past stories from big news outlets, for testing whether headlines
help the trend scores. Reads the daily files of GDELT (a free public news index, gdeltproject.org)
and keeps, for each story: the day, the outlet, the words in its link, and the companies GDELT
found in it. Never opens the articles themselves. Not part of the daily run.

Run with:  python -m collector.news_history 2018-01-01 2018-09-30 out_folder"""
import csv, datetime as dt, io, json, lzma, os, re, sys, time, urllib.parse, zipfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

PAPERS = ['bloomberg.com', 'ft.com', 'nytimes.com', 'wsj.com', 'reuters.com', 'cnbc.com', 'economist.com', 'barrons.com',
          'marketwatch.com', 'forbes.com', 'fortune.com', 'businessinsider.com', 'washingtonpost.com', 'theguardian.com',
          'bbc.com', 'bbc.co.uk', 'apnews.com', 'axios.com', 'finance.yahoo.com', 'fool.com', 'seekingalpha.com', 'investors.com',
          'techcrunch.com', 'theverge.com', 'wired.com', 'cnn.com', 'asia.nikkei.com', 'benzinga.com', 'thestreet.com', 'investopedia.com',
          'usatoday.com', 'latimes.com', 'qz.com', 'zacks.com', 'nasdaq.com', 'kiplinger.com', 'morningstar.com']

SKIP = {'kiplinger.com', 'usatoday.com', 'wired.com'}
KEEP = {p for p in PAPERS if p not in SKIP}
# Since Dec 30, 2026 (Kaleb: "fix ... news"). The index hardly sees Reuters, Bloomberg, the Wall Street Journal, MarketWatch, AP and the Washington Post anymore, so the big outlets above give a fifth of the stories they gave in 2016. These are more real newsrooms: business, technology, health, energy, retail and big city papers. Chosen by what they are, before any test.
# LEFT OUT on purpose: machine-written stock pages (themarketsdaily, dailypolitical, tickerreport, marketbeat and their sisters: one text per filing, the same for every company) and press releases (written by the company itself). Only with NEWS_WIDE=1: K7's weekly counts and the past test. The older accounts keep the list above.
MORE = '''marketscreener.com 4-traders.com insidermonkey.com 247wallst.com rttnews.com proactiveinvestors.com pymnts.com techradar.com newsweek.com nypost.com nbcnews.com cbsnews.com abcnews.go.com foxbusiness.com foxnews.com time.com aol.com bnnbloomberg.ca digitimes.com wccftech.com tomsguide.com tomshardware.com arstechnica.com
zdnet.com cnet.com venturebeat.com engadget.com investing.com usatoday.com wired.com kiplinger.com theregister.com theregister.co.uk pcmag.com gizmodo.com mashable.com computerworld.com cio.com informationweek.com networkworld.com fiercebiotech.com fiercepharma.com biospace.com genengnews.com oilprice.com rigzone.com industryweek.com
supplychaindive.com retaildive.com utilitydive.com financialpost.com theglobeandmail.com independent.co.uk telegraph.co.uk thisismoney.co.uk cityam.com economictimes.indiatimes.com scmp.com straitstimes.com japantimes.co.jp sfgate.com chicagotribune.com bostonglobe.com seattletimes.com dallasnews.com chron.com startribune.com denverpost.com
mercurynews.com siliconvalley.com bizjournals.com crainsnewyork.com chicagobusiness.com inc.com fastcompany.com entrepreneur.com adweek.com variety.com hollywoodreporter.com deadline.com electrek.co insideevs.com autonews.com ibtimes.com investorplace.com seattlepi.com'''.split()
if os.environ.get("NEWS_WIDE"):
    KEEP |= set(MORE)
csv.field_size_limit(10**9)


def outlet(url):
    h = urllib.parse.urlsplit(url).netloc.lower().split(':')[0]
    while h.count('.') >= 1:
        if h in KEEP:
            return h
        h = h.split('.', 1)[1]
    return ''


def words(url):
    """The part of a link that carries the headline: the piece with the most dashes."""
    parts = [p for p in urllib.parse.unquote(urllib.parse.urlsplit(url).path).split('/') if p]
    best = max(parts, key=lambda p: p.count('-') + p.count('_'), default='')
    return (parts[0] if len(parts) > 1 else '') + '|' + re.sub(r'[^a-z0-9]+', ' ', best.lower().rsplit('.htm', 1)[0]).strip()[:160]


def day(d):
    """One day's stories, or why there are none. A story listed twice counts once."""
    url, err = f'http://data.gdeltproject.org/gkg/{d:%Y%m%d}.gkg.csv.zip', ''
    for n in range(4):
        try:
            r = requests.get(url, timeout=120)
            if r.status_code == 404:
                return d, None, 'no file'
            if r.status_code == 200:
                z = zipfile.ZipFile(io.BytesIO(r.content))
                break
            err = str(r.status_code)
        except (requests.RequestException, zipfile.BadZipFile) as e:
            err = type(e).__name__
        time.sleep(10 * (n + 1))
    else:
        return d, None, err
    seen, rows = set(), []
    with z.open(z.namelist()[0]) as f:
        f.readline()
        for line in f:
            x = line.decode('utf-8', 'replace').rstrip('\n').split('\t')
            if len(x) < 11:
                continue
            for u in re.split(r'<UDIV>|;(?=https?:)', x[10]):
                o = outlet(u)
                if o:
                    w = words(u)
                    if (o, w) not in seen:
                        seen.add((o, w))
                        rows.append('\t'.join((f'{d:%Y%m%d}', o, w.replace('\t', ' '), x[6].replace('\t', ' ')[:600])))
    return d, rows, ''


if __name__ == '__main__':
    a, b = map(dt.date.fromisoformat, sys.argv[1:3])
    out = Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    days, log, tot = [a + dt.timedelta(n) for n in range((b - a).days + 1)], {}, Counter()
    with ThreadPoolExecutor(3) as ex, lzma.open(out / f'{a}.tsv.xz', 'wt', encoding='utf-8', preset=4) as f:
        for d, rows, err in ex.map(day, days):
            log[str(d)] = err or len(rows)
            for r in rows or []:
                f.write(r + '\n')
                tot[r.split('\t')[1]] += 1
    (out / f'{a}.json').write_text(json.dumps({'days': log, 'outlets': tot}))
    print(tot, {d: v for d, v in log.items() if isinstance(v, str)})
