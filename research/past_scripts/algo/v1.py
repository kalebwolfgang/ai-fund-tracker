from k13 import *
import pickle
Z=pickle.load(open('/home/claude/news/agg.pkl','rb')); outs=Z['outs']; days=Z['days']; canon=Z['canon']; ei={e:i for i,e in enumerate(Z['ents'])}; ok=pickle.load(open('match.pkl','rb')); si={s:i for i,s in enumerate(q_[1])}; S_=nms and SS; best={}
for k,v in ok.items():
    if v in si: best.setdefault(v,[]).append(k)
S_=[S_[i] for i in range(len(S_))]; e2=np.full(len(ei),-1)
for j,s in enumerate(S_):
    for k in best.get(s,()):
        if 'K:'+k in canon: e2[ei[canon['K:'+k]]]=j
nd=np.load('nd.npy'); cd=np.searchsorted(pd.DatetimeIndex(cal).values,days.values,side='left'); live=[i for i,o in enumerate(outs) if o not in('fool.com','seekingalpha.com','finance.yahoo.com','benzinga.com','zacks.com','nasdaq.com','thestreet.com','investopedia.com','qz.com','bloomberg.com','ft.com','nytimes.com','wsj.com','reuters.com','economist.com','washingtonpost.com','barrons.com','marketwatch.com','apnews.com','axios.com')]; print('live outlets',[outs[i] for i in live])
def drops(sel=None):
    q=e2[nd[:,1]]; tt=cd[nd[:,0]]; g=(q>=0)&(tt<n); g&=np.isin(nd[:,2],sel) if sel is not None else True; D=np.zeros(U.shape,np.float32); np.add.at(D,(tt[g],q[g]),nd[g,4]); return pd.DataFrame(D).rolling(21,min_periods=14).sum().values
r_=lambda x:np.nan_to_num(pd.DataFrame(np.where(U,x,np.nan)).rank(axis=1,pct=True).values-.5)
dA,dL=drops(),drops(live); print('same as before?',np.nanmax(np.abs(r_(dA)[500:]-NEW[500:])), 'any drops share', [(cal[t][:7],round(float((dL[t][U[t]]>0).mean()),2)) for t in range(560,n,250)])
V=[dict(N=N,cap=c,step=s,keep=k) for N in(10,20,30) for c in(3,4) for s in(21,42) for k in(.7,.85)]; A,Zz=T1[0],T3[1]
def b24(key,T,starts=(0,10)): return np.mean([np.mean([port3(key,*T,off=s,**v)[0] for s in starts],0) for v in V],0)
many=fa>=0; print('spread of ties: fact zero?',np.mean(fa[n-1][U[n-1]]>=0))
for nm,x in(('test news (all outlets)',NEW),('only outlets the tracker reads',r_(dL)),('no news',0*NEW)):
    QQQ_['x']=rk(no(SIG+x/2,~many)); clus.cache_clear(); L=[]
    for T in(T1,T2,T3,(A,Zz)): s=st(b24('x',T),*T); L.append(f"{s[0]-s[1]:+.1f}/yr dd {s[3]:.0f}")
    print(f"{nm:34}",' | '.join(L),flush=True)
