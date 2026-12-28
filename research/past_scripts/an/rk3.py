import pandas as pd,numpy as np,os,json,re
os.chdir('/home/claude/ai-fund-tracker'); H=pd.read_pickle('/tmp/H.pkl'); fr=pd.read_csv('funds.csv').set_index('ticker'); S=pd.read_csv('data/fund_stats.csv',low_memory=False); S=S[S.as_of>='2026-12-10']; so=S.pivot_table(index='fund',columns='as_of',values='shares_outstanding',aggfunc='last').ffill(axis=1)
H=H[(H.line_type=='stock')&H.security_id.notna()&H.shares.notna()]
a,b='2026-12-15','2026-12-23'; act=[f for f in fr.index if fr['style'][f]=='active']; o=[]
sp=pd.read_csv('data/market/events.csv'); print(sp.head(2).to_string())
for f in act:
    d=H[H.fund==f]; x=d[d.date==a].groupby('security_id').shares.sum(); y=d[d.date==b].groupby('security_id').shares.sum()
    if x.empty or y.empty: continue
    g=(so.loc[f,b]/so.loc[f,a]-1) if f in so.index and a in so.columns and b in so.columns else np.nan
    if not np.isfinite(g): g=0
    px=d[d.date==b].groupby('security_id').agg(p=('market_value_usd','sum'),w=('weight_pct','sum')); px2=d[d.date==a].groupby('security_id').agg(p=('market_value_usd','sum'),w=('weight_pct','sum'))
    med=np.median((y/x).dropna()) if len((y/x).dropna())>5 else 1+g
    for k in x.index.union(y.index):
        x0,y0=x.get(k,0),y.get(k,0); pr=(px.p.get(k,np.nan)/y0) if y0 else (px2.p.get(k,np.nan)/x0 if x0 else np.nan); q=x0*med; c=y0-q
        if q and y0/q in(2,3,4,5,10): continue
        o.append((f,fr.company[f],k,c*pr,c/q if q else 1 if y0 else 0,px.w.get(k,px2.w.get(k,0))))
D=pd.DataFrame(o,columns='f co k usd ch w'.split()); nm=H.sort_values('date').groupby('security_id').ticker.last(); D['tk']=D.k.map(nm)
C=D.groupby(['k','tk','co']).agg(usd=('usd','sum'),ch=('ch','max'),lo=('ch','min')).reset_index(); C['buy']=(C.usd>50000)&(C.ch>.02); C['sell']=(C.usd<-50000)&(C.lo<-.02)
Z=C.groupby(['k','tk']).agg(buy=('buy','sum'),sell=('sell','sum'),usd=('usd','sum')).reset_index(); Z['net']=Z.buy-Z.sell; Z=Z.sort_values(['net','usd'],ascending=False).reset_index(drop=True)
print(Z.head(15).to_string()); print('RKLB',Z[Z.tk.str.startswith('RKLB')].to_string(),'of',len(Z)); print(C[C.tk.str.startswith('RKLB')].to_string())
print(D[D.tk.str.startswith('RKLB')].to_string())
n=H[(H.fund=='NASA')]; p=n.pivot_table(index='ticker',columns='date',values='shares',aggfunc='sum'); w=n[n.date==b].set_index('ticker').weight_pct; print((p.assign(w=w)).sort_values('w',ascending=False).head(14).to_string()); print(so.loc['NASA'].to_dict())
m=open('docs/data/moves.json').read(); i=[x.start() for x in re.finditer('RKLB',m)]; print(len(i),m[max(0,i[0]-200):i[0]+700] if i else '')
al=json.load(open('docs/data/alerts.json')); print([x for x in re.findall(r'\{[^{}]*RKLB[^{}]*\}',json.dumps(al))][:6])
P=pd.read_csv('data/market/history/us_stocks_2y.csv.xz'); q=P[P.symbol.isin(['RKLB','LUNR','ASTS','RDW','FLY'])].pivot(index='date',columns='symbol',values='close').loc['2026-12-14':]; print(q)
