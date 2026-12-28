from load import *
import warnings; warnings.filterwarnings('ignore')
O_=e.pivot(index='date',columns='symbol',values='open').reindex(C.index)[funds].values; H_=e.pivot(index='date',columns='symbol',values='high').reindex(C.index)[funds].values; L_=e.pivot(index='date',columns='symbol',values='low').reindex(C.index)[funds].values; Cv=C[funds].values; Dv=D[funds].values
th=fr.theme.reindex(funds).values; gr=(1+ret[funds].fillna(0)).cumprod().where(C[funds].notna()).values; spy=C['SPY'].values; qqq=C['QQQ'].values
vol=ret[funds].rolling(21).std().values
def picks(i):
    r=pd.Series(gr[i]/gr[i-5]-1,index=range(len(funds))).dropna(); t=pd.Series(th[r.index],index=r.index); n=r.groupby(t).transform('count'); x=(r-r.groupby(t).transform('median'))[n>=4]; return x.nsmallest(5).index.tolist()
PK={i:picks(i) for i in range(21,len(C)-2)}
def trade(j,b,hold,tp=None,sl=None,unit='pct',trail=None,back=None):
    """bought at close of day b. returns (ret, days). Stops checked on the day's low/high; if both hit the same day assume the stop hit first; gaps fill at the open."""
    p=Cv[b,j]; k=1.0 if unit=='pct' else vol[b,j]; s=p*(1-sl*k) if sl else None; t=p*(1+tp*k) if tp else None; top=p; div=0
    for d in range(b+1,min(b+hold,len(Cv)-1)+1):
        if np.isnan(Cv[d,j]): return np.nan,0
        div+=Dv[d,j]
        if trail: s=top*(1-trail*k)
        if s and L_[d,j]<=s: return (min(O_[d,j],s)+div)/p-1,d-b
        if t and H_[d,j]>=t: return (max(O_[d,j],t)+div)/p-1,d-b
        if back and gr[d,j]/gr[b-1-5,j] is not None:
            pass
        top=max(top,Cv[d,j])
    d=min(b+hold,len(Cv)-1); return (Cv[d,j]+div)/p-1,d-b
def run(hold,**k):
    R=[];Dd=[];S=[];Q=[];W=[]
    for i,pk in PK.items():
        b=i+1
        if b+hold>=len(Cv): continue
        z=[trade(j,b,hold,**k) for j in pk]; r=np.array([a for a,_ in z]); dd=np.array([x for _,x in z]); R.append(np.nanmean(r)); Dd.append(np.nanmean(dd)); W.append(np.nanmin(r)); S.append(np.mean([spy[b+x]/spy[b]-1 for x in dd if x])); Q.append(np.mean([qqq[b+x]/qqq[b]-1 for x in dd if x]))
    R,Dd,S,Q=map(np.array,(R,Dd,S,Q)); return dict(ret=R.mean()*100,days=Dd.mean(),perday=R.mean()/Dd.mean()*100,vs_spy=(R-S).mean()*100,vs_spy_perday=(R-S).mean()/Dd.mean()*100,vs_qqq=(R-Q).mean()*100,win=(R>0).mean()*100,bad5=np.percentile(R,5)*100,worst=R.min()*100,n=len(R))
rows={}
for h in(1,2,3,5,7,10,15,21): rows[f'hold {h}']=run(h)
print('HOLD LENGTH, Twin Funds 2 years'); print(pd.DataFrame(rows).T.round(3).to_string())
rows={'5d no exit':run(5),'10d no exit':run(10)}
for h in(5,10):
    for sl in(.03,.05,.08,.10): rows[f'{h}d stop {sl:.0%}']=run(h,sl=sl)
    for tp in(.03,.05,.08,.10): rows[f'{h}d take {tp:.0%}']=run(h,tp=tp)
    for tp,sl in((.05,.05),(.10,.05),(.05,.10),(.08,.08)): rows[f'{h}d take {tp:.0%} stop {sl:.0%}']=run(h,tp=tp,sl=sl)
    rows[f'{h}d trail 5%']=run(h,trail=.05); rows[f'{h}d trail 8%']=run(h,trail=.08)
    for a in(2,3,4): rows[f'{h}d stop {a}x daily swing']=run(h,sl=a,unit='v'); 
    for a in(2,3,4): rows[f'{h}d take {a}x daily swing']=run(h,tp=a,unit='v')
    rows[f'{h}d take 3x stop 3x']=run(h,tp=3,sl=3,unit='v')
print('EXITS, Twin Funds 2 years'); print(pd.DataFrame(rows).T.round(3).to_string())
