"""Prices 1999-2012 from three open sets (QSTK, Kaggle copy, big movers), returns with wrong ticks out, dollar volume, tech or not."""
import pandas as pd,numpy as np,glob,os,pickle,warnings; warnings.filterwarnings('ignore')
A='/tmp/quantsoftware/quantsoftwaretoolkit/QSTK/QSData/Yahoo/'; K='/tmp/101story/studyml/TimeseriesTutorial/stock-data/Stocks/'; Bm='/tmp/willhjw/big_movers/collected_stocks/'
f=pd.read_csv('../../data/long/funds_1999.csv'); spy=f[f.etf=='SPY'].set_index('day'); DAYS=[d for d in spy.index if '1999-01-04'<=d<='2012-12-31']; ix=pd.Index(DAYS)
def rd(p,dc,cc,adj=None):
    try: x=pd.read_csv(p,usecols=lambda c:c in(dc,cc,'Volume',adj))
    except Exception: return None
    if len(x)<250 or cc not in x: return None
    x=x.drop_duplicates(dc).set_index(x.columns[0] if x.columns[0]==dc else dc); x.index=x.index.astype(str).str[:10]; return x.reindex(ix).apply(pd.to_numeric,errors='coerce')
P,V,SRC={}, {}, {}
for p in glob.glob(K+'*.us.txt'):
    s=os.path.basename(p)[:-7].upper()
    if os.path.getsize(p)<5000 or '-' in s or '_' in s: continue
    x=rd(p,'Date','Close')
    if x is None or x.Close.notna().sum()<300: continue
    P[s]=x.Close.values; V[s]=(x.Close*x.Volume).values; SRC[s]='K'
nk=len(P)
for p in glob.glob(A+'*.csv'):
    s=os.path.basename(p)[:-4]
    if s.startswith('ML4T') or s.startswith('$') or s in P: continue
    x=rd(p,'Date','Close','Adj Close')
    if x is None or 'Adj Close' not in x: continue
    P[s]=x['Adj Close'].values; V[s]=(x.Close*x.Volume).values; SRC[s]='Q'
nq=len(P)-nk
E_=set(os.path.basename(p)[:-7].upper() for p in glob.glob(K.replace('Stocks','ETFs')+'*.txt'))|{'SPY','QQQ','GLD','SLV','IYR','SDS','DIA','IWM'}
for s in list(P):
    if s in E_: P.pop(s),V.pop(s)
for a in ('GOOGL','AABA','BBRY','RIMM','LEHMQ_'): P.pop(a,None),V.pop(a,None)     # second names of GOOG, YHOO, BB
for p in []:   # the third set is a list of BIG MOVERS, picked because they moved: left out
    s=os.path.basename(p)[:-4]
    if s in P: continue
    x=rd(p,'DateTime','Close')
    if x is None or x.Close.notna().sum()<300: continue
    P[s]=x.Close.values; V[s]=(x.Close*x.Volume).values; SRC[s]='M'
print('stocks: Kaggle',nk,'QSTK more',nq,'movers more',len(P)-nk-nq)
S=np.array(sorted(P)); X=np.array([P[s] for s in S]).T; DV=np.array([V[s] for s in S]).T
# one of two names of the same company
lr=pd.DataFrame(np.log(X)).diff().values; v0=np.nanmedian(np.where(np.isfinite(DV),DV,np.nan),0); o_=np.argsort(-np.nan_to_num(v0))[:2500]; a_=np.nan_to_num(lr[-900:,o_]); a_=(a_-a_.mean(0))/np.maximum(a_.std(0),1e-9); C_=a_.T@a_/900; drop=set()
for i in range(len(o_)):
    if o_[i] in drop: continue
    for k in np.flatnonzero(C_[i,i+1:]>.985)+i+1: drop.add(o_[k])
print('double names left out',[S[j] for j in list(drop)[:40]],len(drop)); kp=np.array([j not in drop for j in range(len(S))]); S,X,DV=S[kp],X[:,kp],DV[:,kp]
co=pd.read_csv('../../data/long/companies.csv',dtype=str); by={}
for r in co.sort_values('last').itertuples():
    for q in set(str(r.symbols).split())|{str(r.symbol)}: by[q]=(r.cik,int(float(r.sic)) if str(r.sic)!='nan' else 0,r.name if hasattr(r,'name') else '')
