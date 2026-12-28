from m1 import *
from sklearn.linear_model import RidgeCV
from sklearn.ensemble import HistGradientBoostingRegressor as HGB, RandomForestRegressor as RF
from sklearn.neighbors import KNeighborsRegressor as KNN
import time
def frame(name): return e.pivot(index='date',columns='symbol',values=name).reindex(C.index)[funds]
Op,Hi,Lo=frame('open'),frame('high'),frame('low'); P=(1+ret[funds].fillna(0)).cumprod().where(C[funds].notna()); Cl=C[funds]; Vo=V[funds].astype(float); I=ind(P); th=fr.theme.reindex(funds)
r=ret[funds]; F={}
for L in(1,3,5,10,21,63,126): F[f'gain {L}d']=P/P.shift(L)-1
F['swing size']=r.rolling(21).std(); F['swing change']=r.rolling(5).std()/r.rolling(42).std()
F['RSI']=I['rsi']; F['MACD line']=I['m']; F['MACD gap']=I['h']; F['vs 50-day avg']=P/I['ma50']-1; F['vs 200-day avg']=P/I['ma200']-1; F['from 1y high']=P/I['hi']-1; F['from 1y low']=P/I['lo']-1
F['volume jump']=Vo.rolling(5).mean()/Vo.rolling(63).mean(); F['volume today']=Vo/Vo.rolling(21).mean()
F['close in day range']=((Cl-Lo)/(Hi-Lo)).where(Hi>Lo); F['close in range 5d']=F['close in day range'].rolling(5).mean(); F['day range size']=((Hi-Lo)/Cl)/((Hi-Lo)/Cl).rolling(21).mean()
on=Op/Cl.shift(1)-1; dy=Cl/Op-1; F['overnight 21d']=on.rolling(21).sum(); F['daytime 21d']=dy.rolling(21).sum(); F['gap today']=on
F['biggest day 21d']=r.rolling(21).max(); F['worst day 21d']=r.rolling(21).min(); F['up days 10d']=(r>0).rolling(10).mean(); F['down streak']=(r<0).astype(float).groupby((r>=0).cumsum().stack().unstack() if False else None).cumsum() if False else (r<0).rolling(4).sum()
F['smoothness 63d']=(P/P.shift(63)-1).abs()/r.abs().rolling(63).sum(); F['usd traded']=np.log((Cl*Vo).rolling(21).median())
tm=lambda X:X.T.groupby(th).transform('mean').T
F['category gain 5d']=tm(F['gain 5d']); F['category gain 21d']=tm(F['gain 21d']); F['category gain 63d']=tm(F['gain 63d']); F['vs category 5d']=F['gain 5d']-tm(F['gain 5d']); F['vs category 21d']=F['gain 21d']-tm(F['gain 21d'])
beta=r.rolling(63).cov(ret['SPY']).div(ret['SPY'].rolling(63).var(),axis=0); F['market sensitivity']=beta
A=P.shift(-6)/P.shift(-1)-1; B=P.shift(-22)/P.shift(-1)-1
if __name__=='__main__':
    print(len(F),'signals'); half=C.index[len(C)//2+30]; print('split at',half)
    # 1. every signal alone: found in year 1, does it hold in year 2?
    rows=[]
    for n,X in F.items():
        for hn,T_,H in(('week',A,5),('month',B,21)):
            ic=X.rank(axis=1).corrwith(T_.rank(axis=1),axis=1).where((X.notna()&T_.notna()).sum(axis=1)>50).dropna(); a,b=ic[ic.index<half],ic[ic.index>=half]
            if len(a)<30: a=ic.iloc[:0]
            t=lambda z:z.mean()/z.std()*(len(z)/H)**.5 if len(z)>H*2 else np.nan
            q=X.rank(axis=1,pct=True); sp=(T_.where(q>.8).mean(axis=1)-T_.where(q<.2).mean(axis=1)); rows.append((n,hn,ic.mean(),t(ic),a.mean() if len(a) else np.nan,t(a),b.mean(),t(b),sp.mean()*100))
    z=pd.DataFrame(rows,columns='signal hold ic t ic1 t1 ic2 t2 top_minus_bottom'.split()); z['same sign']=np.sign(z.ic1)==np.sign(z.ic2)
    for hn in('week','month'): print(hn); y=z[z.hold==hn]; print(y.reindex(y.t.abs().sort_values(ascending=False).index).head(14).round(3).to_string(index=False)); y=y.dropna(subset=['ic1']); print('signals that kept direction in year 2: %d of %d; corr of year1 vs year2 strength %.2f'%(y['same sign'].sum(),len(y),y.ic1.corr(y.ic2)))
