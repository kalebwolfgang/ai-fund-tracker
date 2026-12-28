from w1 import *
import ctypes; W_=ctypes.CDLL('./wsim.so').run; P=lambda x:x.ctypes.data_as(ctypes.c_void_p); D=ctypes.c_double
B=np.zeros((m,len(sy)),np.float32)
for j,x in enumerate(mem): B[j,x]=1
sz=B.sum(1); I=B@B.T; ov=(I/np.minimum(sz[:,None],sz[None])>.4).astype(np.uint8); lvc=np.ascontiguousarray(lv)
d2=lambda s:next(i for i in range(n) if cal[i]>=s)
SPLIT=((d2('2020-02-03'),d2('2023-12-29')),(d2('2023-12-29'),n-1)); ALL=(SPLIT[0][0],n-1)
def sim(e,x=None,T=ALL,K=20,tgt=0,trail=0,stop=0,maxd=0,cool=5,cost=.0015):
    e=np.ascontiguousarray(np.nan_to_num(e),np.float32); out=np.zeros(n); tr=np.zeros((20000,6)); xm=None if x is None else np.ascontiguousarray(x,np.uint8)
    k=W_(m,n,P(lvc),P(e),None if xm is None else P(xm),P(ov),P(SP),T[0],T[1],K,D(tgt),D(trail),D(stop),maxd,cool,D(cost),P(out),P(tr),20000); return out[T[0]:T[1]+1],tr[:k]
def ann(p): return (p[-1]**(252/(len(p)-1))-1)*100
def dd(p): return (p/np.maximum.accumulate(p)-1).min()*100
def st(e,x=None,**k):
    o=[]
    for T in SPLIT: p,_=sim(e,x,T,**k); s=SP[T[0]:T[1]+1]/SP[T[0]]; o.append(ann(p)-ann(s))
    p,tr=sim(e,x,ALL,**k); r=tr[tr[:,5]!=9]; yr=(ALL[1]-ALL[0])/252
    return dict(x1=o[0],x2=o[1],dd=dd(p),yr=len(tr)/yr,win=np.mean(r[:,3]>0)*100,p10=np.mean(r[:,3]>=.095)*100,avg=r[:,3].mean()*100,vs=(r[:,3]-r[:,4]).mean()*100,days=np.mean(r[:,2]-r[:,1]))
r_=lambda k:np.where(np.arange(n)[None]>=k,ls-np.concatenate([np.zeros((m,k)),ls[:,:-k]],1),np.nan)
cs=np.cumsum(lv,1); ma=lambda k:(cs-np.concatenate([np.zeros((m,k)),cs[:,:-k]],1))/k
now={k:full(k) for k in('l5','l21','l63','l126','p50','p200','hi252','off63','br50','brspy','score','fits','hr30','dr30','medlead','acc','volr','rank63')}; alive=np.isfinite(now['l63'])
r21,r63,r5=np.expm1(r_(21)),np.expm1(r_(63)),np.expm1(r_(5)); m20,m50,m100=lv<ma(20),lv<ma(50),lv<ma(100)
hi=lambda k:lv>=pd.DataFrame(lv.T).rolling(k,min_periods=k).max().values.T*.9999
z=lambda c,p:np.where(alive&c,1+p,0)     # p: priority, higher first
o=now
ENT={'up 15%+ in 3mo':z(r63>.15,r63),'up 25%+ in 3mo':z(r63>.25,r63),'beat SPY by 8%+ in 1mo':z(o['l21']>.08,o['l21']),'new 3mo high, most stocks up':z(hi(63)&(o['br50']>.7),o['l21']+1),'new 1yr high':z(hi(252),o['l21']+1),'new 3mo high after a slump':z(hi(63)&(o['hi252']<-.12),o['l21']+1),
'turning: 1mo up, 6mo still down':z((o['l21']>.05)&(o['l126']<0)&(o['br50']>.7),o['l21']),'trend score 60+':z((o['score']>=.6)&(o['fits']>0),o['score']),'top tenth 3mo':z(o['rank63']>.9,o['rank63']),'most stocks beating SPY':z((o['brspy']>.8)&(o['l21']>.03),o['brspy']),
'headlines up + rising':z((o['hr30']>1.5)&(o['l21']>.03)&(o['p50']>0),o['hr30']),'pullback in an uptrend':z((o['l126']>.1)&(o['l5']<-.03)&(o['p200']>0),o['l126']),'random':z(np.random.default_rng(0).random((m,n))<.02,np.random.default_rng(1).random((m,n)))}
EX={'sell at +10, else 3mo':dict(tgt=.10,maxd=63),'sell at +10, stop -10':dict(tgt=.10,stop=.10),'sell at +10, stop -5':dict(tgt=.10,stop=.05),'sell at +20, trail 10':dict(tgt=.20,trail=.10),'trail 10':dict(trail=.10),'trail 15':dict(trail=.15),'trail 20':dict(trail=.20),'under 50 day':dict(x=m50),'under 100 day':dict(x=m100),'hold 1mo':dict(maxd=21),'hold 3mo':dict(maxd=63),'hold 6mo':dict(maxd=126)}
if __name__=='__main__':
    rows=[]
    for a,e in ENT.items():
        for b,x in EX.items():
            for K in(10,20,40): rows.append(dict(enter=a,exit=b,K=K,**st(e,**x,K=K)))
    d=pd.DataFrame(rows); d.to_pickle('w2.pkl'); d['x']=(d.x1*3.9+d.x2*3)/6.9
    print('SPY a year',[round(ann(SP[a:b+1]/SP[a]),1) for a,b in SPLIT],len(d))
    c=['x1','x2','x','dd','yr','win','p10','avg','vs','days']
    print(d.groupby('enter')[c].mean().round(1).sort_values('x').to_string()); print(d.groupby('exit')[c].mean().round(1).sort_values('x').to_string()); print(d.groupby('K')[c].mean().round(1).to_string()); print(d.sort_values('x',ascending=False).head(15).round(1).to_string())
