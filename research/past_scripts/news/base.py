import pickle,numpy as np,pandas as pd,os
Z=pickle.load(open('/home/claude/news/agg.pkl','rb')); outs=Z['outs']; days=Z['days']; trends=Z['trends']; ND=Z['ND']
BIG=['nytimes.com','wsj.com','bloomberg.com','reuters.com','ft.com','cnbc.com','economist.com','barrons.com','marketwatch.com','fortune.com','businessinsider.com','washingtonpost.com','axios.com','cnn.com','forbes.com','theguardian.com','bbc.com','bbc.co.uk','apnews.com','asia.nikkei.com','latimes.com']
STOCKY=['finance.yahoo.com','fool.com','seekingalpha.com','benzinga.com','zacks.com','nasdaq.com','morningstar.com','thestreet.com','investors.com','investopedia.com']
S={'all':list(range(len(outs))),'big':[outs.index(o) for o in BIG],'stock sites':[outs.index(o) for o in STOCKY],'cnbc/forbes/fortune/bi':[outs.index(o) for o in('cnbc.com','forbes.com','fortune.com','businessinsider.com')]}
def spike(C,N,w,b,k=2.,sel=None,gap=0):
    """C: time x things x outlets, N: time x outlets. How many stories ran in the last w steps against what the
    b steps before them would give at each outlet's own volume. Returns (ratio, actual, expected)."""
    if sel is not None: C,N=C[:,:,sel],N[:,sel]
    cc=np.concatenate([np.zeros((1,)+C.shape[1:]),np.cumsum(C,0,dtype=np.float64)]); cn=np.concatenate([np.zeros((1,N.shape[1])),np.cumsum(N,0,dtype=np.float64)]); T=len(C)
    act=np.full(C.shape[:2],np.nan); exp=act.copy()
    for t in range(w+b//2-1,T):
        hi=t+1; lo=hi-w; b1=lo-gap; b0=max(0,b1-b); nb=cn[b1]-cn[b0]; nw=cn[hi]-cn[lo]
        ok=(nb/(b1-b0)>.15*np.maximum(nw/w,1e-9))&(nw/w>.15*np.maximum(nb/(b1-b0),1e-9))&(nb>0)   # outlet present in both
        act[t]=(cc[hi]-cc[lo])[:,ok].sum(1); exp[t]=((cc[b1]-cc[b0])[:,ok]*(nw[ok]/nb[ok])).sum(1)
    return (act+k)/(exp+k),act,exp
def level(C,N,w,sel=None):
    if sel is not None: C,N=C[:,:,sel],N[:,sel]
    c=pd.DataFrame(C.sum(2)).rolling(w,min_periods=w//2+1).sum().values; n=pd.Series(N.sum(1)).rolling(w,min_periods=w//2+1).sum().values; return c/n[:,None]*1e4
