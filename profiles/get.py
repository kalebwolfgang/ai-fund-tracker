import json,sys,time,random
import yfinance as yf
part,of=int(sys.argv[1]),int(sys.argv[2]); L=json.load(open('profiles/symbols.json'))[part::of]; out={}; bad=0
for i,(id,t,name,y,alt) in enumerate(L):
    tries=[x for x in [y]+alt if x]
    if y and y.endswith('.TW'): tries.append(y+'O')
    if y and y.endswith('.KS'): tries.append(y[:-3]+'.KQ')
    for s in tries:
        for k in range(4):
            try:
                d=yf.Ticker(s).info; break
            except Exception as e:
                d={}; m=str(e)
                if '429' in m or 'Too Many' in m or 'Rate' in m: time.sleep(45*(k+1)); continue
                break
        if d.get('longBusinessSummary') or d.get('industry'):
            out[id]={'y':s,'n':d.get('longName') or d.get('shortName'),'i':d.get('industry'),'sec':d.get('sector'),'d':d.get('longBusinessSummary'),'c':d.get('country'),'cap':d.get('marketCap'),'q':d.get('quoteType')}; break
        time.sleep(.3)
    else: bad+=1
    if i%50==0: print(i,len(out),bad,flush=True)
    time.sleep(.5+random.random()*.4)
json.dump(out,open(f'profiles/out{part}.json','w')); print('done',len(L),len(out))