hand={'RIMM':3661,'BBRY':3661,'BB':3661,'YHOO':7370,'AABA':7370,'STP':3674,'SINA':7370,'SOHU':7370,'NTES':7370,'BIDU':7370,'FDRY':3576,'NSM':3674,'JAVA':7370,'PALM':3570,'NOVL':7372,'EDS':7374,'LU':3661,'TLAB':3661,'NT':3661,'SCMR':3661,'PMCS':3674,'AMCC':3674,'VTSS':3674,'SGI':3571,'MFE':7372,'QLGC':3674,'YHOO':7370,'DELL':3571,'ALTR':3674,'LSI':3674,'NVLS':3559,'BMC':7372,'CPWR':7372,'CTXS':7372,'MOLX':3678}
SIC=np.array([by.get(s,(None,hand.get(s,0)))[1] or hand.get(s,0) for s in S]); CIK=np.array([str(by.get(s,('',0))[0]) for s in S])
o=open('../../research/own_etf.py').read(); exec(o[o.index("def sector(s):"):o.index("def finer(")]); TE=np.array([sector(int(q))=='XLK' if q else False for q in SIC])
r=np.full(X.shape,0.,np.float32); has=np.isfinite(X)
for j in range(X.shape[1]):
    i=np.flatnonzero(has[:,j]); l=np.diff(np.log(np.maximum(X[i,j],1e-9)))
    for u in np.flatnonzero(np.abs(l)>.4):
        for v in range(u+1,min(u+7,len(l))):
            if abs(l[u]+l[v])<.3*abs(l[u]): l[u]=l[v]=0; break
    if SRC[S[j]]=='M':              # not put right for splits: exact whole jumps are splits
        for u in np.flatnonzero(np.abs(l)>.3):
            for m in(1.5,2,3,4,5,10):
                if abs(-l[u]-np.log(m))<.04 or abs(l[u]-np.log(m))<.02 and m>=5: l[u]=0
    l=np.where(l>1.1,0,l); l=np.where((np.diff(i)>20),0,l); r[i[1:],j]=np.expm1(np.maximum(l,-3))
last=np.array([np.flatnonzero(has[:,j])[-1] for j in range(len(S))]); first=np.array([np.flatnonzero(has[:,j])[0] for j in range(len(S))])
sp=(spy.close+spy.dividend.fillna(0)).reindex(ix)/spy.close.reindex(ix).shift(1)-1; q=f[f.etf=='QQQ'].set_index('day'); xk=f[f.etf=='XLK'].set_index('day'); g=lambda z:((z.close+z.dividend.fillna(0)).reindex(ix)/z.close.reindex(ix).shift(1)-1).fillna(0).values
dv=pd.DataFrame(np.where(np.isfinite(DV),DV,np.nan)).rolling(63,min_periods=30).median().values.astype(np.float32)
pickle.dump(dict(S=S,DAYS=np.array(DAYS),R=r,has=has,PX=X.astype(np.float32),DV=dv,SIC=SIC,CIK=CIK,TE=TE,last=last,first=first,SPY=sp.fillna(0).values,QQQ=g(q),XLK=g(xk),SRC=np.array([SRC[s] for s in S])),open('/tmp/boom/oldpx.pkl','wb'),4)
for y in('2000-06-01','2002-06-03','2005-06-01','2008-06-02','2011-06-01'):
    t=DAYS.index(y); v=np.nan_to_num(dv[t]); u=np.argsort(-v)[:1000]; te=np.argsort(-np.where(TE,v,0))[:100]; print(y,'priced',int(has[t].sum()),'of the 1000: known kind',round((SIC[u]>0).mean(),2),'tech',int(TE[u].sum()),'| 100th tech $m a day',round(v[te[-1]]/1e6,1),'| top',list(S[te[:12]]),'| unknown kind, biggest',list(S[[j for j in u if SIC[j]==0][:12]]),'| die by 2012',int((last[u]<len(DAYS)-60).sum()))
