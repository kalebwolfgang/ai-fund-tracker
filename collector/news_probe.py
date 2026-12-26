"""One-time check, run by hand: how well does GDELT (a free public news index) cover each big paper?

Asks two GDELT sources and saves what came back to data/news/probe_files.json and probe_search.json:
  1. its search service: stories per year from each paper
  2. its daily files: a few sample days, with how many stories each paper has in them
Reads story counts, links and company names only, never the articles."""
import csv, io, json, re, sys, time, urllib.parse, zipfile
from collections import Counter, defaultdict
from pathlib import Path

import requests

OUT = Path('data/news/probe.json')
PAPERS = ['bloomberg.com', 'ft.com', 'nytimes.com', 'wsj.com', 'reuters.com', 'cnbc.com', 'economist.com', 'barrons.com',
          'marketwatch.com', 'forbes.com', 'fortune.com', 'businessinsider.com', 'washingtonpost.com', 'theguardian.com',
          'bbc.com', 'bbc.co.uk', 'apnews.com', 'axios.com', 'finance.yahoo.com', 'fool.com', 'seekingalpha.com', 'investors.com',
          'techcrunch.com', 'theverge.com', 'wired.com', 'cnn.com', 'asia.nikkei.com', 'benzinga.com', 'thestreet.com', 'investopedia.com',
          'usatoday.com', 'latimes.com', 'qz.com', 'zacks.com', 'nasdaq.com', 'kiplinger.com', 'morningstar.com']
DAYS = ['20150105', '20170118', '20180516', '20190911', '20200610', '20210714', '20220608', '20230524', '20240214', '20250115', '20250924', '20260408', '20260603', '20261209']
csv.field_size_limit(10**9)


def get(url, tries=3, wait=8, **kw):
    err = ''
    for n in range(tries):
        try:
            r = requests.get(url, timeout=60, **kw)
            if r.status_code == 200 and not r.text[:200].lower().startswith('please limit') if 'api/v2' in url else r.status_code == 200:
                return r, n
            err = f'{r.status_code} {r.text[:120] if len(r.content) < 5000 else ""}'
        except requests.RequestException as e:
            err = type(e).__name__
        time.sleep(wait * (n + 1))
    return err, tries


def search():
    out = {}
    for p in PAPERS[:6]:
        q = urllib.parse.urlencode({'query': f'domainis:{p} (stocks OR shares OR company)', 'mode': 'timelinevolraw', 'format': 'json', 'startdatetime': '20170101000000', 'enddatetime': '20261225000000'})
        r, n = get('https://api.gdeltproject.org/api/v2/doc/doc?' + q)
        if isinstance(r, str):
            out[p] = {'error': r}
        else:
            try:
                rows = r.json()['timeline'][0]['data']
                y = Counter()
                for x in rows:
                    y[x['date'][:4]] += x['value']
                out[p] = {'tries': n + 1, 'points': len(rows), 'years': y, 'sample': rows[-2:]}
            except (ValueError, KeyError, IndexError) as e:
                out[p] = {'error': f'{type(e).__name__} {r.text[:200]}'}
        print(p, json.dumps(out[p])[:300], flush=True)
        time.sleep(6)
    return out


def files():
    out = {}
    for d in DAYS:
        t = time.time()
        r, _ = get(f'http://data.gdeltproject.org/gkg/{d}.gkg.csv.zip', tries=2, wait=5)
        if isinstance(r, str):
            out[d] = {'error': r}
            print(d, r, flush=True)
            continue
        z = zipfile.ZipFile(io.BytesIO(r.content))
        n, c, ex = 0, Counter(), defaultdict(list)
        with z.open(z.namelist()[0]) as f:
            head = f.readline().decode('utf-8', 'replace').rstrip('\n').split('\t')
            for line in f:
                x = line.decode('utf-8', 'replace').rstrip('\n').split('\t')
                n += 1
                for u in re.split(r'<UDIV>|;(?=http)', x[-1]):
                    h = urllib.parse.urlsplit(u).netloc.lower().removeprefix('www.')
                    for p in PAPERS:
                        if h == p or h.endswith('.' + p):
                            c[p] += 1
                            if len(ex[p]) < 4:
                                ex[p].append([u[:200], x[6][:200] if len(x) > 6 else ''])
        out[d] = {'mb': round(len(r.content) / 1e6, 1), 'rows': n, 'seconds': round(time.time() - t), 'head': head, 'papers': c, 'examples': ex}
        print(d, out[d]['mb'], 'MB', n, 'rows', dict(c), flush=True)
    return out


if __name__ == '__main__':
    OUT.parent.mkdir(parents=True, exist_ok=True)
    what = sys.argv[1]
    (OUT.parent / f'probe_{what}.json').write_text(json.dumps({'files': files, 'search': search}[what](), indent=1))
