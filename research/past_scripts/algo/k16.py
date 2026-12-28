from k14 import *
A,Z=T1[0],T3[1]; gp=AS['GLD']; gc_=lambda T:np.cumprod(1+gp[T[0]:T[1]+1])/(1+gp[T[0]]); qq=np.cumprod(1+AS['QQQ']); off=(0,5,10,15)
V=[dict(N=N,cap=c,step=s,keep=k) for N in(10,20,30) for c in(3,4) for s in(21,42) for k in(.7,.85)]; B24=lambda T:np.mean([many_('old',T,offs=(0,10),**v) for v in V],0)
sysm={'rule':lambda T:many_('old',T),'24 blend':B24,'rule + 10% gold':lambda T:rebal([many_('old',T),gc_(T)],[.9,.1]),'rule + 20% gold':lambda T:rebal([many_('old',T),gc_(T)],[.8,.2]),'blend + 20% gold':lambda T:rebal([B24(T),gc_(T)],[.8,.2]),'SPY + 20% gold':lambda T:rebal([SP[T[0]:T[1]+1]/SP[T[0]],gc_(T)],[.8,.2]),'SPY':lambda T:SP[T[0]:T[1]+1]/SP[T[0]],'QQQ':lambda T:qq[T[0]:T[1]+1]/qq[T[0]]}
yy=np.array([c[:4] for c in cal[A:Z+1]]); base=sysm['SPY']((A,Z))
for k,f in sysm.items():
    p=f((A,Z)); l=np.diff(np.log(p)); s=st(p,A,Z); L=[]
    for y in sorted(set(yy)): j=np.where(yy==y)[0]; L.append(f"{y[2:]}:{p[j[-1]]/p[max(j[0]-1,0)]-1:+.0%}")
    w=[(p[i+252]/p[i],base[i+252]/base[i]) for i in range(0,Z-A-252,5)]; f26=f(T3)[-1]-1
    print(f"{k:18} {s[0]:.1f}%/yr extra {s[0]-s[1]:+.1f} drop {s[3]:.0f} rr {l.mean()/l.std()*252**.5:.2f} beat SPY 12mo {np.mean([a>b for a,b in w]):.0%} | {' '.join(L)} | fresh 2026 {f26:+.1%} drop {((lambda c:(c/np.maximum.accumulate(c)-1).min())(f(T3))):.0%}")
