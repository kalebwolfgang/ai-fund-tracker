from k14 import *
A,Z=T1[0],T3[1]; V=[dict(N=N,cap=c,step=s,keep=k) for N in(10,20,30) for c in(3,4) for s in(21,42) for k in(.7,.85)]
def cmp(nm,f):
    a,b=T3; r_=[]
    for s in range(0,21,3): p=f(s,a,b); r_.append((p[-1]-1,(p/np.maximum.accumulate(p)-1).min()))
    r_=np.array(r_); print(f"{nm}: fresh 2026 by start day avg {r_[:,0].mean():+.1%} range {r_[:,0].min():+.0%} to {r_[:,0].max():+.0%} drop {r_[:,1].mean():.0%}, beat SPY {np.mean(r_[:,0]>.0975):.0%}",flush=True)
cmp('single rule',lambda s,a,b:port3('old',a,b,off=s)[0]); cmp('24 blend',lambda s,a,b:np.mean([port3('old',a,b,off=s,**v)[0] for v in V],0))
one=np.array([np.mean([port3('old',A,Z,off=s,**v)[0] for s in(0,10)],0) for v in V]); spa=((SP[Z]/SP[A])**(252/(Z-A))-1)*100; ex_=[(p[-1]**(252/(Z-A))-1)*100-spa for p in one]; print('each of the 24 versions, extra a year: worst %+.1f middle %+.1f best %+.1f, all positive %s'%(min(ex_),np.median(ex_),max(ex_),all(x>0 for x in ex_)))
p=one.mean(0); l=np.diff(np.log(p)); X=np.column_stack([np.ones(Z-A),np.log1p(spr[A+1:Z+1]),np.log1p(AS['QQQ'][A+1:Z+1])-np.log1p(spr[A+1:Z+1])]); c,*_=np.linalg.lstsq(X,l,rcond=None); er=l-X@c; se=np.sqrt(er.var()*np.linalg.inv(X.T@X)[0,0]); print('beta %.2f tech %.2f skill %+.1f/yr t=%.1f'%(c[1],c[2],c[0]*25200,c[0]/se))
o=np.array([np.mean([port3('old',A,Z,off=0,cost=.003,**v)[0] for v in V],0)]).mean(0); print('double cost: %+.1f'%((o[-1]**(252/(Z-A))-1)*100-spa))
# votes today
q=QQQ_['old'][n-1]; cl=clus(n-1,'old'); vt={}
for N in(10,20,30):
    for c_ in(3,4):
        k=[];cn={}
        for i in np.argsort(-q)[:TOP]:
            if len(k)<N and cn.get(cl[i],0)<c_: cn[cl[i]]=cn.get(cl[i],0)+1; k.append(i)
        for i in k: vt[i]=vt.get(i,0)+1/N/6
print('today if started fresh:',len(vt),'stocks',[(names[i] if 'names' in globals() else i,round(v*100,1)) for i,v in sorted(vt.items(),key=lambda x:-x[1])[:14]])
sy_=q_[1]; print([sy_[ixs[i]] for i,_ in sorted(vt.items(),key=lambda x:-x[1])[:18]])
