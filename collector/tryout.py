import json,os,urllib.request,urllib.parse,time,datetime as D,random
from concurrent.futures import ThreadPoolExecutor
W=json.load(open('collector/_urls.json')); H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36'}
def one(kv):
    i,s=kv
    for k in range(4):
        try:
            u=f"https://query{1+k%2}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?range=2y&interval=1d&events=div%2Csplit"
            r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=20))['chart']['result'][0]
            a=r['indicators'].get('adjclose',[{}])[0].get('adjclose') or r['indicators']['quote'][0]['close']
            off=r['meta'].get('gmtoffset',0)
            rows=[[ (D.datetime(1970,1,1)+D.timedelta(seconds=t+off)).strftime('%Y-%m-%d'),round(c,5)] for t,c in zip(r['timestamp'],a) if c]
            return i,[s,r['meta'].get('currency'),r['meta'].get('longName') or r['meta'].get('shortName'),rows]
        except Exception as e:
            err=str(e)[:80]
            if '404' in err: break
            time.sleep(2*(k+1)+random.random())
    return i,[s,None,err,[]]
os.makedirs('tryout',exist_ok=True)
with ThreadPoolExecutor(6) as ex: R=dict(ex.map(one,W.items()))
json.dump(R,open('tryout/px.json','w'))
json.dump({'ok':sum(1 for v in R.values() if v[3]),'bad':[v[0]+':'+str(v[2]) for v in R.values() if not v[3]][:200]},open('tryout/_index.json','w'))
