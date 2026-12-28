import runpy; from k7 import *
q_=pickle.load(open('px.pkl','rb')); qr=np.nan_to_num(q_[5][:,q_[1].index('QQQ')]).astype(float); QQ=np.cumprod(1+qr); sy=q_[1]; del q_
O=dict(cap=3,scale=.10)
def table(key,T,offs=range(0,21,2),**o):
    P=[port2(key,*T,off=s,**o)[0] for s in offs]; e=np.array([p[-1]-1 for p in P]); d=np.array([(p/np.maximum.accumulate(p)-1).min() for p in P]); return e,d,np.mean(P,0)
print('2026 by start day: SPY +9.8% QQQ +11.4%')
for nm,k,o in(('plain (what failed)','old',{}),('max 3','old',dict(cap=3)),('max 3 + shrink 10%  <- NEW RULE','old',O),('max 3 + shrink 15%','old',dict(cap=3,scale=.15)),('new rule, no news','old no news',O),('new rule, any owner','old all',O),('new rule, 200 day exit','old',dict(cap=3,scale=.10,exitr=('ma',200)))):
    e,d,p=table(k,T3,**o); print(f"{nm:34} avg {e.mean():+.1%} range {e.min():+.0%} to {e.max():+.0%} drop {d.mean():.0%} days beating SPY {np.mean(e>.0975):.0%}")
A,Z=T1[0],T3[1]; e,d,p=table('old',(A,Z),offs=(0,5,10,15),**O); yy=np.array([c[:4] for c in cal[A:Z+1]]); print('whole stretch: rule x%.2f SPY x%.2f QQQ x%.2f drops %.0f%% %.0f%% %.0f%%'%(p[-1],SP[Z]/SP[A],QQ[Z]/QQ[A],(p/np.maximum.accumulate(p)-1).min()*100,(SP[A:Z+1]/np.maximum.accumulate(SP[A:Z+1])-1).min()*100,(QQ[A:Z+1]/np.maximum.accumulate(QQ[A:Z+1])-1).min()*100))
for y in sorted(set(yy)): j=np.where(yy==y)[0]; k=max(j[0]-1,0); print(y,f"rule {p[j[-1]]/p[k]-1:+.0%} SPY {SP[A+j[-1]]/SP[A+k]-1:+.0%} QQQ {QQ[A+j[-1]]/QQ[A+k]-1:+.0%}")
l=np.diff(np.log(p)); X=np.column_stack([np.ones(Z-A),np.log1p(spr[A+1:Z+1]),np.log1p(qr[A+1:Z+1])-np.log1p(spr[A+1:Z+1])]); c,*_=np.linalg.lstsq(X,l,rcond=None); er=l-X@c; se=np.sqrt(er.var()*np.linalg.inv(X.T@X)[0,0]); print('beta %.2f tech %.2f skill %+.1f/yr t=%.1f'%(c[1],c[2],c[0]*25200,c[0]/se))
m=pd.Series(p); w=[]; 
for i in range(0,Z-A-252,5): w.append((p[i+252]/p[i],SP[A+i+252]/SP[A+i],QQ[A+i+252]/QQ[A+i]))
w=np.array(w); print('any 12 months: beat SPY %.0f%% QQQ %.0f%%'%(np.mean(w[:,0]>w[:,1])*100,np.mean(w[:,0]>w[:,2])*100))
ixs=np.load('sml_base.npz')['ix']; nm=[sy[i] for i in ixs]; Q=QQQ_['old']; t=n-1; cl=clus(t,'old'); k=[];c_n={}
for i in np.argsort(-Q[t])[:TOP]:
    if len(k)<20 and c_n.get(cl[i],0)<3: c_n[cl[i]]=c_n.get(cl[i],0)+1; k.append(i)
z=np.ones(20)/20; x=(r[t-62:t+1,k]*z).sum(1)-spr[t-62:t+1]; print('today',[nm[i] for i in k],'share in picks',min(1,.10/(x.std()*252**.5)))
