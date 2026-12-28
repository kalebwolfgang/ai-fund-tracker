import pandas as pd,glob,os,numpy as np,sys
os.chdir('/home/claude/ai-fund-tracker'); pd.set_option('display.width',250); pd.set_option('display.max_rows',400)
L=[]
for f in glob.glob('data/holdings/*/*.csv'):
    d=pd.read_csv(f,dtype={'security_id':str,'ticker':str},low_memory=False); d['date']=os.path.basename(f)[:10]; L.append(d)
H=pd.concat(L,ignore_index=True); H.to_pickle('/tmp/H.pkl'); fr=pd.read_csv('funds.csv').set_index('ticker')
S=pd.read_csv('data/fund_stats.csv',low_memory=False); S=S[S.as_of>='2026-12-10']
dates=sorted(H.date.unique()); print(dates,H.fund.nunique()); print(H.groupby('date').fund.nunique().to_dict())
r=H[H.name.str.contains('ROCKET LAB|IRIDIUM',case=False,na=False)|H.ticker.isin(['RKLB','IRDM'])]
print(r.groupby(['ticker','security_id','name']).size())
r=r.assign(k=np.where(r.name.str.contains('IRID',case=False)|(r.ticker=='IRDM'),'IRDM','RKLB'))
for k in('RKLB','IRDM'):
    p=r[r.k==k].pivot_table(index='fund',columns='date',values='shares',aggfunc='sum'); p['w']=r[r.k==k].groupby('fund').weight_pct.last(); p.insert(0,'co',fr.company.reindex(p.index)); p.insert(1,'style',fr['style'].reindex(p.index)); p.insert(2,'theme',fr.theme.reindex(p.index)); print('\n',k); print(p.sort_values('w',ascending=False).round(2).to_string())
