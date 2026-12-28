from v2 import *
import pickle
nm=pickle.load(open('cr.pkl','rb')); X=np.load('CR.npy',mmap_mode='r'); nz=np.load('news2.npz'); HN,DN=nz['HN'],nz['DN']; Am,months,_=pickle.load(open('mgr.pkl','rb')); m=U.shape[1]
lsp=np.log1p(spr); lr=np.log1p(np.clip(r,-.9,1.5)); rel=lr-lsp[:,None]; Ra=lambda x:np.nan_to_num(pd.DataFrame(np.where(U&many,x,np.nan)).rank(axis=1,pct=True).values-.5).astype(np.float32)
sm=lambda x,k:pd.DataFrame(x).rolling(k,min_periods=k*2//3).sum().values
def quiet(w=126,lo=.2,hi=.8):
    s=pd.Series(lsp); a=s.rolling(126,min_periods=100).quantile(lo).shift(1).values; b=s.rolling(126,min_periods=100).quantile(hi).shift(1).values; k=(lsp>=a)&(lsp<=b); mn=lambda x:pd.DataFrame(x).rolling(126).mean().values
    global _res
    try: _res
    except NameError:
        cov=mn(lr*lsp[:,None])-mn(lr)*s.rolling(126).mean().values[:,None]; beta=cov/s.rolling(126).var(ddof=0).values[:,None]; _res=lr-np.concatenate([np.zeros((1,m)),beta[:-1]])*lsp[:,None]
    return sm(np.where(k[:,None],_res,0),w)
mo=np.array([pd.Period(c[:7],'M').ordinal for c in cal]); b3=lambda x,k:np.concatenate([np.full((k,m),np.nan),x[:-k]])
def newc(lag=1,sub=True,kind='active'):
    a=Am[kind]; x=a['n_new']/(a['holders']+3); 
    if sub: x=x-np.nanmean(np.stack([b3(x,k) for k in(3,6,9,12)]),0)
    return x[np.clip(mo-lag-months[0].ordinal,0,len(months)-1)]
news=lambda w=21:sm(DN,w)
def make(q=None,c=None,w=None,wt=(1,1,1),pool=None): 
    s=wt[0]*Ra(news() if w is None else w)+wt[1]*Ra(newc() if c is None else c)+wt[2]*Ra(quiet() if q is None else q); return rk(np.where(many if pool is None else pool,s,-9))
def path(Q,T,vs=range(0,24,3),s0=0,**k):
    QQQ_['old']=Q; clus.cache_clear(); return np.mean([pv(T[0]+s0,T[1],V[i]['N'],V[i]['keep'],V[i]['cap'],sched(i,'spread out'),Q=Q,**k) for i in vs],0)
def cons(p,a):   # share of rolling windows ahead of SPY
    e=np.log(p)-np.log(SP[a:a+len(p)]); return [np.mean(e[k:]>e[:-k])*100 for k in(21,63,126,252)]
def line(nm_,Q,**k):
    o=[]
    for T in(T1,T2,T3): p=path(Q,T,**k); o.append(ann(p,T))
    p=path(Q,(A,Z),**k); e=np.diff(np.log(p))-np.diff(np.log(SP[A:Z+1])); print(f"{nm_:46} 20-23 {o[0]:+5.1f} 24-25 {o[1]:+5.1f} 26 {o[2]:+5.1f} | all {ann(p,(A,Z)):+5.1f}/yr ratio {e.mean()/e.std()*252**.5:.2f} drop {st(p,A,Z)[3]:.0f} | ahead over 1/3/6/12mo",' '.join(f'{x:.0f}%' for x in cons(p,A)),flush=True); return p
def ann(p,T): s=st(p,*T); return s[0]-s[1]
if __name__=='__main__':
    O=QQQ_['old'].copy(); P_={}
    P_['24 votes']=line('24 votes (now live)',O); P_['trio']=line('NEW TRIO',make())
    print('- each part alone / left out'); line('news only',make(wt=(1,0,0))); line('newcomers only',make(wt=(0,1,0))); line('quiet days only',make(wt=(0,0,1))); line('without news',make(wt=(0,1,1))); line('without newcomers',make(wt=(1,0,1))); line('without quiet days',make(wt=(1,1,0)))
    print('- weights'); 
    for w in((2,1,1),(1,2,1),(1,1,2)): line(f'weights {w}',make(wt=w))
    print('- settings'); 
    for w in(63,252): line(f'quiet days over {w} days',make(q=quiet(w)))
    for a,b in((.1,.9),(.3,.7),(.35,.65)): line(f'quiet = middle {b-a:.0%} of days',make(q=quiet(126,a,b)))
    line('plain 6 month strength instead of quiet',make(q=sm(rel,126)))
    for w in(10,42,63): line(f'news over {w} days',make(w=news(w)))
    for l in(2,3,4,6): line(f'manager data {l-1} months later',make(c=newc(l)))
    line('newcomers, not compared with usual',make(c=newc(1,False)))
    pickle.dump(P_,open('c4.pkl','wb'))
