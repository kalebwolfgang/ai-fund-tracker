# long NAV history: State Street + VanEck funds
from load import *
import warnings; warnings.filterwarnings('ignore')
s=pd.read_csv(R+'data/fund_stats.csv'); s=s[s.fund.map(fr.company).isin(['State Street','VanEck'])]
s['nav']=pd.to_numeric(s.nav,errors='coerce');s['so']=pd.to_numeric(s.shares_outstanding,errors='coerce')
N=s.pivot_table(index='as_of',columns='fund',values='nav',aggfunc='last').sort_index(); O=s.pivot_table(index='as_of',columns='fund',values='so',aggfunc='last').sort_index()
N=N[N['XLK'].notna()]; O=O.reindex(N.index); N=N.where(N>0); O=O.where(O>0)
r=N.pct_change(fill_method=None); print('nav jumps >20%',r.stack()[r.stack().abs()>.2].round(2).to_dict())
r=r.where(r.abs()<.3); f=np.log(O/O.shift(1)); print('share-count jumps >60%',f.stack()[f.stack().abs()>.6].round(2).to_dict())
f=f.where(f.abs()<.6).fillna(0)
g=(1+r.fillna(0)).cumprod().where(N.notna()); fwd=lambda H:g.shift(-H-1)/g.shift(-1)-1
print(N.index[0],N.index[-1],N.notna().sum(axis=1).iloc[[0,1500,2500,3500,-1]].tolist())
def spread(sig,H=21,start='2012',end='2027',q=1/3):
    F=fwd(H); res=[]
    for off in range(0,H,5):
        for d in N.index[off::H]:
            if not start<=d<end: continue
            x=pd.concat([sig.loc[d],F.loc[d]],axis=1).dropna()
            if len(x)<8: continue
            k=max(2,int(len(x)*q)); x.columns=['s','f']; x=x.sort_values('s')
            res.append((d,x.f.iloc[-k:].mean()-x.f.mean(),x.f.iloc[:k].mean()-x.f.mean()))
    z=pd.DataFrame(res); n=len(z)/len(range(0,H,5))
    return 'top %+.2f%%/mo (win %.0f%%, t %.1f)  bottom %+.2f%%/mo (t %.1f) n=%d'%(z[1].mean()*100,(z[1]>0).mean()*100,z[1].mean()/z[1].std()*n**.5,z[2].mean()*100,z[2].mean()/z[2].std()*n**.5,n)
for nm,a,b in(('2012-2018','2012','2019'),('2019-2024','2019','2025'),('2025-2026','2025','2027'),('all 2012+','2012','2027')):
    print('==',nm)
    for L in(21,63,126,252): print('  strength %3dd'%L,spread(g/g.shift(L)-1,start=a,end=b))
    for L in(5,21,63): print('  inflow   %3dd'%L,spread(f.rolling(L).sum().where(N.shift(L).notna()),start=a,end=b))
    m=(g/g.shift(63)-1).rank(axis=1,pct=True);fl=f.rolling(21).sum().where(N.shift(63).notna()).rank(axis=1,pct=True)
    print('  strong but money leaving',spread(m-fl,start=a,end=b)); print('  strong and money coming ',spread(m+fl,start=a,end=b))
