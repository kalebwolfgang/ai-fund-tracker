import sys,os; sys.path[:0]=['/home/claude/long']; from y26 import *
import csv,lzma,collections
from scipy.cluster.hierarchy import linkage,fcluster
tk={r['k']:r['ticker'] for r in csv.DictReader(lzma.open('data/sec_funds/stocks.csv.xz','rt')) if r['ticker']}
M=pd.read_csv('data/sec_funds/moves.csv.xz',dtype={'k':str}); M=M[M.mon>='2024-10']; M['t']=M.k.map(tk)
print(M.kind.unique(), 'latest',M.mon.max())
def owned(mon,kinds,least):
    """tickers held in reports made public in the 3 months up to `mon` (each fund reports once a quarter)"""
    ms=[str(pd.Period(mon,'M')-i) for i in range(3)]; z=M[M.mon.isin(ms)&M.kind.isin(kinds)].groupby('k').holders.sum(); z=z[z>=least]; return {k:tk.get(k) for k in z.index}
allst={r['symbol'] for r in csv.DictReader(open('data/market/stocks/2026-12.csv')) if '.' not in r['symbol']}
H=T.levels(allst); g=T.grid(H,days); F={s:T._filled(a) for s,a in g.items()}; RT={s:np.nan_to_num(np.r_[0,np.clip(F[s][1:]/F[s][:-1]-1,-.5,1)]) for s in F}
for mon in('2025-06','2025-12'):
    for l in(1,3,5):
        o=owned(mon,['topic'],l); have=[v for v in o.values() if v in g]; print(mon,'theme funds holders>=',l,'stocks',len(o),'with daily prices today',len(have),'%.0f%%'%(100*len(have)/len(o)))
main=[t['main'] for t in tops]; allmain={s for m in main for s in m}
o=owned('2025-12',['topic'],1); s_=set(o.values()); print('our main stocks owned by a theme fund by Dec 2025: %d of %d priced'%(len([s for s in allmain if s in s_ and s in g]),len([s for s in allmain if s in g])))
def play(tt_at,ret,start,end=ready):
    s2,f2,l2=T.score(ret[:end+1],sr[:end+1]); rows=[]
    for i in range(start-1,end+1): d=days[i]; rows+=[{"date":d,"known_at":d+'T23:30:00Z',"action":a,"topic":n,"reason":w,"score":0,"stocks":" ".join(k)} for a,n,w,s,k in T.decide(d,days,tt_at(d),s2,f2,l2,rows,g,b["SPY"])]
    p=T.replay(rows,days,g,b["SPY"],days[end])[2]; v=np.array([x[1] for x in p]); return v[-1]/v[0]*100-100,(v/np.maximum.accumulate(v)-1).min()*100,(np.prod(1+ret[start+1:end+1].mean(1))-1)*100
def masked(groups,since):
    """groups: name -> stocks; since: stock -> first day index it counts"""
    out=np.zeros((len(days),len(groups)))
    for j,(n,m) in enumerate(groups):
        A=np.array([np.where(np.arange(len(days))>=since[s],RT[s],np.nan) for s in m]); A=np.where(np.isnan([g[s] for s in m]),np.nan,A); k=(~np.isnan(A)).sum(0); out[:,j]=np.where(k>0,np.nansum(A,0)/np.maximum(k,1),0)
    return out
def first_owned(kinds,least,months):
    f={}
    for m in months:
        d=next((i for i,x in enumerate(days) if x>=str(pd.Period(m,'M')+1)+'-01'),None)     # usable the month after the reports were public
        if d is None: continue
        for v in owned(m,kinds,least).values():
            if v in g: f.setdefault(v,d)
    return f
def ours(start,kinds=['topic'],least=1):
    months=[str(x) for x in pd.period_range('2024-12','2026-11',freq='M')]; f=first_owned(kinds,least,months); si=days.index(start)
    base={s:(0 if f[s]<=si else f[s]) for s in f}; gr=[(t['topic'],[s for s in t['main'] if s in base]) for t in tops]; keep=[i for i,x in enumerate(gr) if any(base[s]<=si for s in x[1])]; gr=[gr[i] for i in keep]
    ret_=masked(gr,base); T0=[tops[i] for i in keep]
    at=lambda d:[dict(t,main=[s for s in m if base[s]<=days.index(d)]) for t,(n,m) in zip(T0,gr)]
    return (len(gr),)+play(at,ret_,si)
def blind(start,ng,kinds,least,grow=True):
    months=[str(x) for x in pd.period_range('2024-12','2026-11',freq='M')]; f=first_owned(kinds,least,months); si=days.index(start)
    ok=[s for s in f if f[s]<=si and np.isfinite(g[s][1:si]).sum()>=min(200,si*.8)]
    ex=lambda s,a,z:(lambda x:(x-x.mean())/(x.std()+1e-9))(RT[s][a:z]-sr[a:z])
    Z=np.array([ex(s,1,si) for s in ok]); lk=linkage(Z,'ward'); lab=fcluster(lk,ng,'maxclust'); sup=fcluster(lk,10,'maxclust'); G=[]
    for k in range(1,lab.max()+1):
        ix=np.where(lab==k)[0]
        if len(ix)>=3: G.append([f'g{k}',str(sup[ix[0]]),[ok[i] for i in ix]])
    since={s:0 for x in G for s in x[2]}; added=0
    if grow:            # a stock the funds start owning later joins the group it moves most like, from that day on
        for s,d in sorted(f.items(),key=lambda x:x[1]):
            a=max(si,d); 
            if s in since or a>=ready: continue
            first=int(np.argmax(np.isfinite(g[s]))); st=max(first+1,a-120)
            if a-st<40: 
                a=st+40
                if a>=ready: continue
            x=ex(s,st,a); c=[np.mean([np.mean(x*ex(q,st,a)) for q in m[2][:12]]) for m in G]; j=int(np.argmax(c)); G[j][2].append(s); since[s]=a; added+=1
    ret_=masked([(n,m) for n,_,m in G],since); at=lambda d:[dict(topic=n,area=a,main=[s for s in m if since[s]<=days.index(d)]) for n,a,m in G]
    return (len(ok),len(G),added)+play(at,ret_,si)
if __name__=='__main__':
    for st in('2026-01-02','2025-07-15'):
        i=days.index(st); print(st,'SPY %.1f QQQ %.1f'%tuple((b[s][ready]/b[s][i]-1)*100 for s in('SPY','QQQ')))
        for l in(1,3): print(' our topics, only stocks theme funds owned by then, holders>=',l,np.round(ours(st,least=l),1))
        for k,l in((['topic'],1),(['topic'],3),(['topic','active','index'],1),(['active'],3)):
            z=[blind(st,ng,k,l) for ng in(60,80,100,130,160)]; print(' blind',k,l,'plan',[round(x[3]) for x in z],'avg %.1f drop %.0f'%(np.mean([x[3] for x in z]),np.mean([x[4] for x in z])),'all groups equally %.1f'%np.mean([x[5] for x in z]),'stocks',z[0][0],'added later',z[0][2],flush=True)
