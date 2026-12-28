import os,sys; os.chdir('/home/claude/long'); sys.path[:0]=['/home/claude/long','/home/claude/ai-fund-tracker']
from sw3 import *; from sw6 import stag,v
from collector import trends as TR
# 1. 40%+ or 60%+ with the trend lines, on the old markets (I told him 60%; the test used 40%)
def with60(B): 
    o=[]
    for (r,m,E,K,X,g,b) in B: E=E.copy(); E[2]=E[2]&E[9]; o.append((r,m,E,K,X,g,b))
    return o
for lab,e in(('40%+ (tested)',9),('60%+ and trend lines',2)):
    q=v(s=3,x=2,p=2,e=e); print(lab,{nm[:12]:round(stats(*runrule(with60(B),q)[:3])[0],1) for nm,B in BD.items() if nm!='Your 100 topics'},'yours',stag(with60(BD['Your 100 topics']),q)[:,0].mean().round(0))
# 2. the account as it will really run: $1,000 pots, no daily evening out, stocks left alone after buying
S,F,Q=pickle.load(open('/tmp/prod.pkl','rb')); X,km,V,area,use=pickle.load(open('/tmp/v100.pkl','rb')); T=pd.read_pickle('KB_T.pkl')[0]; T.index=[int(d.replace('-','')) for d in T.index]; L=T.reindex(S.index).ffill(); names=list(S.columns); idx=list(S.index); sp=(1+km.reindex(S.index).fillna(0)).cumprod().values; Lv={t:L[t].values for n in names for t in use[n]}
def acct(start,buy_at=.4,cap=4,take=.3,spots=12,cost=.0015):
    pot=[dict(n=None,v=1000.,t0=start,base=1000.,st=None) for _ in range(spots)]; cool={}; path=[]; tr=[]; todo=None
    def worth(p,t): return p['base']*(sp[t]/sp[p['t0']] if p['n'] is None else np.mean([Lv[s][t]/Lv[s][p['t0']] for s in p['st']]))
    for t in range(start-1,len(idx)):
        if todo:
            out,inn=todo
            for p in pot:
                if p['n'] in out: tr.append((p['n'],idx[p['t0']],idx[t],worth(p,t)/p['base']-1,sp[t]/sp[p['t0']]-1)); w=worth(p,t)*(1-cost); cool[p['n']]=t; p.update(n=None,base=w,t0=t)
            for g in inn:
                p=next(p for p in pot if p['n'] is None); w=worth(p,t)*(1-cost); p.update(n=g,base=w,t0=t,st=[s for s in use[g] if np.isfinite(Lv[s][t])])
        todo=None
        if t>=start: path.append(sum(worth(p,t) for p in pot))
        s=S.iloc[t]; f=F.iloc[t]; held=[p for p in pot if p['n']]; out={p['n'] for p in held if s[p['n']]<.4 or worth(p,t)/p['base']>=1+take}; keep=[p['n'] for p in held if p['n'] not in out]; cnt={}
        for g in keep: cnt[area[g]]=cnt.get(area[g],0)+1
        inn=[]
        for g in sorted(names,key=lambda g:(-round(s[g],4),-Q.iloc[t][g])):
            if len(keep)+len(inn)>=spots: break
            if s[g]>=buy_at and f[g] and g not in keep and g not in out and t-cool.get(g,-99)>=5 and cnt.get(area[g],0)<cap: inn.append(g); cnt[area[g]]=cnt.get(area[g],0)+1
        todo=(out,inn)
    p=np.array(path); return p[-1]/p[0]*100-100,(p/np.maximum.accumulate(p)-1).min()*100,(sp[-1]/sp[start]-1)*100,tr,pot
b=int((S.index<20250715).sum())
for lab,k in {'buy at 40':{},'buy at 60':dict(buy_at=.6),'no cap':dict(cap=99),'no take':dict(take=9)}.items():
    z=[acct(b+o,**k) for o in range(0,40,4)]; t=pd.DataFrame([x for q in z for x in q[3]],columns='g b s r m'.split()); print(lab,'avg %.0f worst %.0f best %.0f drop %.0f SPY %.0f'%(np.mean([x[0] for x in z]),min(x[0] for x in z),max(x[0] for x in z),np.mean([x[1] for x in z]),np.mean([x[2] for x in z])),'closed trades %d won %.0f%% beat SPY %.0f%%'%(len(t)/10,(t.r>0).mean()*100,(t.r>t.m).mean()*100))
z=acct(len(idx)-1); 
t=len(idx)-1; s=S.iloc[t]; f=F.iloc[t]; c={}; L_=[]
for g in sorted(names,key=lambda g:(-round(s[g],4),-Q.iloc[t][g])):
    if s[g]>=.4 and f[g] and c.get(area[g],0)<4 and len(L_)<12: L_.append((g,area[g],round(s[g],2),round(Q.iloc[t][g]*100))); c[area[g]]=c.get(area[g],0)+1
print('would buy'); [print(x) for x in L_]
