import pickle,numpy as np,pandas as pd,warnings,time,sys; warnings.filterwarnings('ignore'); sys.path[:0]=['/home/claude/ai-fund-tracker','/home/claude/news']
from collector import trends as T; from scipy.cluster.hierarchy import linkage,fcluster; from scipy.spatial.distance import squareform
back=lambda x,k:np.concatenate([np.full((k,)+x.shape[1:],np.nan),x[:-k]]); mean=T._mean
KEY='score fits l21 l63 l126 l252 swing g200 g50 off63 brspy medlead vol volr smooth macdh'.split()
def feats(r,sp,members=None,sub=None):
    N,m=r.shape; r=r.copy(); r[0]=0; s0=sp.copy(); s0[0]=0; f={}; s,fit,_=T.score(r,s0); f['score'],f['fits']=s,fit.astype(float); ld=np.cumsum(np.log1p(r)-np.log1p(s0)[:,None],0); lp=np.cumsum(np.log1p(r),0); ln,pr=np.exp(ld),np.exp(lp)
    for k in(21,63,126,252): f[f'l{k}']=ld-back(ld,k)
    f['g50'],f['g200']=ln/mean(ln,50)-1,ln/mean(ln,200)-1; dl=np.diff(ld,axis=0,prepend=0); dp=np.diff(lp,axis=0,prepend=0); rs=lambda x,k:pd.DataFrame(x).rolling(k,min_periods=k*3//4).std().values
    f['swing']=f['l126']/(rs(dl,126)*126**.5); f['vol']=rs(dp,21); f['volr']=f['vol']/rs(dp,126); f['off63']=pr/pd.DataFrame(pr).rolling(63,min_periods=40).max().values-1; f['smooth']=pd.DataFrame((dl>0).astype(float)).rolling(63).mean().values
    md=T._ema(pr,12)-T._ema(pr,26); f['macdh']=(md-T._ema(md,9))/pr; f['brspy']=np.full((N,m),np.nan); f['medlead']=np.full((N,m),np.nan)
    if members is not None:
        cs=np.cumsum(np.log1p(s0))
        for j,ix in enumerate(members): x=np.cumsum(np.log1p(np.nan_to_num(np.clip(sub[:,ix],-.5,1))),0); f['brspy'][:,j]=((x-back(x,21)-(cs-back(cs,21))[:,None])>0).mean(1); f['medlead'][:,j]=np.median(x-back(x,63),1)-(cs-back(cs,63))
    return f
if __name__=='__main__':
    # A. 49 industries since 1926 (one fixed list)
    B=pickle.load(open('/tmp/swb.pkl','rb')); I=sorted([x for x in B if x[0]=='IND'],key=lambda x:x[1]); X=pd.concat([x[3].iloc[x[2]:] for x in I]); M=pd.concat([x[4].iloc[x[2]:] for x in I]); X=X[~X.index.duplicated()]; M=M[~M.index.duplicated()]; r=X.fillna(0).values; t=time.time(); f=feats(r,M.values); live=X.notna().values
    pickle.dump(dict(kind='IND',cal=list(X.index),F={k:f[k].T[:, :].astype(np.float32) for k in KEY},live=live.T,LV=np.cumprod(1+r,0),SP=np.cumprod(1+M.values),q0=np.array([0]),first=np.array([0,r.shape[1]]),MEM=np.arange(r.shape[1])[:,None].astype(np.int32)),open('old_IND.pkl','wb'),protocol=5); print('IND',r.shape,round(time.time()-t))
    # B. S&P stocks 1970-2015, groups remade every quarter from the year before
    P,_=pickle.load(open('/home/claude/long/SP.pkl','rb')); mk=M.reindex(P.index); P=P[P.index>=19680101]; mk=mk.reindex(P.index).fillna(0).values; R=P.pct_change(fill_method=None).where(lambda x:x.abs()<.8).values; cal=np.array(P.index); n=len(cal); W=520; HB=330
    q=[i for i in range(400,n) if cal[i]//100!=cal[i-1]//100 and cal[i]//100%100 in(1,4,7,10)]; G=[];FF=[];first=[0]; t=time.time(); q=[i for i in q if (np.isfinite(R[i-252:i]).sum(0)>=245).sum()>=100]; print('SP from',cal[q[0]],len(q))
    for i in q:
        a=R[i-252:i]; ok=np.where(np.isfinite(a).sum(0)>=245)[0]; z=np.nan_to_num(np.clip(a[:,ok],-.15,.15))-mk[i-252:i,None]; z=(z-z.mean(0))/(z.std(0)+1e-9); d=np.sqrt(np.clip((1-z.T@z/len(z))/2,0,1)); np.fill_diagonal(d,0); lab=fcluster(linkage(squareform(d,checks=False),'ward'),max(12,len(ok)//8),'maxclust'); gs=[ok[lab==g] for g in np.unique(lab) if (lab==g).sum()>=4]
        s,e=max(0,i-HB),min(n,i+W); sub=R[s:e]; r=np.stack([np.nanmean(np.where(np.isfinite(sub[:,g]),np.clip(sub[:,g],-.5,1),np.nan),1) for g in gs],1); r=np.nan_to_num(r); f=feats(r,mk[s:e],gs,sub); L=min(W,e-(i-1)); o=np.full((len(KEY),len(gs),W),np.nan,np.float32)
        for k_,k in enumerate(KEY): o[k_,:,:L]=f[k][i-1-s:i-1-s+L].T
        FF.append(o); G+=gs; first.append(len(G))
    F=np.concatenate(FF,1); mx=max(map(len,G)); MEM=np.full((len(G),mx),-1,np.int32); 
    for j,g in enumerate(G): MEM[j,:len(g)]=g
    pickle.dump(dict(kind='SP',cal=list(cal),F={k:F[i] for i,k in enumerate(KEY)},live=None,LV=np.cumprod(1+np.nan_to_num(R),0),SP=np.cumprod(1+mk),q0=np.array(q)-1,first=np.array(first),MEM=MEM),open('old_SP.pkl','wb'),protocol=5); print('SP',F.shape,len(q),round(time.time()-t))
