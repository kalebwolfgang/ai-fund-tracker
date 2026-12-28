# pick on 1930-2015 only
import pickle,numpy as np,pandas as pd,time,sys,importlib.util
import sim8
from sim8 import _run,ann,dd
def bed(p):
    d=pickle.load(open(p,'rb')); F=d['F']; d['ML']=(d['MEM']>=0).sum(1).astype(np.int32); NG,W=F['score'].shape; d['gvi']=np.repeat(np.arange(len(d['q0'])),np.diff(d['first'])).astype(np.int64)
    S=[set(x[x>=0]) for x in d['MEM']]; 
    if len(d['q0'])==1: d['OV']=np.eye(NG,dtype=np.float32)
    else: mb=np.zeros((NG,d['LV'].shape[1]),np.float32); [mb.__setitem__((i,list(s)),1) for i,s in enumerate(S)]; d['OV']=((mb@mb.T)/np.minimum(d['ML'][:,None],d['ML'][None,:])).astype(np.float32)
    return d
def rkv(d,k):
    x=d['F'][k]; o=np.full(x.shape,np.nan,np.float32)
    for a,b in zip(d['first'],d['first'][1:]): o[a:b]=pd.DataFrame(x[a:b]).rank(pct=True).values
    return o
def parts(d):
    f=d['F']; g=lambda x:np.nan_to_num(x.astype(np.float32)); r=lambda k:np.nan_to_num(rkv(d,k),nan=.5)
    return {'base':g(f['score']),'L12':g(f['l252']>.2),'L6':g(f['l126']>.2),'L6m':g(f['l126']>.1),'SW1':g(f['swing']>1),'SW15':g(f['swing']>1.5),'G200':g(f['g200']>0),'G50':g(f['g50']>0),'BR':g(f['brspy']>.6),'MED':g(f['medlead']>0),'PULL':g((f['off63']<-.05)&(f['off63']>-.15)),'NEAR':g(f['off63']>-.03),'STEADY':g(f['smooth']>.54),'QUIETER':g(f['volr']<.9),'WILD':(r('vol')>.7).astype(np.float32),'CALM':(r('vol')<.3).astype(np.float32),'T12':(r('l252')>.8).astype(np.float32),'T6':(r('l126')>.8).astype(np.float32),'T3':(r('l63')>.8).astype(np.float32),'M1UP':g(f['l21']>0),'M1DN':g(f['l21']<0),'MACD':g(f['macdh']>0)}
def runb(d,S,c,a,b,q=None):
    """q: thresholds"""
    W=S.shape[1]; ok=(np.nan_to_num(d['F']['fits'])>0) if c['fits'] else np.ones(S.shape,bool)
    if d['live'] is not None: ok=ok&d['live']
    if d.get('gate') is not None and c.get('mkt'): ok=ok&d['gate']
    X=~(S>=min(q[1],q[0]-1e-6)); r=[]
    for s in (0,11): p,tr=_run(S.astype(np.float64),ok,X,d['q0'],d['first'],d['gvi'],d['MEM'],d['ML'],d['OV'],d['LV'],d['SP'],a+s,b,c['spots'],max(q[0],1e-6),c['cap'],c['trail'],0.,.0015,0.,5,.4,c['hold']); m=d['SP'][a+s:b+1]; e=np.diff(np.log(p))-np.diff(np.log(m)); r.append((e.mean()*25200,e.mean()/e.std()*252**.5,dd(p),len(tr)))
    return np.array(r).mean(0)
def sm(S): return (S+np.concatenate([S[:,:1],S[:,:-1]],1)+np.concatenate([S[:,:1]]*2+[S[:,:-2]],1))/3
def score(P,c): S=c['wb']*P['base']+sum(P[k] for k in c['k']); return sm(S/(c['wb']+len(c['k'])))
def draw(rng,ks): m=int(rng.integers(0,6)); c=dict(k=[str(x) for x in rng.choice(ks,m,replace=False)],wb=float(rng.choice([1,2,4]) if m==0 else rng.choice([0,1,2,4])),bq=float(rng.choice([.6,.8,.9,.95])),sq=float(rng.choice([.2,.4,.6])),cap=float(rng.choice([.2,.3,.5,1.,9.])),trail=float(rng.choice([.15,.2,.3,1,1])),hold=int(rng.choice([42,63,126,252,9999])),spots=int(rng.choice([6,8,12])),fits=bool(rng.integers(2))); return c
if __name__=='__main__':
    ind,spb=bed('old_IND.pkl'),bed('old_SP.pkl'); PI,PS=parts(ind),parts(spb); rng=np.random.default_rng(int(sys.argv[1])); N=int(sys.argv[2])
    at=lambda d,x:int(np.searchsorted(d['cal'],x)); E=[(ind,PI,at(ind,a),at(ind,b)-1) for a,b in((19310101,19500101),(19500101,19700101),(19700101,19900101),(19900101,20160101))]+[(spb,PS,max(at(spb,a),spb['q0'][0]),at(spb,b)-1) for a,b in((19700101,19950101),(19950101,20160101))]
    bench=dict(k=[],wb=1.,bq=None,sq=None,cap=.3,trail=1.,hold=9999,spots=12,fits=True); 
    def allb(c,th=None):
        r=[]
        for d,P,a,b in E:
            S=score(P,c); z=S[:,::5]; z=z[np.isfinite(d['F']['l252'][:,::5])]; q=th or (np.quantile(z,c['bq']),np.quantile(z,c['sq'])); r.append(runb(d,S,c,a,b,q))
        return np.array(r)
    out=[('bench',bench,allb(bench,(.6,.4)))]; out.append(('bench nocap',dict(bench,cap=9.),allb(dict(bench,cap=9.),(.6,.4)))); t=time.time(); ks=[k for k in PI if k not in('base','BR','MED')]
    for i in range(N): c=draw(rng,ks); out.append((i,c,allb(c)))
    pickle.dump(out,open(f'o1_{sys.argv[1]}.pkl','wb')); print(N,round(time.time()-t)); print('bench',out[0][2].round(2)[:,:3].tolist()); print('nocap',out[1][2].round(2)[:,:2].tolist())
