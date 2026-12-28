import pandas as pd,numpy as np,pickle,json,glob
B,spy,core=pd.read_pickle('/tmp/opt.pkl'); end=B.index[-1]
C=pd.concat([pd.read_csv(f) for f in sorted(glob.glob('data/market/etf/*.csv'))]).drop_duplicates(['date','symbol'],keep='last').pivot(index='date',columns='symbol',values='close').sort_index()
T=pd.read_pickle('/home/claude/long/KB_T.pkl')[0]
def buy(d): i=B.index[B.index>=d][0]; j=min(B.index.get_loc(i)+1,len(B)-1); return j
lo=B['2025-04-04']; pk=B.max(); print('peak',B.idxmax())
for d,l in (('2025-07-10','vote on'),('2025-12-03','MarketBeat'),('2026-03-02','Nvidia $4B'),('2026-04-02','Bloomberg shiny objects'),('2026-08-06','LYTE launch'),('2026-08-13','Bloomberg momentum'),('2026-10-09','Bloomberg sold out'),('2026-11-02','Marvell deal')):
    j=buy(d); print(l,d,'up from low %.0f%%'%((B[B.index[j-1]]/lo-1)*100),'to peak %.0f%%'%((B.iloc[j:].max()/B.iloc[j]-1)*100),'to now %.0f%%'%((B[end]/B.iloc[j]-1)*100),'SPY %.0f%%'%((spy[end]/spy.iloc[j]-1)*100),'LITE %.0f%%'%((T.LITE.iloc[-1]/T.LITE.iloc[j]-1)*100),'COHR %.0f%%'%((T.COHR.iloc[-1]/T.COHR.iloc[j]-1)*100))
j=buy('2025-07-10');k=buy('2026-10-23'); k2=buy('2026-07-02'); print('vote trade %.0f%% SPY %.0f%%; to Jul 2 line exit %.0f%%'%((B.iloc[k]/B.iloc[j]-1)*100,(spy.iloc[k]/spy.iloc[j]-1)*100,(B.iloc[k2]/B.iloc[j]-1)*100))
lw=B[B.index>'2026-06-02'].idxmin(); print('low since',lw,'%.0f%% off peak'%((B[lw]/pk-1)*100),'bounce %.0f%%'%((B[end]/B[lw]-1)*100),'dec 17-24 %.0f%%'%((B[end]/B['2026-12-17']-1)*100))
r=B/spy
for w in(50,100,200): print(w,'price needs %.0f%%'%((B.rolling(w).mean().iloc[-1]/B.iloc[-1]-1)*100),'vs SPY needs %.0f%%'%((r.rolling(w).mean().iloc[-1]/r.iloc[-1]-1)*100))
# where line would be in ~4,8 weeks if flat
for n in(10,20,30,40): x=pd.concat([r,pd.Series([r.iloc[-1]]*n)]); print('flat',n,'days: needs %.0f%%'%((x.rolling(100).mean().iloc[-1]/r.iloc[-1]-1)*100),end=' ')
print(); print('LYTE since launch %.0f%%'%((C.LYTE.dropna().iloc[-1]/C.LYTE.dropna().iloc[0]-1)*100),'SPY same %.0f%%'%((spy[end]/spy[C.LYTE.dropna().index[0]]-1)*100))
# equal weight without top winners
for drop in(['LITE','AXTI'],):
    q=[t for t in core if t not in drop]; b=(1+T[q].pct_change(fill_method=None).mean(axis=1).fillna(0)).cumprod(); print('without',drop,'peak x%.1f'%(b.max()/b['2025-04-04']),'off peak %.0f%%'%((b[end]/b.max()-1)*100))
A=pickle.load(open('/home/claude/long/A.pkl','rb')); X=A[0]; m=A[1].copy(); m.index=X.index; P=(1+X.fillna(0)).cumprod().where(X.notna()); M=(1+m).cumprod(); y=(P.shift(-252)/P-1).sub(M.shift(-252)/M-1,axis=0); z=y.iloc[::21].stack().dropna(); print('any industry any time beats market in 12mo %.0f%%'%((z>0).mean()*100),'median %.1f'%(z.median()*100))
src=open('/home/claude/an/op3.py').read(); exec(src[:src.index("q=R[(R.s0")]); px={t:None for t in core}
R['act']=R.fund.map(fr['style'])=='active'; W={}
for s in S:
    if s['ticker'] in('LITE','COHR','CIEN','FN','AAOI','AXTI','VIAV','GLW','TSEM','MRVL','CRDO','MTSI','SMTC'): W[s['ticker']]=s['price']
R['usd']=[(a-b*(1+f/100))*W.get(t,np.nan)/1e6 for a,b,f,t in zip(R.s1,R.s0,R.fundsize,R.stock)]
a=R[R.act&((R.s1>0)|(R.s0>0))].copy(); print(a[(a.own.abs()>=2)|(a.s0==0)|(a.s1==0)].sort_values('usd')[['stock','fund','co','own','usd','w','d0','d1']].round(1).to_string(index=False)); print('active holders by stock',a[a.s1>0].groupby('stock').co.nunique().to_dict()); print(a.groupby('stock').usd.sum().round(1).to_dict(), 'all funds',R.groupby('stock').usd.sum().round(1).to_dict())
