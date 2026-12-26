import json,glob,re,time,random
import yfinance as yf
L=json.load(open('profiles/symbols.json')); out={}
for p in glob.glob('dl/**/out*.json',recursive=True): out.update(json.load(open(p)))
print('first pass',len(out),'of',len(L)); miss=[x for x in L if x[0] not in out]; print(len(miss))
def info(s):
    for k in range(4):
        try: return yf.Ticker(s).info or {}
        except Exception as e:
            if '429' in str(e) or 'Too Many' in str(e): time.sleep(45*(k+1)); continue
            return {}
    return {}
for id,t,name,y,alt in miss:
    p=t.split(); tries=[]
    if p and p[0].isdigit() and len(p[0])==6: tries=[p[0]+('.SS' if p[0][0] in '69' else '.SZ')]
    if len(p)==2 and p[1]=='LI': tries=[p[0]+'.IL']
    if len(p)==2 and p[1] in('US','UQ'): tries=[p[0]]
    end={'IS':'.NS','IN':'.NS','IT':'.TA','TB':'.BK','TI':'.IS','SP':'.SI','SJ':'.JO','MK':'.KL','UH':'.AE','QD':'.QA','IJ':'.JK','SE':'.SW','CT':'.TO','CN':'.TO','GA':'.AT','CP':'.PR','HB':'.BD','PL':'.LS','BB':'.BR','AV':'.VI','LN':'.L','FH':'.HE','DC':'.CO','NO':'.OL','SS':'.ST'}
    if len(p)==2 and p[1] in end: tries.append(p[0].replace('/','-').rstrip('-')+end[p[1]]+'')
    if len(p)==2 and p[1]=='CN': tries.append(p[0]+'.V')
    q=re.sub(r'\(.*?\)','',name); q=re.sub(r'\b(CLASS [A-Z]|CL [A-Z]|SHS?|ORDINARY SHARES?|COMMON STOCK|USD.*|NPV.*|-?A)\b','',q,flags=re.I).strip()
    try:
        r=yf.Search(q[:40],max_results=4,news_count=0).quotes; tries+=[x['symbol'] for x in r if x.get('quoteType')=='EQUITY'][:2]
    except Exception as e: pass
    for i,s in enumerate(tries):
        d=info(s)
        if d.get('longBusinessSummary') or d.get('industry'):
            out[id]={'y':s,'n':d.get('longName') or d.get('shortName'),'i':d.get('industry'),'sec':d.get('sector'),'d':d.get('longBusinessSummary'),'c':d.get('country'),'cap':d.get('marketCap'),'second':1}; break
        time.sleep(.3)
    time.sleep(.5+random.random()*.4)
print('after',len(out)); json.dump(out,open('profiles/all.json','w'))
