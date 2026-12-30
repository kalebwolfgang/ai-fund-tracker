import numpy as np,pickle,sys
from multiprocessing import Pool
B='/tmp/boom/'
PR,use,R,PX,TEC,a0,N,SPY,DATES,YEAR,SYM=pickle.load(open(B+'pr.pkl','rb')); day=lambda d:int(np.searchsorted(DATES,d))
def grade(p, a):
    """What the bar needs, against SPY."""
    s = np.r_[1, np.cumprod(1 + SPY[a + 1:a + len(p)])]
    yr = YEAR[a:a + len(p)]
    y = {}
    for g in sorted(set(yr)):
        i = np.where(yr == g)[0]
        lo = max(i[0] - 1, 0)
        y[g] = ((p[i[-1]] / p[lo]) - (s[i[-1]] / s[lo])) * 100
    an = lambda lo, hi: np.nan if hi <= lo else ((p[hi] / p[lo]) ** (252 / (hi - lo)) - (s[hi] / s[lo]) ** (252 / (hi - lo))) * 100
    d = np.diff(np.log(p)) - np.diff(np.log(s))
    q = np.add.reduceat(d[:len(d) // 63 * 63], np.arange(0, len(d) // 63 * 63, 63))
    m = min(max(day("2019-12-31") - a, 1), len(p) - 1)
    r12 = np.array([d[i:i + 252].sum() for i in range(0, len(d) - 252, 21)])
    return dict(old=an(0, m), new=an(m, len(p) - 1), all=an(0, len(p) - 1), won=sum(v > 0 for v in y.values()), years=len(y), score=q.mean() * 4 / (q.std() * 2) * (len(d) / 252) ** .5, worst12=r12.min() * 100, drop=(p / np.maximum.accumulate(p) - 1).min() * 100, by=y)


def grade2(p,a):
    g=grade(p,a); s=np.r_[1,np.cumprod(1+SPY[a+1:a+len(p)])]; m=day('2018-12-31')-a; an=lambda lo,hi:((p[hi]/p[lo])**(252/(hi-lo))-(s[hi]/s[lo])**(252/(hi-lo)))*100
    g['old']=an(0,m); g['new']=an(m,len(p)-1); return g
def acct(PR,mode,tech,n,off,seed=None,end=N-1,rec=None):
    w={};idle=1.;eq=[1.];pend=None; rng=np.random.default_rng(seed); st=a0+off
    for t in range(st,end):
        if pend is not None:
            tot=idle+sum(w.values()); new=pend; z={j:tot/n for j in new if PX[t,j]}; tr=sum(abs(z.get(j,0)-w.get(j,0)) for j in set(z)|set(w)); w=z; idle=tot-sum(z.values())-.0015*tr; pend=None
        if (t-st)%21==0 and t in PR:
            js,s,k,hot,nb=PR[t]; 
            if seed is not None: k=hot[nb[rng.permutation(len(js))]].sum(1)
            q=s.copy(); 
            if tech: q=np.where(TEC[js],q,np.nan)
            o=np.argsort(-np.nan_to_num(q,nan=-9))[:np.isfinite(q).sum()]
            f=(k>=3) if mode=='trend' else (k<3) if mode=='loner' else np.ones(len(js),bool)
            o=[i for i in o if f[i] or (mode!='none' and False)]
            top=[int(js[i]) for i in o[:3*n]]; stay=[j for j in top if j in w][:n]; pend=(stay+[j for j in top if j not in stay])[:n]
            if rec is not None: rec.append((t,pend))
        g=0
        for j in list(w):
            w[j]*=1+R[t+1,j]
            if not PX[t+1,j]: idle+=w.pop(j)
        idle*=1+SPY[t+1]; eq.append(idle+sum(w.values()))
    return np.array(eq)
def go(a):
    m,tc,n,seed=a; e=[acct(PR,m,tc,n,o,seed) for o in range(0,21,3)]; k=min(map(len,e)); p=np.mean([x[len(x)-k:]/x[len(x)-k] for x in e],0); g=grade2(p,N-k); return (m,tc,n,seed,*[round(float(g[z]),2) for z in('old','new','all','won','score','worst12','drop')],' '.join(f"{y%100}:{v:+.0f}" for y,v in g['by'].items()))

if __name__=='__main__':
    J=[(m,tc,n,None) for tc in(False,True) for n in(30,20,10) for m in('none','trend','loner')]
    with Pool(2) as p:
        for r in p.imap(go,J): print(*r,flush=True)
        L=p.map(go,[('trend',tc,30,s) for tc in(False,True) for s in range(40)])
    for tc in(False,True):
        x=np.array([l[4:9] for l in L if l[1]==tc],float); print('luck, neighbors of another stock',tc,'old/new/all/won/score mean',x.mean(0).round(2),'95%',np.percentile(x,95,0).round(2))
