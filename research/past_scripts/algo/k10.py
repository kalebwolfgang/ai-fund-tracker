from k7 import *
A,Z=T1[0],T3[1]; O=dict(cap=3,scale=.10); y=(Z-A)/252; spa=((SP[Z]/SP[A])**(1/y)-1)*100
def f(k,offs=(0,5,10,15),**o):
    P=np.mean([port2(k,A,Z,off=s,**{**O,**o})[0] for s in offs],0); s=st(P,A,Z); return s[0]-spa,s[2],s[3],P
QQQ_['fund only']=rk(no(-fn+fa,~many)); QQQ_['news only']=rk(NEW+0*SIG); QQQ_['funds+news']=rk(no(NEW-fn/2,~many)); QQQ_['price+size']=rk(no(SIG+f_('adv')/2,~many))
for nm,k in(('all three (new rule)','old'),('price + funds','old no news'),('price + news','old all'),('news + funds, no price','funds+news'),('news only','news only'),('funds only','fund only'),('company size instead of news','price+size')): a=f(k); print(f"{nm:32} {a[0]:+.1f}/yr steadiness {a[1]:+.2f} drop {a[2]:.0f}%")
QQQ_['price only']=rk(SIG); a=f('price only'); print(f"{'price only':32} {a[0]:+.1f}/yr steadiness {a[1]:+.2f} drop {a[2]:.0f}%")
for c in(.003,.005): a=f('old',cost=c); print('cost',c,round(a[0],1))
for sc in(.08,.12): print('shrink',sc,[round(z,2) for z in f('old',scale=sc)[:3]])
real=f('old')[0]; z=[]
for i in range(60):
    g=np.random.default_rng(i); QQQ_[f'r{i}']=rk(no(g.random(U.shape[1])[None,:]+g.random(U.shape)*.05,~many)); z.append(f(f'r{i}',offs=(i%20,))[0]); del QQQ_[f'r{i}']; clus.cache_clear()
z=np.array(z); print('random picks, same limits: middle %+.1f best 5%% %+.1f, beat rule %.0f%%'%(np.median(z),np.quantile(z,.95),np.mean(z>=real)*100))
