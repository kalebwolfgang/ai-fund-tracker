"""Temporary, run by hand: every 2026 headline from big outlets in GDELT's 15-minute files, for matching to the trends.
Run with:  python -m collector.news_probe 2026-01-01 2026-02-28 out"""
import datetime as dt, html, io, json, lzma, re, sys, time, zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import requests

from collector.news_history import outlet

OUT = {'finance.yahoo.com', 'fool.com', 'benzinga.com', 'seekingalpha.com', 'zacks.com', 'nasdaq.com', 'investopedia.com'}


def one(ts):
    err = ''
    for n in range(4):
        try:
            r = requests.get(f'http://data.gdeltproject.org/gdeltv2/{ts}.gkg.csv.zip', timeout=90)
            if r.status_code == 404:
                return ts, None, '404'
            if r.status_code == 200:
                z = zipfile.ZipFile(io.BytesIO(r.content)); rows = []
                for l in z.read(z.namelist()[0]).decode('utf-8', 'replace').split('\n'):
                    x = l.split('\t')
                    if len(x) > 26:
                        o = outlet(x[4])
                        if o and o not in OUT:
                            m = re.search(r'<PAGE_TITLE>(.*?)</PAGE_TITLE>', x[26]); rows.append((ts, o, re.sub(r'\s+', ' ', html.unescape(m[1])).strip() if m else '', x[4]))
                return ts, rows, ''
            err = str(r.status_code)
        except Exception as e:
            err = type(e).__name__
        time.sleep(5 * (n + 1))
    return ts, None, err


if __name__ == '__main__':
    a, b = map(dt.date.fromisoformat, sys.argv[1:3]); out = Path(sys.argv[3]); out.mkdir(exist_ok=True); ts, d = [], a
    while d <= b:
        ts += [f'{d:%Y%m%d}{h:02d}{m:02d}00' for h in range(24) for m in (0, 15, 30, 45)]; d += dt.timedelta(1)
    bad, n = {}, 0
    with ProcessPoolExecutor(8) as p, lzma.open(out / f'titles_{a}.tsv.xz', 'wt', encoding='utf-8', preset=4) as f:
        for t, rows, e in p.map(one, ts, chunksize=8):
            if rows is None: bad[t] = e; continue
            for r in rows: f.write('\t'.join(x.replace('\t', ' ') for x in r) + '\n'); n += 1
    (out / f'titles_{a}.json').write_text(json.dumps({'stories': n, 'files': len(ts), 'bad': bad})); print(n, len(bad))
