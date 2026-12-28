from load import *
import warnings; warnings.filterwarnings('ignore')
print(C.index[0],C.index[-1],len(C))
big=ret[funds].stack(); print('daily moves over 25%:',big[big.abs()>.25].to_dict())
old=[f for f in funds if C[f].first_valid_index()<='2024-12-31']; print(len(old))
gr=(1+ret.fillna(0)).cumprod()
tot=lambda s:(gr[s].iloc[-1]-1)*100
print('2y: SPY %.0f QQQ %.0f SMH %.0f'%(tot('SPY'),tot('QQQ'),tot('SMH')))
t=pd.Series({f:tot(f) for f in old}).sort_values(); print('fund median %.0f mean %.0f; share beating SPY %.2f QQQ %.2f'%(t.median(),t.mean(),(t>tot('SPY')).mean(),(t>tot('QQQ')).mean())); print(t.tail(10).round().to_dict()); print(t.head(6).round().to_dict())
o=fr.loc[old]; print(t.groupby(o['style'].fillna('rules')).agg(['median','count']).round()); print(t.groupby(o['theme']).agg(['median','count']).round().sort_values('median'))
# rotation: every 21 days, rank by past L-day return, hold top K; trade at next day's close (1-day delay)
def rot(L,K,H=21,uni=old,sign=1,off=0,start=126):
    r=ret[uni]; past=gr[uni]/gr[uni].shift(L)-1; pos=[];out=[];w=None
    idx=range(start+off,len(C)-1)
    pr=[];pick=None
    for i in idx:
        if (i-start-off)%H==0:
            s=past.iloc[i].where(C[uni].iloc[i].notna()).dropna(); new=list((sign*s).nlargest(K).index); nxt=new; at=i+1
        # new picks earn from day at+1
        if pick is None: pick=None
        if i>=at and nxt is not None: pick=nxt; nxt=None
        pr.append((C.index[i+1], r.iloc[i+1][pick].mean() if pick else np.nan))
    return pd.Series(dict(pr)).dropna()
def stats(s):
    q=ret['QQQ'].reindex(s.index);p=ret['SPY'].reindex(s.index);b=ret[old].reindex(s.index).mean(axis=1)
    m=np.arange(len(s))//21; f=lambda x:(1+x).groupby(m).prod()-1
    k=f(s.reset_index(drop=True)) ; fq=f(q.reset_index(drop=True)); fp=f(p.reset_index(drop=True)); fb=f(b.reset_index(drop=True))
    c=(1+s).cumprod(); 
    return dict(tot=(c.iloc[-1]-1)*100,spy=((1+p).prod()-1)*100,qqq=((1+q).prod()-1)*100,all=((1+b).prod()-1)*100,beatSPY=(k>fp).mean(),beatQQQ=(k>fq).mean(),beatboth=((k>fp)&(k>fq)).mean(),beatAll=(k>fb).mean(),dd=(c/c.cummax()-1).min()*100,sharpe=s.mean()/s.std()*252**.5,n=len(k))
rows=[]
for sign in(1,-1):
  for L in(5,21,63,126):
    for K in(1,3,5,10,20):
        z=[stats(rot(L,K,off=o_,sign=sign)) for o_ in(0,5,10,15)]
        rows.append(dict(sign=sign,L=L,K=K,**pd.DataFrame(z).mean().round(2)))
print(pd.DataFrame(rows).to_string())
