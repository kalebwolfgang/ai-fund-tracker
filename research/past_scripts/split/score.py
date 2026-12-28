import sys; sys.path.insert(0,'/home/claude/split')
from moves3 import *
from prices import PX,SUF,days
import numpy as np,pickle
sys.path.insert(0,'/home/claude/ai-fund-tracker')
import os; os.chdir('/home/claude/ai-fund-tracker')
from collector import trends
K0,_,px0,rs,*_=pickle.load(open('/tmp/now.pkl','rb')); n=len(days)
F=final3(); T=groups(F)
px={}; 
for i,a in PX.items():
    u=ussym(i)
    if not u or SUF[i]!='US' or (len(u)==5 and u[-1] in 'FY' and u not in('LVMUY','PRNDY','LSEGY','ADYEY','LKNCY')): continue
    raw=a.copy(); f=np.isfinite(a)
    px[u]=raw
def raww(i): return px.get(ussym(i))
DUP={'GOOG','FOX','NWS','FWONA','LLYVA','HEI/A','BELFA','BF/A','SQM/B','2602335D','UHAL/B'}
M=[]
for (a,t),v in T.items():
    m=[]
    for i in v:
        u=ussym(i)
        if u in px and u not in DUP and np.isfinite(px[u][-130:]).sum()>=100 and u not in m: m.append(u)
    M.append({'area':a,'topic':t,'main':m,'n':len(v)})
K=[x for x in M if len(x['main'])>=3]; few=[(x['topic'],len(x['main'])) for x in M if len(x['main'])<3]
R=trends.topic_returns(K,px,n); sc,fits,lead=trends.score(R,rs)
def L(k): return np.exp(np.log1p(R[-k:]).sum(0)-np.log1p(rs[-k:]).sum())-1
if __name__=='__main__':
    print(len(K),'scored;',len(few),'not:',few)
    pickle.dump((K,M,R,sc,fits,lead,L(21),L(63),L(126)),open('/tmp/new.pkl','wb'))
    for j in np.argsort(-sc[-1])[:75]: print(f"{K[j]['topic'][:44]:44} {K[j]['area'][:12]:12} n={len(K[j]['main']):3} now {sc[-1,j]:.0%} 1mo {sc[-22,j]:.0%} 2mo {sc[-43,j]:.0%} fits {int(fits[-1,j])} 1m {L(21)[j]:+.1%} 3m {L(63)[j]:+.1%} 6m {L(126)[j]:+.1%}")
