import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('s2.py').read().split('A=pd.Series(True')[0])
ids=P.columns; d0='2026-12-15'; a=h[(h.d==d0)&h.act]; O=a.groupby('security_id').co.nunique().reindex(ids).fillna(0); held=pd.Series(ids.isin(h[h.d==d0].security_id.unique()),index=ids)
raw=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(R+'data/market/stocks/*.csv'))]).drop_duplicates(['date','id'],keep='last')
pv=lambda c:raw.pivot(index='date',columns='id',values=c).reindex(index=P.index,columns=ids)
Hi,Lo,Cl,Vo=[pv(c) for c in('high','low','close','volume')]
us=pd.Series(ids.isin(raw[raw.currency=='USD'].id.unique()),index=ids); U=held&us&(P.notna().sum()>=len(P)-2)
print('days',len(P),P.index[0],P.index[-1],'US held stocks',U.sum(),'held by 2+ managers',(U&(O>=2)).sum())
r=P.pct_change(fill_method=None); up=r.clip(lower=0); dn=-r.clip(upper=0)
rng=(Hi-Lo)/Cl; ci=(Cl-Lo)/(Hi-Lo).replace(0,np.nan); dvv=Cl*Vo
def rsi(n): u=up.rolling(n).mean();d=dn.rolling(n).mean(); return 100*u/(u+d)
L=5
G={'5-day gain':P/P.shift(5)-1,'3-day gain':P/P.shift(3)-1,'1-day gain':r,'closes near the day high (5d)':ci.rolling(5).mean(),'closed near high yesterday':ci,'swing size (5d)':rng.rolling(5).mean(),'biggest single day (5d)':r.rolling(5).max(),'worst single day (5d)':r.rolling(5).min(),
'quick RSI (3d)':rsi(3),'volume vs usual':np.log(Vo.rolling(2).mean()/Vo.rolling(8,min_periods=6).median()),'volume on up days minus down days':(np.sign(r)*Vo).rolling(5).sum()/Vo.rolling(5).sum(),
'range shrinking (coiling)':-(rng.rolling(2).mean()/rng.rolling(7).mean()),'days up of last 5':(r>0).rolling(5).sum(),'hidden buying (closes high while price falls)':ci.rolling(5).mean().rank(axis=1,pct=True)-(P/P.shift(5)-1).rank(axis=1,pct=True),
'money traded (size)':np.log(dvv.rolling(5).median()),'price impact (thin trading)':np.log((r.abs()/dvv).rolling(5).mean()),'managers holding it':pd.DataFrame(np.tile(O.values,(len(P),1)),index=P.index,columns=ids)}
r_=r
cat=th; uc=[c for c in ids if U[c]]
def fwd(i,H): 
    f=P.iloc[i+1+H]/P.iloc[i+1]-1; return f
def tst(X,H,mask=U):
    o=[]
    for i in range(7,len(P)-H-1):
        f=fwd(i,H)[mask]; f=f-f.groupby(cat.reindex(f.index)).transform('median'); f=f.clip(f.quantile(.01),f.quantile(.99)); x=X.iloc[i][mask]; k=x.notna()&f.notna()
        if k.sum()<60: continue
        q=x[k].rank(pct=True,method='first'); ff=f[k]; o.append((P.index[i+1],q.corr(ff.rank()),(ff[q>.8].mean()-ff.mean())*100,(ff[q<=.2].mean()-ff.mean())*100))
    return pd.DataFrame(o,columns='d ic top bot'.split())
for nm,mask in(('ALL US HELD',U),('2+ MANAGERS',U&(O>=2))):
    for H in(5,):
        t=[]
        for n,X in G.items():
            z=tst(X,H,mask); k=len(z)//2; t.append((n,len(z),z.ic.mean(),(z.ic>0).sum(),z.top.mean(),z.bot.mean(),z.ic[:k].mean(),z.ic[k:].mean()))
        print(nm,'hold',H); print(pd.DataFrame(t,columns='signal starts ic days+ top20 bottom20 ic_1st ic_2nd'.split()).round(3).sort_values('ic').to_string(index=False))
# algorithms: train on starts whose result is finished before the test start
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor,HistGradientBoostingRegressor
H=5; M=U; feat=[pd.DataFrame(X).loc[:,M].rank(axis=1,pct=True).fillna(.5) for n,X in G.items()]; col=np.array(uc)
def fw(i): 
    f=fwd(i,H)[M]; return (f-f.groupby(cat.reindex(f.index)).transform('median')).clip(-.2,.2)
XX={i:np.column_stack([f.iloc[i].values for f in feat]) for i in range(7,len(P))}; YY={i:fw(i).rank(pct=True).fillna(.5).values-.5 for i in range(7,len(P)-H-1)}
out={}
for i in range(7+H+1,len(P)-H-1):
    tr=[j for j in range(7,i-H)]
    if not tr: continue
    A=np.vstack([XX[j] for j in tr]);B=np.concatenate([YY[j] for j in tr]); f=fwd(i,H)[M]; pf=fw(i); spy=C.SPY[P.index[i+1+H]]/C.SPY[P.index[i+1]]-1; q_=C.QQQ[P.index[i+1+H]]/C.QQQ[P.index[i+1]]-1
    for n,m in(('Weighted formula',Ridge(50)),('Random forest',RandomForestRegressor(150,min_samples_leaf=40,n_jobs=2,random_state=0)),('Boosted trees',HistGradientBoostingRegressor(max_iter=60,max_depth=3,min_samples_leaf=60,random_state=0))):
        s=m.fit(A,B).predict(XX[i]); pk=col[np.argsort(-s)[:20]]; out.setdefault(n,[]).append((P.index[i+1],f[pk].mean(),spy,q_,pf[pk].mean(),f.mean()))
for n,o in out.items():
    z=pd.DataFrame(o); print('%-18s starts %d (%s to %s) picks %+.2f SPY %+.2f QQQ %+.2f all stocks %+.2f | vs category %+.2f | beat both %d'%(n,len(z),z[0].iloc[0],z[0].iloc[-1],*[z[c].mean()*100 for c in(1,2,3,5,4)],((z[1]>z[2])&(z[1]>z[3])).sum()))
