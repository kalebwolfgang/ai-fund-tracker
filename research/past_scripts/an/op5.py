import os,sys; os.chdir('/home/claude/long'); sys.path.insert(0,'.')
src=open('v1.py').read(); src=src[:src.index("beds={")]; exec(src)
import pandas as pd,numpy as np
B0,spy0,core=pd.read_pickle('/tmp/opt.pkl'); b=B0.pct_change().fillna(0); 
TT,_=pd.read_pickle('KB_T.pkl')[:2]
K2=K.copy(); b.index=[int(d.replace('-','')) for d in b.index]; K2['OPTICS STOCKS']=b.reindex(K2.index).fillna(0)
nw=TT[['ANET']].pct_change(fill_method=None).mean(axis=1); 
c,x,R,z,L,xs=defs(K2,km,0)
hist={}
for o in range(5):
    B=Bed(K2,km,c,x,R,z,[(20250701,20991231)],start=126,off=o); V=held(B,L,xs,[]); i=list(K2.columns).index('OPTICS STOCKS')
    for d,v in zip(B.d,V): hist[int(d)]=(round(float(v[i]),2),int((v>v[i]).sum())+1)
h=pd.Series(hist).sort_index(); print('optics vote (share, rank of 17) every ~3 weeks'); print({k:h[k] for k in list(h.index)[::14]}); print('latest',h.tail(5).to_dict()); print('first >=.4',next(k for k in h.index if h[k][0]>=.4),'last day >=.4',[k for k in h.index if h[k][0]>=.4][-1],'first <.2 after',next((k for k in h.index if k>20260601 and h[k][0]<.2),None))
print('latest all',B.d[-1],{K2.columns[i]:round(float(V[-1][i]),2) for i in np.argsort(-V[-1])[:8]})
