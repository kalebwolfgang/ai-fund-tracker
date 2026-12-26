"""One-time check, run by hand: which outlets can we get real headlines from?
  1. GDELT's detailed files (15 minutes each), which carry the headline itself
  2. the outlets' own public feeds, asked for only where the site's robots.txt allows it"""
import csv, datetime as dt, html, io, json, re, sys, time, urllib.parse, urllib.robotparser, zipfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from collector.news_history import outlet

UA = 'ai-fund-tracker/1.0 (+https://github.com/kalebwolfgang/ai-fund-tracker)'
FEEDS = {
    'bloomberg.com': ['https://feeds.bloomberg.com/markets/news.rss', 'https://feeds.bloomberg.com/technology/news.rss', 'https://feeds.bloomberg.com/industries/news.rss'],
    'wsj.com': ['https://feeds.content.dowjones.io/public/rss/RSSMarketsMain', 'https://feeds.content.dowjones.io/public/rss/WSJcomUSBusiness', 'https://feeds.content.dowjones.io/public/rss/RSSWSJD'],
    'ft.com': ['https://www.ft.com/markets?format=rss', 'https://www.ft.com/companies?format=rss', 'https://www.ft.com/technology?format=rss'],
    'nytimes.com': ['https://rss.nytimes.com/services/xml/rss/nyt/Business.xml', 'https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml', 'https://rss.nytimes.com/services/xml/rss/nyt/Economy.xml'],
    'cnbc.com': ['https://www.cnbc.com/id/100003114/device/rss/rss.html', 'https://www.cnbc.com/id/10001147/device/rss/rss.html', 'https://www.cnbc.com/id/19854910/device/rss/rss.html'],
    'marketwatch.com': ['https://feeds.content.dowjones.io/public/rss/mw_topstories', 'https://feeds.content.dowjones.io/public/rss/mw_marketpulse'],
    'economist.com': ['https://www.economist.com/finance-and-economics/rss.xml', 'https://www.economist.com/business/rss.xml'],
    'reuters.com': ['https://www.reuters.com/arc/outboundfeeds/rss/?outputType=xml'],
    'fortune.com': ['https://fortune.com/feed/'], 'forbes.com': ['https://www.forbes.com/business/feed/', 'https://www.forbes.com/innovation/feed/'],
    'businessinsider.com': ['https://feeds.businessinsider.com/custom/all', 'https://www.businessinsider.com/rss'],
    'theguardian.com': ['https://www.theguardian.com/business/rss', 'https://www.theguardian.com/technology/rss'],
    'bbc.co.uk': ['https://feeds.bbci.co.uk/news/business/rss.xml', 'https://feeds.bbci.co.uk/news/technology/rss.xml'],
    'axios.com': ['https://api.axios.com/feed/'], 'techcrunch.com': ['https://techcrunch.com/feed/'], 'theverge.com': ['https://www.theverge.com/rss/index.xml'],
    'washingtonpost.com': ['https://feeds.washingtonpost.com/rss/business'], 'asia.nikkei.com': ['https://asia.nikkei.com/rss/feed/nar'], 'finance.yahoo.com': ['https://finance.yahoo.com/news/rssindex'],
    'barrons.com': ['https://feeds.content.dowjones.io/public/rss/barrons_topstories'], 'latimes.com': ['https://www.latimes.com/business/rss2.0.xml'],
}


def feeds():
    out = {}
    for o, urls in FEEDS.items():
        for u in urls:
            p = urllib.parse.urlsplit(u); r = {}
            try:
                b = requests.get(f'{p.scheme}://{p.netloc}/robots.txt', headers={'User-Agent': UA}, timeout=20)
                r['robots'] = b.status_code
                rp = urllib.robotparser.RobotFileParser(); rp.parse(b.text.splitlines() if b.status_code == 200 else [])
                r['allowed'] = rp.can_fetch(UA, u) if b.status_code == 200 else b.status_code == 404
                if r['allowed'] or b.status_code in (404,):
                    x = requests.get(u, headers={'User-Agent': UA}, timeout=30)
                    t = re.findall(r'<(?:item|entry)[ >].*?</(?:item|entry)>', x.text, re.S)
                    g = lambda s, k: (re.search(rf'<{k}[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{k}>', s, re.S) or [0, ''])[1][:140]
                    d = [g(i, 'pubDate') or g(i, 'published') or g(i, 'updated') for i in t]
                    r.update(status=x.status_code, items=len(t), first=[g(i, 'title') for i in t[:3]], dates=[d[0], d[-1]] if d else [], copyright=g(x.text, 'copyright'))
            except requests.RequestException as e:
                r['error'] = type(e).__name__
            out[u] = r; print(o, u, r, flush=True)
    return out


def one(ts):
    try:
        r = requests.get(f'http://data.gdeltproject.org/gdeltv2/{ts}.gkg.csv.zip', timeout=90)
        if r.status_code != 200: return ts, None, r.status_code
        z = zipfile.ZipFile(io.BytesIO(r.content)); rows = []
        for l in z.read(z.namelist()[0]).decode('utf-8', 'replace').split('\n'):
            x = l.split('\t')
            if len(x) > 26 and outlet(x[4]):
                m = re.search(r'<PAGE_TITLE>(.*?)</PAGE_TITLE>', x[26]); rows.append((outlet(x[4]), html.unescape(m[1]) if m else '', x[4][:160]))
        return ts, rows, len(r.content)
    except Exception as e:
        return ts, None, type(e).__name__


def gdelt():
    out = {}
    for d in ('20260210', '20260603', '20260923', '20261216'):
        t = time.time(); ts = [f'{d}{h:02d}{m:02d}00' for h in range(24) for m in (0, 15, 30, 45)]; c, n, ex, bad, size = Counter(), Counter(), defaultdict(list), [], 0
        with ThreadPoolExecutor(6) as p:
            for s, rows, e in p.map(one, ts):
                if rows is None: bad.append([s, e]); continue
                size += e
                for o, h, u in rows:
                    c[o] += 1; n[o] += bool(h)
                    if len(ex[o]) < 5: ex[o].append([h, u])
        out[d] = dict(seconds=round(time.time() - t), mb=round(size / 1e6), stories=c, with_headline=n, bad=bad, examples=ex); print(d, out[d]['seconds'], out[d]['mb'], c, n, bad[:5], flush=True)
    return out


if __name__ == '__main__':
    Path('data/news').mkdir(exist_ok=True)
    Path('data/news/probe.json').write_text(json.dumps({'feeds': feeds(), 'gdelt': gdelt()}, indent=1, ensure_ascii=False))
