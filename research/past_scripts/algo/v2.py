from k13 import *
V=[dict(N=N,cap=c,step=s,keep=k) for s in(21,42) for N in(10,20,30) for c in(3,4) for k in(.7,.85)]
def pv(a,b,N,keep,cap,due,Q=QQQ_['old'],scale=.10,cost=.0015):
    w=np.zeros(U.shape[1]); out=np.empty(b-a+1); out[0]=1; v=1.; hold=[]; s_=1.
    for t in range(a,b):
        g=(w*r[t+1]).sum()+s_*spr[t+1]; v*=1+g; w=w*(1+r[t+1])/(1+g); s_=s_*(1+spr[t+1])/(1+g)
        if t-a in due:
            q=Q[t]; cl=clus(t,'old'); k=[]; cn={}
            def put(i):
                c=cl.get(i,-i-1)
                if cn.get(c,0)<cap: cn[c]=cn.get(c,0)+1; k.append(i)
            for i in sorted((i for i in hold if q[i]>=keep),key=lambda i:-q[i]): put(i)
            for i in np.argsort(-q)[:TOP]:
                if len(k)>=N or q[i]<.85: break
                if i not in k: put(i)
            hold=k; h=np.array(k,int); z=np.ones(len(h))/len(h); x=(r[t-62:t+1,h]*z).sum(1)-spr[t-62:t+1]; e=min(1.,scale/(x.std()*252**.5+1e-9))
            e=e if len(h) else 0.; nw=np.zeros_like(w); nw[h]=z*e; ns=1-e; d=np.abs(nw-w).sum()+abs(ns-s_); v*=1-cost*d; w=nw; s_=ns
        out[t+1-a]=v
    return out
def sched(i,mode,L=3000):
    s=V[i]['step']; j=i%12
    if mode=='same day': return set(range(0,L,s))
    f=s//2+round(j*s/12); return {0}|set(range(f,L,s))
A,Z=T1[0],T3[1]
if __name__=='__main__':
    for mode in('same day','spread out'):
        for nm,T,starts in(('all years',(A,Z),(0,5,10,15)),('2020-23',T1,(0,10)),('24-25',T2,(0,10)),('fresh 2026',T3,range(0,21,3))):
            e=[];dd=[]
            for s0 in starts:
                a,b=T[0]+s0,T[1]; p=np.mean([pv(a,b,V[i]['N'],V[i]['keep'],V[i]['cap'],sched(i,mode)) for i in range(24)],0); s=st(p,a,b); e.append((p[-1]-SP[b]/SP[a])*100 if nm=='fresh 2026' else s[0]-s[1]); dd.append(s[3])
            print(f"{mode:11} {nm:11} ahead of SPY {np.mean(e):+.1f} (range {min(e):+.1f} to {max(e):+.1f}) worst drop {min(dd):.0f}",flush=True)
