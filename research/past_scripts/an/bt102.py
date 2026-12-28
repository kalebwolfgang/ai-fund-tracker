# longer test: month prices from SEC filings, late 2019 to mid 2026, same topics and main stocks
import sys,os,json,pandas as pd,numpy as np
sys.path.insert(0,'/home/claude/topics'); os.chdir('/home/claude/topics'); from fin import F
H='/home/claude/ai-fund-tracker/data/sec_funds/'; p=pd.read_csv(H+'prices.csv.xz'); st=pd.read_csv(H+'stocks.csv.xz'); sp=pd.read_csv(H+'splits.csv.xz')
tk=st.sort_values('last').drop_duplicates('ticker',keep='last').set_index('ticker').k
W=p[p.d.str[-2:].astype(int)>=27].assign(m=lambda x:x.d.str[:7]).pivot_table(index='m',columns='k',values='p',aggfunc='last')
print(W.shape,W.index[0],W.index[-1],'filled per month',W.notna().sum(axis=1).iloc[::12].tolist())
for r in sp.itertuples():
    if r.k in W: W.loc[W.index<r.d[:7],r.k]=W.loc[W.index<r.d[:7],r.k]/r.x if r.x>0 else np.nan
W=W.ffill(limit=2); R=(W/W.shift(1)-1).clip(-.7,1.5)
A=pd.read_pickle('/home/claude/long/A.pkl'); m=A[1].copy(); m.index=pd.to_datetime(A[0].index.astype(str)); q=pd.read_pickle('/home/claude/long/E.pkl').SPY; q.index=pd.to_datetime(q.index); q=q.pct_change().dropna(); m=pd.concat([m[m.index>='2019-01-01'],q[q.index>m.index[-1]]]); bm=(np.log1p(m).groupby(m.index.strftime('%Y-%m')).sum()).pipe(np.expm1).reindex(R.index); print('market total',(1+bm).prod(),'missing',int(bm.isna().sum()))
X=pd.DataFrame({n:R[[tk[t] for t in f['main'] if t in tk.index and tk[t] in R]].mean(axis=1).where(R[[tk[t] for t in f['main'] if t in tk.index and tk[t] in R]].notna().sum(axis=1)>=2) for n,f in F.items()}).iloc[1:]; bm=bm.iloc[1:]
print('topics with data',X.notna().sum(axis=1).iloc[[0,12,24,48,-1]].tolist())
e=np.log1p(X).sub(np.log1p(bm),axis=0); Q=e.fillna(0).cumsum(); 
sig={'ahead of SPY over 6 months and still over 3':(Q-Q.shift(6)>.05)&(Q-Q.shift(3)>0),'ahead over 3 months':(Q-Q.shift(3)>.05),'top 20 topics over 6 months':((Q-Q.shift(6)).rank(axis=1,ascending=False)<=20)}
for h in(1,3,6):
    f=np.exp(np.log1p(X).rolling(h).sum().shift(-h))-1; fb=np.exp(np.log1p(bm).rolling(h).sum().shift(-h))-1
    for k,s in sig.items():
        s=s&X.notna(); on=f.where(s).mean(axis=1); al=f.mean(axis=1); of=f.where(~s).mean(axis=1); z=pd.DataFrame({'on':on,'all':al,'off':of,'spy':fb}).iloc[6:].dropna(); x=z.on-z['all']; y=z.index.str[:4]; w=(f.where(s).sub(fb,axis=0)>0).where(s&f.notna()); 
        print(h,'mo',k,'n',len(z),'on %.1f all %.1f off %.1f spy %.1f'%tuple(z.mean()*100),'| on-all %.1f t %.1f'%(x.mean()*100,x.mean()/x.std()*(len(x)/h)**.5),'| on beats SPY %.0f%% any topic %.0f%%'%(np.nanmean(w.values.astype(float))*100,np.nanmean((f.sub(fb,axis=0)>0).where(f.notna()).values.astype(float))*100),'era: to 2022 %.1f, 2023-24 %.1f, 2025-26 %.1f'%tuple((x[(y>=a)&(y<=b)].mean()*100) for a,b in(('2019','2022'),('2023','2024'),('2025','2026'))),'by year',(x.groupby(y).mean()*100).round(1).to_dict())

# big trends in the long set: topics that beat the market by 40+ points in some 12-month stretch; simple rule turn-ons
s=sig['ahead over 3 months']&(Q-Q.shift(6)>.05)&X.notna(); f6=np.exp(np.log1p(X).rolling(6).sum().shift(-6))-1; b6=np.exp(np.log1p(bm).rolling(6).sum().shift(-6))-1; new=s&~s.shift(1).fillna(False)&~s.shift(2).fillna(False); g=f6.where(new).sub(b6,axis=0).stack().dropna(); al=f6.sub(b6,axis=0).stack().dropna(); am=f6.sub(f6.mean(axis=1),axis=0); g2=am.where(new).stack().dropna(); print('fresh turn-ons',len(g),'beat market 6mo %.0f%% avg %.1f median %.1f | any topic %.0f%% avg %.1f | beat average topic %.0f%% avg %.1f'%((g>0).mean()*100,g.mean()*100,g.median()*100,(al>0).mean()*100,al.mean()*100,(g2>0).mean()*100,g2.mean()*100),'20+ ahead %.0f%% vs %.0f%%; 20+ behind %.0f%% vs %.0f%%'%((g>.2).mean()*100,(al>.2).mean()*100,(g<-.2).mean()*100,(al<-.2).mean()*100))
