"""The trend rider (Dec 29, 2026): can a rule spot and ride the big trends? What was found: ../README.md. Plans: PLAN.md. Order: eng.py, groups.py, look at sim.py, grid.py, grid2.py, cases.py, clues.py, catch.py, round4.py, r4run.py, catch2.py, nw.py, losers.py, losers2.py. old.py needs github.com/QuantSoftware/QuantSoftwareToolkit in /tmp/quantsoftware/quantsoftwaretoolkit. Working files: /tmp/boom and lab.py's wide files."""
import os,sys,pickle,numpy as np,pandas as pd,lzma
os.environ['LAB']='wide'; H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_,os.path.dirname(H_)]; os.chdir(H_); os.makedirs('/tmp/boom',exist_ok=True)
import lab
from lab import *
B='/tmp/boom/'
def prep():
    U=universe(); V=np.where(U,value(),np.nan); np.save(B+'V.npy',V.astype(np.float32)); np.save(B+'R.npy',returns())
    t=table(); a,b,c,d=[np.array(t[k]) for k in('q_revenue','q_revenue_ago','q_revenue_before','q_revenue_before_ago')]
    sp=(a>0)&(b>0)&(c>0)&(d>0)&(a/b>c/d); np.save(B+'speed.npy',sp)
    n=pd.read_csv(LONG+'news_named.csv.xz',dtype={'cik':str}); n['r']=np.searchsorted(DATES,pd.to_datetime(n.day.astype(str)).dt.strftime('%Y-%m-%d').values); n=n[n.r<N-1]
    W=np.zeros((N,M),np.float32); tot=np.zeros(N)
    for c,g in n.groupby('cik'):
        for j in _colget(c): np.add.at(W[:,j],g.r.values+1,g.stories.values)      # known the next trading day
    tot=n.groupby('r').stories.sum().reindex(range(N)).fillna(0).values; tot=np.r_[0,tot[:-1]]
    C=np.cumsum(W,0); T=np.cumsum(tot); s=lambda i,k: C[i]-C[i-k]
    nw=np.zeros((N,M),bool)
    for i in range(320,N):
        x=(C[i]-C[i-63])/max(T[i]-T[i-63],1); y=(C[i-252]-C[i-315])/max(T[i-252]-T[i-315],1); nw[i]=(T[i-252]-T[i-315]>0)&(x>y*1.25)&(C[i]-C[i-63]>=5)
    np.save(B+'news.npy',nw)
_colget=lambda c: lab._col.get(c,[])
if __name__=='__main__':
    prep(); print('prep ok',N,M,DATES[0],DATES[-1])
