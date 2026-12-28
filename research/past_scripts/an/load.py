import pandas as pd,numpy as np,glob
R='/home/claude/ai-fund-tracker/'
fr=pd.read_csv(R+'funds.csv').set_index('ticker')
e=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(R+'data/market/etf/*.csv'))]).drop_duplicates(['date','symbol'],keep='last')
C=e.pivot(index='date',columns='symbol',values='close').sort_index()
V=e.pivot(index='date',columns='symbol',values='volume').sort_index()
C=C[C['SPY'].notna()]; V=V.reindex(C.index)
ev=pd.read_csv(R+'data/market/events.csv')
D=ev[ev.kind=='dividend'].pivot_table(index='date',columns='symbol',values='value',aggfunc='sum').reindex(index=C.index,columns=C.columns).fillna(0)
ret=(C+D)/C.shift(1)-1
funds=[f for f in fr.index if f in C]
