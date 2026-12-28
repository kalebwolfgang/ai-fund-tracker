import pickle,pandas as pd,numpy as np
X,km,V,area,use=pickle.load(open('/tmp/v100.pkl','rb')); S=V.rolling(5,min_periods=1).mean(); d=list(S.index); X=X.reindex(km.index); P=(1+X).cumprod(); M=(1+km).cumprod(); AV=(1+X.mean(axis=1)).cumprod()
print('scores from',d[0],'to',d[-1],len(d)); ix=list(P.index); pos={x:i for i,x in enumerate(ix)}; n=len(ix)
s0=pos[d[0]]; print('SPY since start %.0f%%, average topic %.0f%%'%((M.iloc[-1]/M.iloc[s0+1]-1)*100,(P.iloc[-1]/P.iloc[s0+1]-1).mean()*100),'topics beating SPY',int((P.iloc[-1]/P.iloc[s0+1]>M.iloc[-1]/M.iloc[s0+1]).sum()))
# 1. on vs off, forward
for h in(21,63,126):
    r=[]; 
    for x in d:
        i=pos[x]+1
        if i+h>=n: break
        f=(P.iloc[i+h]/P.iloc[i]-1); s=S.loc[x]; r.append((x,f[s>=.4].mean(),f[(s<.4)&(s>=.1)].mean(),f[s<.1].mean(),f.mean(),M.iloc[i+h]/M.iloc[i]-1,((f[s>=.4])>(M.iloc[i+h]/M.iloc[i]-1)).mean(),(f[s<.1]>(M.iloc[i+h]/M.iloc[i]-1)).mean(),(f[s>=.4]>f.median()).mean()))
    r=pd.DataFrame(r,columns='d on mid off all spy winon winoff topon'.split()).set_index('d'); print(h,'days ahead: ',(r.mean()*100).round(1).to_dict()); hf=r.index<20260401; print('    on minus all: before Apr 2026 %.1f, after %.1f'%tuple((r.on-r['all'])[m].mean()*100 for m in(hf,~hf)),' on minus off %.1f'%((r.on-r.off).mean()*100))
# 2. trades
T=[]
for g in S:
    on=False
    for x in d:
        i=pos[x]; v=S.at[x,g]
        if not on and v>=.4 and i+1<n: on=True; b=i+1
        elif on and v<.2 and i+1<n: T.append((g,b,i+1,False)); on=False
    if on: T.append((g,b,n-1,True))
T=pd.DataFrame(T,columns='g b s open'.split()); T['r']=[P[g].iloc[s]/P[g].iloc[b]-1 for g,b,s in zip(T.g,T.b,T.s)]; T['m']=[M.iloc[s]/M.iloc[b]-1 for b,s in zip(T.b,T.s)]; T['a']=[AV.iloc[s]/AV.iloc[b]-1 for b,s in zip(T.b,T.s)]; T['x']=T.r-T.m; T['days']=T.s-T.b; T['first']=T.b<=s0+6; T['buy']=[ix[b] for b in T.b]; T['sell']=[ix[s] for s in T.s]
def sm(t,l): print(f'{l}: n {len(t)} beat SPY {(t.x>0).mean():.0%} made money {(t.r>0).mean():.0%} avg {t.r.mean()*100:.1f} spy {t.m.mean()*100:.1f} avgtopic {t.a.mean()*100:.1f} beat avg topic {(t.r>t.a).mean():.0%} median extra {t.x.median()*100:.1f} days {t.days.median():.0f} | win avg {t.x[t.x>0].mean()*100:.1f} loss avg {t.x[t.x<=0].mean()*100:.1f} | big wins 25+ {(t.x>.25).sum()} big losses 10- {(t.x<-.1).sum()}')
sm(T,'all'); sm(T[~T.open],'closed'); sm(T[T.open],'still open'); sm(T[~T['first']],'excluding already on at start'); 
for k in('Chips','Optics and parts','Data centers','Cybersecurity','Health','Power','Software and AI'): sm(T[T.g.map(area)==k],k)
print('no AI hardware:'); sm(T[~T.g.map(area).isin(['Chips','Optics and parts','Data centers'])],'rest')
T.to_pickle('/tmp/T100.pkl')
# 3. big trends: biggest run vs SPY in the window, caught?
B=[]
Rr=P.div(M,axis=0)
for g in P:
    q=Rr[g].values[s0:]; best=(0,0,0); lo=0
    for i in range(1,len(q)):
        if q[i]<q[lo]: lo=i
        if q[i]/q[lo]-1>best[0]: best=(q[i]/q[lo]-1,lo,i)
    if best[0]>=.30 and best[2]-best[1]>=40:
        a,b=best[1]+s0,best[2]+s0; t=T[(T.g==g)&(T.b<b)&(T.s>a)]; tot=np.log(P[g].iloc[b]/P[g].iloc[a]); got=sum(np.log(P[g].iloc[min(s,n-1)]/P[g].iloc[max(bb,a)]) for bb,s in zip(t.b,t.s)); 
        f=t[(t.b>=a)|(t.b<a)].b.min() if len(t) else None; miss=(P[g].iloc[max(f,a)]/P[g].iloc[a]-1) if f is not None else None
        # already flagged at the low?
        B.append((g,area[g],ix[a],ix[b],best[0]*100,(P[g].iloc[b]/P[g].iloc[a]-1)*100,ix[f] if f else None,miss*100 if f else None,(f-a) if f else None,got/tot*100 if f else 0,T[(T.g==g)&(T.b<b)&(T.s>a)].r.sum()*100))
