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
t0=trends.WARM+5; print(days[t0],days[-1],'SPY',f"{spy[-2]/spy[t0-1]-1:.0%}")
def show(k,L,*z):
    K=build(L); a,b,c,e=run(K,*z); h=len(e)//2; print(f"{k:34} trends {len(K)} median {np.median([len(x['main']) for x in K]):.0f}  made {a:+.0%} worst dip {b:.0%} sells {c} halves {e[h]-1:+.0%} {e[-1]/e[h]-1:+.0%}",flush=True); return a
for z in ((6,2),(12,4),(24,8),(24,4)):
    print(z); show('broad 130',old,*z); show('niche 315',new,*z)
def noai(L,ref): return {i:x for i,x in L.items() if new[i][0] not in AI}
show('broad, AI side removed',noai(old,0)); show('niche, AI side removed',noai(new,0))
def shuffled(seed,base=None):       # the broad trends cut at random into pieces the size of the niche ones
    rnd=random.Random(seed); G=collections.defaultdict(list); out={}
    for i in old: G[old[i]].append(i)
    for x,v in G.items():
        sizes=list(collections.Counter(new[i] for i in v).items()); v=v[:]; rnd.shuffle(v); k=0
        for y,c in sizes:
            for i in v[k:k+c]: out[i]=(new[i][0] if False else y[0], x[1]+'|'+y[1])
            k+=c
    return out
r=[show(f'broad cut at random {s}',shuffled(s)) for s in range(12)]; print('random avg',np.mean(r))

print('after a buy signal: average gain over SPY in the next 63 days, share that beat it, count of trend-weeks')
for k,L in (('broad',old),('niche',new)):
    K=build(L); R=trends.topic_returns(K,px,n); sc,fits,_=trends.score(R,rs); C=np.cumsum(np.log1p(R),0)-np.cumsum(np.log1p(rs))[:,None]
    for lab,keep in (('all',lambda a:True),('AI side',lambda a:a in AI),('rest',lambda a:a not in AI)):
        x=[];
        for t in range(t0,n-64,5):
            for j in np.where((sc[t]>=.6)&(fits[t]>0))[0]:
                if keep(K[j]['area'] if k=='niche' else ({'x':1} and K[j]['area'])): x.append(np.exp(C[t+1+63,j]-C[t+1,j])-1)
        x=np.array(x); print(k,lab,f"{x.mean():+.1%} {np.median(x):+.1%} {(x>0).mean():.0%}",len(x))
