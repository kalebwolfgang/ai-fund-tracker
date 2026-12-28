from score import *
import random
AI={'Chips','Data centers','Optics and parts','Software and AI','Robots and transport','Cybersecurity','Quantum'}
def build(lab):       # {index:(area,trend)} -> K
    T=collections.defaultdict(list)
    for i,x in lab.items(): T[x].append(i)
    out=[]
    for (a,t),v in T.items():
        if t=='Other': continue
        m=[]
        for i in v:
            u=ussym(i)
            if u in px and u not in DUP and np.isfinite(px[u][-130:]).sum()>=100 and u not in m: m.append(u)
        if len(m)>=3: out.append({'area':a,'topic':t,'main':m})
    return out
spy=np.cumprod(1+rs)
def run(K,N=12,CAP=4):
    R=trends.topic_returns(K,px,n); sc,fits,ld=trends.score(R,rs); own={}; wait={}; val=1.; spots=12; cash=np.ones(N)/N; slot=[None]*N; eq=[1.]; 
    price=np.cumprod(1+R,0); tr=0
    for t in range(trends.WARM+5,n-1):
        for s in range(N):      # decided at t, traded at close t+1
            r=rs[t] if slot[s] is None else R[t][slot[s][0]]
            cash[s]*=1+r
        for s in range(N):
            if slot[s]:
                j,p0=slot[s]
                if sc[t-1,j]<.40 or price[t-1,j]/p0>1.3: cash[s]*=1-.003; slot[s]=None; wait[j]=t; tr+=1
        held={x[0] for x in slot if x}; area=collections.Counter(K[j]['area'] for j in held)
        for j in sorted(np.where((sc[t-1]>=.6)&(fits[t-1]>0))[0],key=lambda j:(-round(sc[t-1,j],4),-ld[t-1,j])):
            if None not in slot: break
            if j in held or area[K[j]['area']]>=CAP or t-wait.get(j,-99)<5: continue
            s=slot.index(None); slot[s]=(j,price[t,j]); held.add(j); area[K[j]['area']]+=1
        eq.append(cash.sum())
    e=np.array(eq); return e[-1]-1,(e/np.maximum.accumulate(e)-1).min(),tr,e
new=dict(F); old={i:(S[i]['area'],S[i]['trend']) for i in F}
t0=trends.WARM+5
K=build(new); R=trends.topic_returns(K,px,n); sc,fits,ld=trends.score(R,rs); m=len(K)
A=np.array([k['area'] for k in K]); C=np.cumsum(np.log1p(R),0)-np.cumsum(np.log1p(rs))[:,None]
# family strength, leaving the trend itself out: share of the other trends in its area ahead of SPY over 3 months
q=np.full_like(C,np.nan); q[63:]=C[63:]-C[:-63]
up=(q>0).astype(float); fam=np.full_like(C,np.nan); fl=np.full_like(C,np.nan); size={}
for a in set(A):
    J=np.where(A==a)[0]; size[a]=len(J)
    if len(J)<3: continue
    s=up[:,J].sum(1,keepdims=True); fam[:,J]=(s-up[:,J])/(len(J)-1); z=q[:,J]; fl[:,J]=(z.sum(1,keepdims=True)-z)/(len(J)-1)
# inside the trend: share of its own stocks ahead of SPY over 3 months
def arr(u):
    a=px[u].copy(); idx=np.where(np.isfinite(a),np.arange(n),0); np.maximum.accumulate(idx,out=idx); return a[idx]
ls=np.log(spy); inn=np.full_like(C,np.nan)
for j,k in enumerate(K):
    X=np.array([np.log(arr(u)) for u in k['main']]).T; d=np.full_like(X,np.nan); d[63:]=X[63:]-X[:-63]-(ls[63:]-ls[:-63])[:,None]
    inn[:,j]=np.nanmean(np.where(np.isfinite(d),d>0,np.nan),1)
buy=(sc>=.6)&(fits>0)
def after(name,mask,side=None,h=63):
    x=[];w=[]
    for t in range(t0,n-h-1,5):
        z=[np.exp(C[t+1+h,j]-C[t+1,j])-1 for j in np.where(buy[t]&mask[t])[0] if side is None or (A[j] in AI)==side]
        x+=z; w.append(np.mean(z) if z else np.nan)
    x=np.array(x); hf=len(w)//2
    return f"{x.mean():+5.1%} median {np.median(x):+5.1%} beat {(x>0).mean():.0%} n={len(x)} halves {np.nanmean(w[:hf]):+.1%} {np.nanmean(w[hf:]):+.1%}"
