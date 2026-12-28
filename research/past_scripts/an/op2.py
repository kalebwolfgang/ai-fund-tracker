import json,pandas as pd,numpy as np,glob
T,th=pd.read_pickle('/home/claude/long/KB_T.pkl')[:2]
core='LITE COHR CIEN FN AAOI AXTI VIAV GLW TSEM'.split(); near='MRVL CRDO MTSI SMTC ANET ALAB AVGO'.split()
print('last day',T.index[-1],'missing',[t for t in core+near if t not in T.columns])
e=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('data/market/etf/*.csv'))]).drop_duplicates(['date','symbol'],keep='last'); C=e.pivot(index='date',columns='symbol',values='close').sort_index()
st=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('data/market/stocks/*.csv'))]) if glob.glob('data/market/stocks/*.csv') else None
print(st.columns.tolist() if st is not None else glob.glob('data/market/stocks/*')[:4])
spy=C.SPY.reindex(T.index); 
rows=[]
def r(s,k): s=s.dropna(); return round((s.iloc[-1]/s.iloc[-1-k]-1)*100) if len(s)>k else None
for t in core+near:
    s=T[t].dropna(); y=s[s.index<='2025-12-31'].iloc[-1]; x=s.rolling(50).mean().iloc[-1]; x2=s.rolling(200).mean().iloc[-1]; R=(s/spy.reindex(s.index)); pk=s[s.index>'2026'].idxmax(); lo=s[s.index>pk].min()
    rows.append([t,round((s.iloc[-1]/s.iloc[0]-1)*100),round((s.iloc[-1]/y-1)*100),r(s,126),r(s,63),r(s,21),r(s,5),pk,round((s.iloc[-1]/s.max()-1)*100),(round((lo/s.max()-1)*100) if lo==lo else None),s.iloc[-1]>x,s.iloc[-1]>x2])
print(pd.DataFrame(rows,columns='t 2yr ytd 6mo 3mo 1mo 5d peak offpk worst >50 >200'.split()).to_string(index=False))
q=C.LYTE.dropna(); print('LYTE',q.index[0],q.iloc[0],'last',q.index[-1],q.iloc[-1],'high',q.idxmax(),q.max(),'low',q.idxmin(),q.min(),'r5,21,63',r(q,5),r(q,21),r(q,63),'SPY',r(spy,5),r(spy,21),r(spy,63),r(spy,126),'SPY ytd',round((spy.iloc[-1]/spy[spy.index<='2025-12-31'].iloc[-1]-1)*100))
B=(1+T[core].pct_change(fill_method=None).mean(axis=1).fillna(0)).cumprod(); m=B.groupby([d[:7] for d in B.index]).last().pct_change()*100; ms=spy.groupby([d[:7] for d in spy.index]).last().pct_change()*100
print(pd.DataFrame({'optics':m,'spy':ms}).round(0).T.to_string())
rr=B/spy; print('basket peak',B.idxmax(),'now vs peak',round((B.iloc[-1]/B.max()-1)*100),'above 50/100/200:',[bool(B.iloc[-1]>B.rolling(k).mean().iloc[-1]) for k in(50,100,200)],'ratio above 50/100/200',[bool(rr.iloc[-1]>rr.rolling(k).mean().iloc[-1]) for k in(50,100,200)])
lo=B[B.index<'2025-06'].idxmin(); print('low',lo,'x%.1f to peak, x%.1f to now'%(B.max()/B[lo],B.iloc[-1]/B[lo]), 'ytd %.0f%%'%((B.iloc[-1]/B[B.index<='2025-12-31'].iloc[-1]-1)*100))
on=rr>rr.rolling(100).mean(); on[:100]=False
ch=on.astype(int).diff().fillna(0); print('100d line flips',[(d,'ON' if v>0 else 'OFF',round(B[d]/B[lo],2),round((B.iloc[-1]/B[d]-1)*100)) for d,v in ch[ch!=0].items()])
mc=lambda s:s.ewm(span=12,adjust=False).mean()-s.ewm(span=26,adjust=False).mean(); a=mc(B); g=a.ewm(span=9,adjust=False).mean(); x=((a>g)!=(a>g).shift()); print('MACD now',round((a/B).iloc[-1]*100,2),'signal',round((g/B).iloc[-1]*100,2)); print('last crosses',[(d,'buy' if a[d]>g[d] else 'sell','below zero' if a[d]<0 else 'above zero') for d in x[x].index[-8:]])
pd.to_pickle((B,spy,core),'/tmp/opt.pkl')
