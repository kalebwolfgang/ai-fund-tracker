# builds blocks: each = 3 years of group returns, groups chosen from data before the traded year
import sys,os; os.chdir('/home/claude/long'); sys.path.insert(0,'/home/claude/long')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    src=open('v1.py').read(); src=src[:src.index("beds={")]; exec(src)
import warnings; warnings.filterwarnings('ignore')
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
from multiprocessing import Pool
def vote(X,m,start):
    n=len(X); lab=X.index; Y=X.copy(); Y.index=range(20000101,20000101+n); mm_=pd.Series(m.values,Y.index); pad=pd.DataFrame(0.,index=[90000000+i for i in range(8)],columns=Y.columns); Y=pd.concat([Y.fillna(0),pad]); mm_=pd.concat([mm_,pd.Series(0.,index=pad.index)])
    c,x,R,z,L,xs=defs(Y,mm_,0); out={}
    for o in range(5):
        B=Bed(Y,mm_,c,x,R,z,[(0,99999999)],start=start,off=o); V=held(B,L,xs,[])
        for d,v in zip(B.d,V):
            if d<90000000: out[int(d)]=v
    V=pd.DataFrame(out,index=Y.columns).T.sort_index().reindex(Y.index[:n]); V.index=lab; return V.rolling(5,min_periods=1).mean()
def groups(R,m,k):
    W=R.clip(-.15,.15); W=W.sub(m.values,axis=0).fillna(0); Z=W.values-W.values.mean(0); Z/=np.sqrt((Z**2).sum(0))+1e-12; C=Z.T@Z; D=np.sqrt(np.clip((1-C)/2,0,1)); np.fill_diagonal(D,0); cl=fcluster(linkage(squareform(D,checks=False),'ward'),k,'maxclust'); g=[[c for c,q in zip(W.columns,cl) if q==j] for j in np.unique(cl)]; return [x for x in g if len(x)>=3]
def job(a):
    kind,y=a
    if kind=='IND':
        X=A[0]; m=mA; i=np.where((X.index>=y*10000)&(X.index<(y+1)*10000))[0]
        if len(i)<100: return None
        s=max(0,i[0]-504); Y=X.iloc[s:i[-1]+1]; Y=Y.loc[:,Y.notna().all()]; Y=Y.fillna(0); mk=m.loc[Y.index]
    else:
        P=pd.read_pickle('SP.pkl')[0] if kind=='SP' else pd.read_csv('skf/datasets/nasdaq_dataset.csv.gz',index_col=0)
        if P.index.dtype.kind not in 'iu': P.index=[int(str(d)[:10].replace('-','')) for d in P.index]
        P=P[P.index>=(y-3)*10000]
        i=np.where((P.index>=y*10000)&(P.index<(y+1)*10000))[0]
        if len(i)<60 or i[0]<300: return None
        s=max(0,i[0]-504); Q=P.iloc[s:i[-1]+1]; b=i[0]-s; ok=Q.iloc[b-260:b].notna().all()&(Q.iloc[b-1]>(1 if kind=='SP' else 3)); Q=Q.loc[:,ok]; r=Q.pct_change(fill_method=None); r=r.where(r.abs()<1.0)
        if r.shape[1]<120: return None
        mk=r.clip(-.3,.3).mean(axis=1).fillna(0) if kind=='NQ' else None
        cap=mA.reindex(r.index); mk=cap if cap.notna().mean()>.95 else mk; mk=mk.fillna(0)
        g=groups(r.iloc[b-252:b],mk.iloc[b-252:b],62 if r.shape[1]>300 else 45); Y=pd.DataFrame({j:r[x].mean(axis=1) for j,x in enumerate(g)}).fillna(0)
    b=int((Y.index<y*10000).sum()); V=vote(Y,mk,126 if b>300 else 100); return kind,y,b,Y,mk,V
if __name__=='__main__':
    J=[('SP',y) for y in range(1977,2016)]+[('NQ',y) for y in range(2019,2024)]+[('IND',y) for y in range(1930,2026)]
    import time; t=time.time(); 
    with Pool(2) as p: o=[x for x in p.imap(job,J,chunksize=2) if x is not None]
    pickle.dump(o,open('/tmp/swb.pkl','wb')); print(len(o),'blocks',round(time.time()-t),'s'); print({k:(sum(x[0]==k for x in o),[x[3].shape[1] for x in o if x[0]==k][::8]) for k in('SP','NQ','IND')})
