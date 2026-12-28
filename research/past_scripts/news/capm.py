import warnings; warnings.filterwarnings('ignore')
from sim import *; import sim as Q
st=list(range(START0,START0+190,10)); C={'cap30':cap(.3),'cap50':cap(.5),'none':None,'trail15':trail(.15),'trail20':trail(.2)}
def many(tag,sc_=None,buy=None,**k): print(f'{tag:34s}',{c:round(np.mean([sim(r,s,score=sc_,buy_ok=buy,**k)['ret'] for s in st])*100) for c,r in C.items()})
many('100 topics'); [many(f'{n} spots',spots=n) for n in(6,8,16,20)]
r=sim(None,START0); w=sorted([(x[3],x[0],x[1],x[2]) for x in r['tr']]+[(g_,n,b_,'still held') for n,b_,g_ in r['open']],reverse=True); print('no cap winners',[(round(a*100),n,b_,s) for a,n,b_,s in w[:8]]); print('no cap losers',[(round(a*100),n) for a,n,b_,s in w[-5:]])
top=[]; 
for a,n,b_,s in w:
    if n not in top: top.append(n)
for k in(1,2,3,5): bad={names.index(n) for n in top[:k]}; many(f'without {", ".join(top[:k])}'[:60],buy=lambda i,j:j not in bad)
hw={j for j in range(100) if AREA[j] in('Chips','Optics and parts','Data centers')}; many('no AI hardware at all',buy=lambda i,j:j not in hw)
# per trade: after +30 is hit, what next
rows=[]
for s in st[:1]:
    r=sim(cap(.3),s)
    for n,b_,e,g_,spg,why,dy,pk in r['tr']:
        if why=='cap':
            j=names.index(n); i=days.index(e); P=np.cumprod(1+ret[:ready+1,j]); rows.append((n,e)+tuple((P[i+h]/P[i]-SPY[i+h]/SPY[i])*100 if i+h<=ready else np.nan for h in(21,63,126)))
q=pd.DataFrame(rows,columns='t sold d21 d63 d126'.split()); print('after the +30% sales: n',len(q),q[['d21','d63','d126']].mean().round(1).to_dict(),'beat SPY',(q[['d21','d63','d126']]>0).sum().to_dict(),'of',q[['d21','d63','d126']].notna().sum().to_dict())
import random; rng=np.random.default_rng(0); d=[]
for _ in range(120):
    keep=set(rng.choice(100,70,replace=False)); b_=lambda i,j:j in keep; s=int(rng.choice(st)); d.append((sim(cap(.3),s,buy_ok=b_)['ret'],sim(None,s,buy_ok=b_)['ret']))
d=np.array(d); print('random 70 of the 100 topics, random start: cap30 avg %.0f no cap avg %.0f, no cap better %.0f%% of the time'%(d[:,0].mean()*100,d[:,1].mean()*100,(d[:,1]>d[:,0]).mean()*100))
