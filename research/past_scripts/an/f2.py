from f1 import *
from sklearn.neural_network import MLPRegressor
from sklearn.cluster import KMeans
import sys
names=list(F); dates=list(C.index); rng=np.random.default_rng(0)
Xr=np.stack([F[n].rank(axis=1,pct=True).values-.5 for n in names],2)   # day x fund x feature
vx=C['^VIX'].ffill(); mk=pd.DataFrame({'vix':vx,'vixr':vx/vx.rolling(20).mean(),'spy21':C.SPY/C.SPY.shift(21)-1,'spy200':C.SPY/C.SPY.rolling(200,min_periods=100).mean()-1,'spread':r.std(axis=1).rolling(10).mean()}).values
Y=(A.sub(A.mean(axis=1),axis=0)); Yr=(A.rank(axis=1,pct=True)-.5).values; Av=A.values; ok=np.isfinite(Av)&np.isfinite(Xr).mean(2).__gt__(.7)
start=190; refit=21
def rows(ds): 
    m=np.zeros_like(ok); m[ds]=True; m&=ok; i,j=np.where(m); return i,j
def feats(i,j,market=False): 
    x=np.nan_to_num(Xr[i,j]); return np.hstack([x,np.nan_to_num(mk[i])]) if market else x
def wf(make,market=False,sub=1):
    S=np.full(Av.shape,np.nan)
    for t in range(start,len(dates),refit):
        tr=np.arange(126,t-6); i,j=rows(tr[::sub]); m=make(); m.fit(feats(i,j,market),Yr[i,j]); te=np.arange(t,min(t+refit,len(dates))); mm=np.zeros_like(ok); mm[te]=True; mm&=(np.isfinite(Xr).mean(2)>.7)&np.isfinite(Cl.values); a,b=np.where(mm); S[a,b]=m.predict(feats(a,b,market))
    return S
pr=P.values; spy=C.SPY.values; qqq=C.QQQ.values
def port(S,K=10,H=5,cost=.001):
    cur=[];tot=[];wk=[]
    for off in range(H):
        v=1.0;sv=qv=av=1.0;prev=set();o=[]
        for t in range(start+off,len(dates)-H-1,H):
            s=S[t]; g=np.where(np.isfinite(s)&np.isfinite(pr[t+1])&np.isfinite(pr[t+1+H]))[0]; pk=g[np.argsort(-s[g])][:K]; x=np.mean(pr[t+1+H,pk]/pr[t+1,pk]-1); turn=len(set(pk)-prev)/K; prev=set(pk); x-=cost*turn
            al=np.nanmean(pr[t+1+H,g]/pr[t+1,g]-1); a,b=spy[t+1+H]/spy[t+1]-1,qqq[t+1+H]/qqq[t+1]-1; v*=1+x; sv*=1+a; qv*=1+b; av*=1+al; o.append((x,a,b,al,turn,t))
        tot.append((v,sv,qv,av)); wk+=o
    w=np.array(wk); T=np.array(tot).mean(0)-1; d=w[:,0]-w[:,3]; mid=np.median(w[:,5]); 
    return dict(total=T[0]*100,SPY=T[1]*100,QQQ=T[2]*100,all_funds=T[3]*100,beat_both=((w[:,0]>w[:,1])&(w[:,0]>w[:,2])).mean()*100,edge_wk=d.mean()*100,t=d.mean()/d.std()*(len(d)/5)**.5,h1=d[w[:,5]<mid].mean()*100,h2=d[w[:,5]>=mid].mean()*100,turnover=w[:,4].mean()*100,worst=w[:,0].min()*100)