al=np.ones_like(buy)
tests=[('any niche signal',al),('family >=50% up',fam>=.5),('family >=60% up',fam>=.6),('family >=75% up',fam>=.75),('family <50% up (loner)',fam<.5),('family <25% up',fam<.25),
 ('own stocks >=60% up',inn>=.6),('own stocks >=75% up',inn>=.75),('own stocks <50%',inn<.5),('family>=60 & own>=60',(fam>=.6)&(inn>=.6)),('family>=60 or own>=75',(fam>=.6)|(inn>=.75))]
for sd,nm_ in ((None,'ALL'),(True,'AI SIDE'),(False,'REST')):
    print(nm_)
    for k,mk in tests: print(f"  {k:26}",after(k,mk,sd))
def acct(mask,N=12,CAP=4,stay=None):
    cash=np.ones(N)/N; slot=[None]*N; wait={}; eq=[1.]; price=np.cumprod(1+R,0); ntr=0
    for t in range(t0,n-1):
        for s in range(N): cash[s]*=1+(rs[t] if slot[s] is None else R[t][slot[s][0]])
        for s in range(N):
            if slot[s]:
                j,p0=slot[s]
                if sc[t-1,j]<.40 or price[t-1,j]/p0>1.3 or (stay is not None and not stay[t-1,j]): cash[s]*=1-.003; slot[s]=None; wait[j]=t; ntr+=1
        held={x[0] for x in slot if x}; area=collections.Counter(A[j] for j in held)
        for j in sorted(np.where(buy[t-1]&mask[t-1])[0],key=lambda j:(-round(sc[t-1,j],4),-ld[t-1,j])):
            if None not in slot: break
            if j in held or area[A[j]]>=CAP or t-wait.get(j,-99)<5: continue
            s=slot.index(None); slot[s]=(j,price[t,j]); held.add(j); area[A[j]]+=1
        eq.append(cash.sum())
    e=np.array(eq); h=len(e)//2; return f"{e[-1]-1:+.0%} dip {(e/np.maximum.accumulate(e)-1).min():.0%} halves {e[h]-1:+.0%} {e[-1]/e[h]-1:+.0%} trades {ntr}"
print('ACCOUNT')
for k,mk in tests: print(f"  {k:26}",'| 6:',acct(mk,6,2),'| 12:',acct(mk),'| 24:',acct(mk,24,8))
print('  12, family>=60, 8 per area',acct(fam>=.6,12,8)); print('  12, any, 8 per area',acct(al,12,8))
print('NOW by area: share of trends ahead of SPY over 3 months')
for a in sorted(size,key=lambda a:-up[-1,A==a].mean()): 
    J=np.where(A==a)[0]; print(f"  {a:26} {int(up[-1,J].sum())}/{len(J)} buy {int(buy[-1,J].sum())} avg lead {np.expm1(q[-1,J].mean()):+.0%}")
J=np.where(A=='Cybersecurity')[0]; print([(K[j]['topic'],f"{np.expm1(q[-1,j]):+.0%}",f"{sc[-1,j]:.0%}") for j in J])
print('loners now',[(K[j]['topic'],A[j],f"{fam[-1,j]:.0%}",f"own {inn[-1,j]:.0%}",f"{np.expm1(q[-1,j]):+.0%}") for j in np.where(buy[-1]&(fam[-1]<.34))[0]])
print('=====')
for th in (.25,.34,.5):
    mk=~(fam<th); print(th,after('',mk),'| 6',acct(mk,6,2),'| 12',acct(mk),'| 24',acct(mk,24,8))
L=[(t,j) for t in range(t0,n-64,5) for j in np.where(buy[t]&(fam[t]<.25))[0]]; print('distinct loners',len({j for t,j in L}))
by=collections.defaultdict(list)
for t,j in L: by[j].append(np.exp(C[t+64,j]-C[t+1,j])-1)
v=np.array([np.mean(x) for x in by.values()]); print('per trend mean',v.mean(),(v>0).mean(),len(v))
H=[(t,j) for t in range(t0,n-64,5) for j in np.where(buy[t]&(fam[t]>=.6))[0]]; by=collections.defaultdict(list)
for t,j in H: by[j].append(np.exp(C[t+64,j]-C[t+1,j])-1)
v=np.array([np.mean(x) for x in by.values()]); print('per trend mean backed',v.mean(),(v>0).mean(),len(v))
print(size)
