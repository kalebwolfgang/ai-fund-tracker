import sys,csv,json,datetime as dt,collections
sys.path.insert(0,'/home/claude/split')
from moves3 import *
import subprocess
R_='/home/claude/ai-fund-tracker/'; L=R_+'data/labels/'; sys.path.insert(0,R_)
from collector import trend_list as tl
F=final3(); new={S[i]['id']:F[i] for i in F}
HAND={'105560 KS':'Banks in Asia and developing countries','002714':'Meat, eggs and poultry','601899':'Giant mixed miners and nickel','GFI':'Gold miners and royalty companies','MT NA':'Steel makers and metal suppliers','BTI':'Tobacco and nicotine','KEP':'Utilities in Asia and Latin America','NG/ LN':'Power grid owners abroad','RYCEY':'Jet and engine makers','RIO':'Giant mixed miners and nickel','SKHY':'Memory chips','SHEL':'Oil giants','ULVR LN':'Household, personal care and vitamins'}
area={t:a for a,t in F.values()}
def rd(n): return list(csv.DictReader(open(L+n,newline='',encoding='utf-8')))
def wr(n,cols,rows):
    with open(L+n,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,cols,lineterminator='\n'); w.writeheader(); w.writerows(rows)
old=rd('trends.csv'); od={r['trend']:r for r in old}; desc=dict(l.rstrip('\n').split('|') for l in open('/home/claude/split/desc.txt'))
members=collections.defaultdict(set); before={r['id']:r['trend'] for r in rd('trend_stocks.csv')}
order=sorted(area,key=lambda t:(area[t]=='Other',area[t],t))
wr('trends.csv',['trend','area','description','added'],[dict(trend=t,area=area[t],description=desc.get(t) or od[t]['description'],added=od[t]['added'] if t in od else '2026-12-27 (the whole market split)') for t in order])
homes=rd('trend_homes.csv'); left=[]; NAMES={280:'Materion Corp',3422:'Visual China Group',1258:'Evolv Technologies',2327:'Civista Bancshares'}
real={S[i]['id']:n for i,n in NAMES.items()}
for h in homes:
    h['real_name']=real.get(h['id'],'')
    if h['trend']==tl.SKIP: continue
    t=new[h['id']][1] if h['id'] in new else next((v for k,v in HAND.items() if h['ticker']==k or h['ticker'].startswith(k+' ')),None)
    if t is None: left.append(h); continue
    if t!=h['trend']: h['date']='2026-12-27'; h['checked']=(h['checked']+'; ' if h['checked'] else '')+'split read twice, Dec 27, 2026'
    h['trend']=t; h['also']='; '.join(x for x in h['also'].split('; ') if x in area and x!=t)
print('homes',len(homes),'left',[(h['id'],h['ticker'],h['name'],h['trend']) for h in left])
have={h['id'] for h in homes}
for i in F:
    if S[i]['id'] not in have: homes.append(dict(id=S[i]['id'],ticker=S[i]['ticker'],name=S[i]['name'],trend=F[i][1],also='',date='2026-12-27',checked="split read twice, Dec 27, 2026",real_name=''))
have={h['id'] for h in homes}
print('split but no home row',[(S[i]['ticker'],S[i]['name'],F[i][1]) for i in F if S[i]['id'] not in have])
wr('trend_homes.csv',['id','ticker','name','trend','also','date','checked','real_name'],homes)
log=rd('trend_log.csv'); now=tl.current(log); stamp=dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'); hm={h['id']:h['trend'] for h in homes}; n=0; lost=[]
with open(L+'trend_log.csv','a',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,tl.COLUMNS,lineterminator='\n')
    for i,r in now.items():
        t=hm.get(i)
        if t is None: lost.append(r); continue
        if t!=r['trend']: n+=1; w.writerow(dict(date=stamp[:10],known_at=stamp,action='moved',id=i,ticker=r['ticker'],name=r['name'],trend=t,funds=r['funds'],note=f"From {r['trend']}: {tl.BULK}"))
print('moved',n,'of',len(now),'no home',[(r['ticker'],r['name'],r['trend']) for r in lost])
