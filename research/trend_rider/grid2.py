from sim import *; import itertools,time,csv,sys
from multiprocessing import Pool
def f(a):
    top,L,X,n,c,k=a; p,s=runs(top=top,L=L,X=X,n=n,conf=c,kind=k); g=grade2(p,s); r=dict(top=top,L=L,X=X,n=n,conf=c,kind=k,**{z:round(float(g[z]),2) for z in('old','new','all','won','score','worst12','drop')}); r['by']=' '.join(f"{y%100}:{v:+.0f}" for y,v in g['by'].items()); return r
def grade2(p,a):
    g=grade(p,a); s=np.r_[1,np.cumprod(1+SPY[a+1:a+len(p)])]; m=day('2018-12-31')-a; an=lambda lo,hi:((p[hi]/p[lo])**(252/(hi-lo))-(s[hi]/s[lo])**(252/(hi-lo)))*100
    g['old']=an(0,m); g['new']=an(m,len(p)-1); return g

def h(a):
    top,L,e,fl,tg,n,c,k=a; p,s=runs(top=top,L=L,X=.3,n=n,conf=c,kind=k,ex=e,floor=np.log1p(fl),tog=tg); g=grade2(p,s); r=dict(top=top,L=L,ex=e,floor=fl,tog=tg,n=n,conf=c,kind=k,**{z:round(float(g[z]),2) for z in('old','new','all','won','score','worst12','drop')}); r['by']=' '.join(f"{y%100}:{v:+.0f}" for y,v in g['by'].items()); return r
if __name__=='__main__':
    P=lambda c,k,tg:[(t,L,e,fl,g,n,cc,k) for t in(1000,3000) for L in(126,252) for e in'ABC' for fl in(0,.3) for g in tg for n in(5,10) for cc in c]
    J=P(('none','speed'),'G',(0,.5))+P(('none',),'rnd',(0,))+P(('none',),'own',(0,))
    with Pool(2) as p: r=p.map(h,J,chunksize=4)
    pd.DataFrame(r).to_csv(B+'grid2.csv',index=False)