B=pd.DataFrame(B,columns='g area low top xs gain firstbuy missed days share pct'.split()); print('\nBIG TRENDS (beat SPY by 30+ points low to top):',len(B),'flagged',B.firstbuy.notna().sum(),'share captured median %.0f%% '%B.share.median(),'captured half or more',(B.share>=50).sum(),'days late median',B.days.median(),'missed gain median %.0f%% of a median %.0f%% move'%(B.missed.median(),B.gain.median())); print(B.sort_values('gain',ascending=False).round(0).to_string())
# 4. precision: of turn-ons, how many became +20 pts vs SPY at best before the sale / or ever within 6 months
Tm=T[~T['first']].copy(); print('turn-ons',len(Tm),'led to 20+ pts ahead of SPY within 6 months:',sum((Rr[g].iloc[b:min(b+126,n)].max()/Rr[g].iloc[b]-1)>=.2 for g,b in zip(Tm.g,Tm.b)))
rn=[(Rr[g].iloc[b:min(b+126,n)].max()/Rr[g].iloc[b]-1)>=.2 for g in P for b in range(s0+1,n-20,15)]; print('random day base rate %.0f%%'%(np.mean(rn)*100))
# 5. portfolio: hold all that are on, equal money, else SPY; and max 5 by newest strongest
def port(k):
    w=[];out=[];held=[]
    for x in d[:-1]:
        i=pos[x]; s=S.loc[x]; held=[g for g in held if s[g]>=.2]; c=[g for g in s.sort_values(ascending=False).index if s[g]>=.4 and g not in held]; held+=c[:max(k-len(held),0)] if k else c
        r=X.iloc[i+1] if False else None; w.append((i,list(held)))
    v=1;p=[]
    for (i,h) in w:
        if i+2>=n: break
        # bought at the next close, earns the day after
        z=X.iloc[i+2]; ret=z[h].mean() if (h and not k) else (z[h].sum()/k+km.iloc[i+2]*(1-len(h)/k) if k else km.iloc[i+2]); v*=1+ret; p.append(v)
    p=np.array(p); return (v-1)*100,(p/np.maximum.accumulate(p)-1).min()*100
print('hold every on topic %.0f%% drop %.0f'%port(0),'| 5 at a time %.0f%% drop %.0f'%port(5),'| 10 at a time %.0f%% drop %.0f'%port(10)); a=X.mean(axis=1).iloc[s0+2:]; c=(1+a).cumprod(); print('average of 100 topics %.0f%% drop %.0f'%((c.iloc[-1]-1)*100,(c/c.cummax()-1).min()*100),'SPY %.0f%%'%(((1+km.iloc[s0+2:]).cumprod().iloc[-1]-1)*100))
# 6. luck: slide the scores in time against returns and relabel topics
rng=np.random.default_rng(3); h=63; I=[pos[x]+1 for x in d if pos[x]+1+h<n]; Fw=np.array([(P.iloc[i+h]/P.iloc[i]-1).values for i in I]); Fw=Fw-Fw.mean(1,keepdims=True); on=(S.values[:len(I)]>=.4); real=np.mean([Fw[t][on[t]].mean() for t in range(len(I)) if on[t].any()]); ls=[]
ar=np.array([area[g] for g in P]); 
for _ in range(1000):
    pm=rng.permutation(100); ls.append(np.mean([Fw[t][on[t][pm]].mean() for t in range(len(I)) if on[t].any()]))
print('on minus average topic, 3 months: %.1f points; as good by luck (labels shuffled) %.1f%%'%(real*100,np.mean(np.array(ls)>=real)*100))
print(T[~T['first']].sort_values('x')[['g','buy','sell','r','m','open']].round(2).iloc[[0,1,2,3,4,5,-6,-5,-4,-3,-2,-1]].to_string())
