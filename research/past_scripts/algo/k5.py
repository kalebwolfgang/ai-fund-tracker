from k4 import *
a,b=T3; print(cal[a],cal[b]); full('FINAL 20 stocks',FINAL,T3); full('signals + news, 20',B,T3); full('signals only, 20',SIG,T3); full('FINAL 10',FINAL,T3,N=10); full('FINAL 30',FINAL,T3,N=30)
Q=rk(FINAL); E=[]
for s in range(0,21,2): p,_=port(None,a,b,N=20,Q=Q,off=s); E.append((p[-1]-1,(p/np.maximum.accumulate(p)-1).min()))
E=np.array(E); print('FINAL by start day: %s | avg %.1f%% drop %.0f%%'%([f'{x:+.0%}' for x in E[:,0]],E[:,0].mean()*100,E[:,1].mean()*100)); 
p,_=multi(FINAL,a,b,N=20); mo={}
for i in range(b-a+1): mo[cal[a+i][:7]]=(p[i],SP[a+i]/SP[a],QQ[a+i]/QQ[a])
pv=(1,1,1); print(' '.join(f"{m[5:]}:{x[0]/pv[0]-1:+.0%}/{x[1]/pv[1]-1:+.0%}" + ('' if not (pv:=x) else '') for m,x in mo.items())); print('SPY',SP[b]/SP[a]-1,'QQQ',QQ[b]/QQ[a]-1,'h1/h2',[(round(mo['2026-06'][k]-1,3),round(mo['2026-12'][k]/mo['2026-06'][k]-1,3)) for k in range(3)])
sy=pickle.load(open('px.pkl','rb'))[1]; ix_=np.load('sml_base.npz')['ix']; nm=[sy[i] for i in ix_]
for t in(a,d2('2026-04-01'),d2('2026-07-01'),b): o=np.argsort(-Q[t])[:20]; print(cal[t],[nm[i] for i in o]); 
t=a; o=np.argsort(-Q[t])[:20]; print('Dec 31 picks, 2026 return',[(nm[i],f"{LV[b,i]/LV[a+1,i]-1:+.0%}") for i in o])
z=[port(None,a,b,N=20,Q=rk(no(np.random.default_rng(i).random(U.shape[1])[None,:]+np.random.default_rng(i+500).random(U.shape)*.05,fa<0)),off=i%20)[0][-1]-1 for i in range(100)]; print('random picks 2026 middle %.0f%% best5%% %.0f%% beat %.0f%%'%(np.median(z)*100,np.quantile(z,.95)*100,np.mean(np.array(z)>=p[-1]-1)*100))
print('news days missing?',[(cal[i],round(float(np.abs(NEW[i]).sum()),0)) for i in range(b-200,b+1,40)], 'fund',[(cal[i],round(float(np.abs(fa[i]).sum()),0)) for i in range(b-200,b+1,40)])
# whole stretch, and the year by year table
A,Z=T1[0],T3[1]; p,_=multi(FINAL,A,Z,N=20); yy=np.array([c[:4] for c in cal[A:Z+1]]); 
for y in sorted(set(yy)): j=np.where(yy==y)[0]; k=max(j[0]-1,0); print(y,f"rule {p[j[-1]]/p[k]-1:+.0%} SPY {SP[A+j[-1]]/SP[A+k]-1:+.0%} QQQ {QQ[A+j[-1]]/QQ[A+k]-1:+.0%}")
print('all x',p[-1],SP[Z]/SP[A],QQ[Z]/QQ[A],'drops',(p/np.maximum.accumulate(p)-1).min()); half=(p+SP[A:Z+1]/SP[A])/2; print('half SPY half rule: x',half[-1],(half/np.maximum.accumulate(half)-1).min())