if __name__=='__main__':
    res={}; t0=time.time(); keep={}
    def add(n,S): keep[n]=S; res[n]=port(S); print(n,round(time.time()-t0),{k:round(float(v),2) for k,v in res[n].items()},flush=True)
    add('Random picks',rng.random(Av.shape)); add('Simple: strongest 3 months',F['gain 63d'].values); add('Simple: highest MACD line',F['MACD line'].values); add('Simple: daytime strength',F['daytime 21d'].values); add('Simple: RSI',F['RSI'].values)
    add('Weighted formula (ridge)',wf(lambda:RidgeCV(np.logspace(0,5,8)))); add('Random forest',wf(lambda:RF(150,max_depth=6,min_samples_leaf=150,max_features=.3,n_jobs=2,random_state=0),True,2)); add('Boosted trees',wf(lambda:HGB(max_iter=120,learning_rate=.04,max_leaf_nodes=12,min_samples_leaf=200,l2_regularization=10,random_state=0),True)); add('Look-alike days (kNN)',wf(lambda:KNN(300,n_jobs=2),True,3)); add('Neural net',wf(lambda:MLPRegressor(hidden_layer_sizes=(16,),alpha=3,max_iter=60,early_stopping=True,random_state=0),False,2))
    # evolved rules: genetic search for products/sums of 2-3 ranked signals, fitness = training rank corr
    def evolve(t):
        tr=np.arange(126,t-6); X=np.nan_to_num(Xr[tr]); y=np.where(ok[tr],Yr[tr],np.nan); 
        def val(g,X): 
            a,b,c_,op=g; s=X[...,a[0]]*a[1]; u=X[...,b[0]]*b[1]; w=X[...,c_[0]]*c_[1]; return [s+u+w,np.minimum(s,u)+w*.5,np.maximum(s,u)+w*.5,s+u*(w>0)*2][op]
        def fit(g): s=np.where(np.isfinite(y),val(g,X),np.nan); s=s-np.nanmean(s,1,keepdims=True); yy=y-np.nanmean(y,1,keepdims=True); ic=np.nansum(s*yy,1)/np.sqrt(np.nansum(s*s,1)*np.nansum(yy*yy,1)+1e-12); return np.nanmean(ic)/np.nanstd(ic)
        rg=np.random.default_rng(t); one=lambda:(int(rg.integers(len(names))),int(rg.choice([-1,1]))); pop=[(one(),one(),one(),int(rg.integers(4))) for _ in range(60)]
        for _ in range(8):
            sc=sorted(((fit(g),k,g) for k,g in enumerate(pop)),reverse=True); top=[g for _,_,g in sc[:15]]; kids=[]
            while len(kids)<45:
                p,q=top[rg.integers(15)],top[rg.integers(15)]; k=[p[z] if rg.random()<.5 else q[z] for z in range(4)]; 
                if rg.random()<.4: k[int(rg.integers(3))]=one()
                kids.append(tuple(k))
            pop=top+kids
        return top[:5],val
    S=np.full(Av.shape,np.nan); evo=[]
    for t in range(start,len(dates),42):
        top,val=evolve(t); te=np.arange(t,min(t+42,len(dates))); S[te]=np.mean([val(g,np.nan_to_num(Xr[te])) for g in top],0); evo.append((dates[t],[(' & '.join((('' if z[1]>0 else 'low ')+names[z[0]]) for z in top[0][:3]))]))
    S[~np.isfinite(Cl.values)]=np.nan; add('Evolved rules (genetic)',S); print(evo)
    # bandit: follow whichever simple signal's top 10 did best over last 63 days
    sig={n:np.where(np.isfinite(Cl.values),Xr[:,:,k],np.nan) for k,n in enumerate(names)}; day={}
    for n,s in sig.items():
        for sg in(1,-1):
            z=np.full(len(dates),np.nan)
            for t in range(130,len(dates)-6):
                g=np.where(np.isfinite(s[t])&np.isfinite(Av[t]))[0]; 
                if len(g)>30: z[t]=Av[t,g[np.argsort(-sg*s[t,g])][:10]].mean()-Av[t,g].mean()
            day[n,sg]=z
    S=np.full(Av.shape,np.nan); ch=[]
    for t in range(start,len(dates)):
        best=sorted(day,key=lambda k:-np.nanmean(day[k][max(130,t-69):t-6]))[:3]; S[t]=np.nanmean([sg*sig[n][t] for n,sg in best],0); ch.append(best[0])
    add('Bandit (follow the hot signal)',S); print(pd.Series(ch).value_counts().head(5).to_dict())
    zz=lambda S:pd.DataFrame(S).rank(axis=1,pct=True).values
    add('Committee (all of the above models)',np.nanmean([zz(keep[k]) for k in('Weighted formula (ridge)','Random forest','Boosted trees','Look-alike days (kNN)','Neural net','Evolved rules (genetic)')],0))
    print(pd.DataFrame(res).T.round(2).to_string()); print('test from',dates[start])
    # what the models lean on
    from sklearn.inspection import permutation_importance
    i,j=rows(np.arange(126,len(dates)-40)); m=RF(150,max_depth=6,min_samples_leaf=150,max_features=.3,n_jobs=2,random_state=0).fit(feats(i,j)[::2],Yr[i,j][::2]); i,j=rows(np.arange(len(dates)-34,len(dates)-6)); print('forest leans on',[(names[k],round(float(m.feature_importances_[k]),3)) for k in np.argsort(-m.feature_importances_)[:10]])
    rd=RidgeCV(np.logspace(0,5,8)).fit(feats(*rows(np.arange(126,len(dates)-6))),Yr[rows(np.arange(126,len(dates)-6))]); print('formula',[(names[k],round(float(rd.coef_[k]),3)) for k in np.argsort(-abs(rd.coef_))[:10]])
    com=keep['Committee (all of the above models)'][-1]; o=np.argsort(-np.nan_to_num(com,nan=-9))[:12]; print('now',[(funds[k],th.iloc[k]) for k in o])
    R0=[port(rng.random(Av.shape))['total'] for _ in range(60)]; print('random: median %.0f best of 60 %.0f'%(np.median(R0),max(R0)))
    import pickle; pickle.dump(keep,open('keep.pkl','wb'))
