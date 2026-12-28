from f1 import *
import re
L=teams(3,3); ii=np.clip(mo-3-months[0].ordinal,0,len(months)-1); wide=np.nan_to_num(pd.DataFrame(np.where(U,np.log1p(mx)[ii],np.nan)).rank(axis=1,pct=True).values-.5)>=0; L[1]=rk(np.where(wide,NEW+3e-4*SIG,-9))
D='/home/claude/ai-fund-tracker/data/outside/'; v=pd.read_csv(D+'wiki_views.csv.xz').set_index('article'); mp=pd.read_csv(D+'wiki_map.csv',keep_default_na=False)
nz=lambda s:re.sub(r'[-./]','',str(s)); art={nz(t):a for t,a in zip(mp.ticker,mp.article) if a in v.index}; al=[art.get(nz(s)) for s in S_]; hit=np.array([a is not None for a in al])
X=np.full((v.shape[1],m),np.nan,np.float32); 
for j,a in enumerate(al):
    if a is not None: X[:,j]=v.loc[a].values
first=np.array([np.argmax(X[:,j]>0) if hit[j] else 10**6 for j in range(m)]); dd=pd.to_datetime(v.columns)
X=np.where(np.arange(len(X))[:,None]>=first,np.nan_to_num(X),np.nan)   # before the page existed there is nothing to know
Du=dict(zip(dd.strftime('%Y-%m-%d'),range(len(dd))))
def onto(F,lag=2):   # value of the last public day at the close of trading day t
    o=np.full((len(cal),m),np.nan,np.float32)
    for t,c in enumerate(cal):
        k=Du.get(c); 
        if k is not None and k-lag>=0: o[t]=F[k-lag]
    return o
R_=lambda x,k,q,mn=None:getattr(pd.DataFrame(x).rolling(k,min_periods=mn or k*2//3),q)().values.astype(np.float32)
bk=lambda x,k:x if k==0 else np.concatenate([np.full((k,m),np.nan,np.float32),x[:-k]])
lg=lambda x:np.log(x+3); m28,a7,a28=R_(X,28,'median'),R_(X,7,'mean'),R_(X,28,'mean'); y=R_(X,364,'median',180); q=R_(X,91,'median')
W={'week vs quarter':lg(a7)-lg(bk(q,7)),'month vs year':lg(m28)-lg(bk(y,28)),'month vs quarter':lg(m28)-lg(bk(q,28)),'month vs same month last year':lg(m28)-lg(bk(m28,364)),
   'busy days in 3 months':R_((X>3*np.maximum(bk(y,1),5)).astype(np.float32),91,'mean')+1e-3*(lg(m28)-lg(bk(y,28))),'most read':lg(m28),'climbing for a year':np.nanmean(np.stack([(bk(m28,28*k)>bk(m28,28*(k+1))).astype(np.float32) for k in range(6)]),0)+1e-2*(lg(m28)-lg(bk(m28,168)))}
W={k:onto(np.where(np.isfinite(y)|(k=='most read'),x,np.nan)) for k,x in W.items()}
u=U[A:Z]&wide[A:Z]; print('test stocks',m,'with page',hit.sum(),'share of buyable stock-days with a year of page history %.2f'%np.isfinite(W['month vs year'][A:Z])[u].mean(),'by year',{Y:round(float(np.isfinite(W['month vs year'][t0:t1])[(U&wide)[t0:t1]].mean()),2) for Y,t0,t1 in [(Y,next(i for i,c in enumerate(cal) if c>=Y),max(i for i,c in enumerate(cal) if c<=Y+'-12-31')) for Y in('2020','2022','2024','2026')]})
pickle.dump((L,wide,W),open('wk.pkl','wb'))
