import lzma,glob,pickle,numpy as np,pandas as pd,warnings,sys; warnings.filterwarnings('ignore')
D=[]
for f in sorted(glob.glob('px8_*.csv.xz')): D.append(pd.read_csv(f,header=None,names='s d o h l c v div'.split(),dtype={'s':str},na_values=['None'],keep_default_na=False))
D=pd.concat(D); D['div']=pd.to_numeric(D['div'],errors='coerce').fillna(0); D=D.drop_duplicates(['s','d']); print(len(D),D.s.nunique(),D.d.min(),D.d.max())
C=D.pivot(index='d',columns='s',values='c').astype(float); H=D.pivot(index='d',columns='s',values='h').astype(float); V=D.pivot(index='d',columns='s',values='v').astype(float); X=D.pivot(index='d',columns='s',values='div').fillna(0)
cal=C.index[C['SPY'].notna()]; C,H,V,X=[q.loc[cal] for q in(C,H,V,X)]
R=(C+X)/C.ffill(limit=5).shift(1)-1
bad=(R.abs()>1.5); print('odd jumps',int(bad.sum().sum())); R=R.mask(bad)
pickle.dump((list(cal),list(C.columns),C.values.astype(np.float32),H.values.astype(np.float32),V.values.astype(np.float32),R.values.astype(np.float32)),open('px.pkl','wb'),protocol=5); print(C.shape)
# match each SEC stock to its ticker by monthly moves
px,L,spy,O,MV=pickle.load(open('/home/claude/own/o.pkl','rb')); s=pd.read_csv('/home/claude/ai-fund-tracker/data/sec_funds/stocks.csv.xz').set_index('k')
lv=(1+R.fillna(0)).cumprod().where(C.notna()); m=pd.PeriodIndex([d[:7] for d in cal],freq='M'); me=lv.groupby(m).last(); mr=np.log(me/me.shift(1))
own=O['theme']; ks=[k for k in own.columns if (own[k]>=1).any()]; ok={}; why=dict(notick=0,nomatch=0)
for k in ks:
    t=str(s.ticker.get(k)).replace('/','-').replace('.','-')
    if t not in mr: why['notick']+=1; continue
    a=pd.concat([mr[t].reindex(px.index),L[k]],axis=1).dropna()
    if len(a)>=4 and (a.iloc[:,0]-a.iloc[:,1]).abs().median()<.02 or 1<=len(a)<4 and (a.iloc[:,0]-a.iloc[:,1]).abs().max()<.03: ok[k]=t
    else: why['nomatch']+=1
print('theme stocks',len(ks),'matched',len(ok),why)
us=[k for k in ks if len(str(s.ticker.get(k)))<=5 and str(s.ticker.get(k)).isalpha()]
for p in('2020-01','2021-06','2023-01','2025-01','2026-06'): q=[k for k in us if own.loc[p,k]>=1]; print(p,'US-looking theme owned',len(q),'have daily prices %.0f%%'%(np.mean([k in ok for k in q])*100))
pickle.dump(ok,open('match.pkl','wb'))
