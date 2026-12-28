import sys; sys.path[:0]=['/home/claude/news']; from sim import *; import pandas as pd,glob,pickle,datetime as dtm
import base as Bz
from base import spike,ND,S,outs,trends as TN
dd0=pd.date_range('2018-01-01','2026-12-25'); pos={d.strftime('%Y-%m-%d'):i for i,d in enumerate(dd0)}
CLS=['n','hype','doubt','bad','shortage','pitch']
def load():
    try: return np.load('/home/claude/news/W.npy',mmap_mode='r')
    except Exception: pass
    A=np.zeros((len(CLS),len(dd0),130,len(outs)),np.float32); ti={t:i for i,t in enumerate(TN)}; oi={o:i for i,o in enumerate(outs)}
    assert glob.glob('/home/claude/news/w_*.pkl')
    for f_ in sorted(glob.glob('/home/claude/news/w_*.pkl')):
        for (d,k,c,o),v in pickle.load(open(f_,'rb')).items():
            if k in ti:
                q=pos.get(f'{d[:4]}-{d[4:6]}-{d[6:]}'); 
                if q is not None: A[CLS.index(c),q,ti[k],oi[o]]+=v
    np.save('/home/claude/news/W.npy',A); return A
W=load(); ix=[pos[d] for d in days]; order=[TN.index(n) for n in names]
# what was known at the close of day d: stories through that day
def sig(cls,w,b=252,sel='all',k=3.):
    r,a,e=spike(np.asarray(W[CLS.index(cls)]),ND,w,b,k=k,sel=S[sel]); return tuple(x[ix][:,order] for x in(r,a,e))
def share(cls,w,sel='all',k=5.):
    n=np.asarray(W[0])[:,:,S[sel]].sum(2); c=np.asarray(W[CLS.index(cls)])[:,:,S[sel]].sum(2); base=c.sum(0)/n.sum(0); r=lambda x:pd.DataFrame(x).rolling(w,min_periods=1).sum().values
    return ((r(c)+k*base)/(r(n)+k))[ix][:,order]
