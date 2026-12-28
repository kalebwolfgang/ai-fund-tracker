from k3 import *
import sys
px_=pickle.load(open('px.pkl','rb')); qr=np.nan_to_num(px_[5][:,px_[1].index('QQQ')]).astype(float); QQ=np.cumprod(1+qr); ew_=np.array([np.nanmean(np.where(U[t-1],r[t],np.nan)) if t>0 and U[t-1].any() else 0 for t in range(n)]); EW=np.cumprod(1+ew_); del px_
FINAL=no(B,fa<0)
def full(name,S,T,**o):
    a,b=T; p,to=multi(S,a,b,**dict(dict(N=20),**o)); y=(b-a)/252; g=lambda q:((q[b]/q[a])**(1/y)-1)*100; l=np.diff(np.log(p)); X=np.column_stack([np.ones(b-a),np.log1p(spr[a+1:b+1]),np.log1p(qr[a+1:b+1])-np.log1p(spr[a+1:b+1])]); c,res,_,_=np.linalg.lstsq(X,l,rcond=None); e=l-X@c; se=np.sqrt(e.var()*np.linalg.inv(X.T@X)[0,0]); 
    print(f"{name:40} {(p[-1]**(1/y)-1)*100:+6.1f}%/yr | SPY {g(SP):+.1f} QQQ {g(QQ):+.1f} all stocks {g(EW):+.1f} | drop {(p/np.maximum.accumulate(p)-1).min():.0%} (QQQ {(QQ[a:b+1]/np.maximum.accumulate(QQ[a:b+1])-1).min():.0%}) | beta {c[1]:.2f} tech {c[2]:.2f} skill {c[0]*25200:+.1f}/yr t={c[0]/se:.1f} | turn {to:.1f}",flush=True); return p
if __name__=='__main__':
    for lab,T in(('2020-23',T1),('2024-25',T2)):
        print('##',lab)
        for k,S in(('signals only',SIG),('signals + news',B),('FINAL: signals + news, many managers',FINAL)):
            for N in(10,20,30): full(f'{k}, {N}',S,T,N=N)
    print('## luck'); rng=np.random.default_rng(1)
    for lab,T in(('2020-23',T1),('2024-25',T2)):
        a,b=T; real=multi(FINAL,a,b,N=20)[0][-1]; z=[]
        for i in range(150): z.append(port(None,a,b,N=20,Q=rk(no(rng.random(U.shape[1])[None,:]+rng.random(U.shape)*.05,fa<0)),off=int(rng.integers(0,20)))[0][-1])
        z=np.array(z); print(lab,f"real x{real:.2f}; random picks from the same widely owned stocks: middle x{np.median(z):.2f}, best 5% x{np.quantile(z,.95):.2f}; random beat it {np.mean(z>=real):.0%}",flush=True)
        # news shuffled between stocks of about the same size
        z=[]
        for i in range(25):
            o=np.argsort(ADV.mean(0)+rng.normal(0,.05,ADV.shape[1])); pm=np.arange(ADV.shape[1]); base=np.argsort(ADV.mean(0)); pm[base]=o; z.append(multi(no(SIG+NEW[:,pm]/2,fa<0),a,b,N=20,offs=(0,10))[0][-1])
        z=np.array(z); print('   news swapped between similar-size stocks: middle x%.2f; swapped beat real %.0f%%'%(np.median(z),np.mean(z>=real)*100),flush=True)
