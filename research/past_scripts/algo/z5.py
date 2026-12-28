import sys; sys.path.insert(0,'/home/claude/news')
from sim import *
from old import feats
import pandas as pd
f0=feats(ret[:ready+1],sr[:ready+1]); sw=np.nan_to_num(f0['swing']); vr=pd.DataFrame(f0['vol']).rank(axis=1,pct=True).fillna(.5).values
S2=np.where(sc>=.6-1e-9,np.maximum(sc,.6)+.25*(sw>1.5),sc); nc=lambda i,j:vr[i,j]>=.3
print(days[START0],days[ready],'share swing>1.5',(sw[START0:]>1.5).mean().round(2))
for lab,d0 in(('since Jul 2025',START0),('2026 only',days.index('2025-12-31'))):
    st=range(d0,d0+(60 if lab[0]=='s' else 20),2)
    for k,o in {'100-point score':{},'challenger':dict(score=S2,buy_ok=nc),'just swing first':dict(score=S2),'just skip calm':dict(buy_ok=nc)}.items():
        a=[sim(cap(.3),x,**o) for x in st]; print(lab,f'{k:18s}','%.0f%% (range %.0f to %.0f) drop %.0f trades %.0f'%(np.mean([x['ret'] for x in a])*100,min(x['ret'] for x in a)*100,max(x['ret'] for x in a)*100,np.mean([x['dd'] for x in a])*100,np.mean([len(x['tr']) for x in a])),'SPY %.0f'%(np.mean([x['spy'] for x in a])*100))
i=ready; fitn=[j for j in range(len(names)) if f[i,j] and sc[i,j]>=.6]; o1=sorted(fitn,key=lambda j:(-sc[i,j],-l[i,j])); o2=sorted([j for j in fitn if nc(i,j)],key=lambda j:(-S2[i,j],-l[i,j])); 
def pick(o):
    c={};r=[]
    for j in o:
        if len(r)<12 and c.get(AREA[j],0)<4: r.append(names[j]); c[AREA[j]]=c.get(AREA[j],0)+1
    return r
a,b2=pick(o1),pick(o2); print('today score',a,'\ntoday challenger',b2,'\nsame',len(set(a)&set(b2)),'only new',[x for x in b2 if x not in a])
