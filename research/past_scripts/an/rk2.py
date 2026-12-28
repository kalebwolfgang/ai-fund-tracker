import pandas as pd,numpy as np,os
os.chdir('/home/claude/ai-fund-tracker'); H=pd.read_pickle('/tmp/H.pkl'); fr=pd.read_csv('funds.csv').set_index('ticker'); S=pd.read_csv('data/fund_stats.csv',low_memory=False); S=S[S.as_of>='2026-12-10']; so=S.pivot_table(index='fund',columns='as_of',values='shares_outstanding',aggfunc='last')
k=H.name.str.contains('ROCKET LAB',case=False,na=False)|H.ticker.isin(['RKLB','RKLB US']); ir=H.name.str.contains('IRIDIUM',case=False,na=False)
R=H[k].pivot_table(index='fund',columns='date',values='shares',aggfunc='sum'); I=H[ir].pivot_table(index='fund',columns='date',values='shares',aggfunc='sum'); W=H[k].pivot_table(index='fund',columns='date',values='weight_pct',aggfunc='sum')
o=[]
for f in R.index:
    if f in('XTL','HAIL','SNSR'): a=0.
    else: a=R.loc[f,'2026-12-15']
    e=R.loc[f].reindex(['2026-12-18','2026-12-23']).dropna(); 
    b=R.loc[f,'2026-12-23']; b=0. if np.isnan(b) else b
    i=I.loc[f].dropna().iloc[-1] if f in I.index else 0; g=so.loc[f].dropna() if f in so.index else pd.Series(dtype=float); fl=(g[g.index<='2026-12-23'].iloc[-1]/g[g.index<='2026-12-15'].iloc[-1]-1) if (g.index<='2026-12-15').any() else 0
    conv=i*.4; flow=a*fl; o.append((f,fr.company[f],fr['style'][f],a,b,b-a,conv,flow,b-a-conv-flow,fl*100,W.loc[f].get('2026-12-15'),W.loc[f].get('2026-12-23')))
D=pd.DataFrame(o,columns='fund co style before after change swap money chose flow% w0 w1'.split()).sort_values('chose'); print(D.round(1).to_string()); t=D[['before','after','change','swap','money','chose']].sum(); print(t.round(0).to_dict(), 'active funds',D[D['style']=='active'][['before','change','swap','money','chose']].sum().round(0).to_dict())
print('buyers by choice >1%',(D.chose>.01*D.before.clip(lower=1)).sum(),'sellers',(D.chose<-.01*D.before.clip(lower=1)).sum())
for f in('data/paper/signals.csv','data/paper/baskets.csv','data/paper/combos.csv'):
    x=pd.read_csv(f,dtype=str); m=x[x.apply(lambda r:'RKLB' in ' '.join(map(str,r.values)),axis=1)]; print(f,len(m)); print(m.head(8).to_string()[:2500])
