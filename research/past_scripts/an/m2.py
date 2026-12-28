from m1 import *
# LITE vs MRVL co-movement, LITE and CIBR stats
s=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(R+'data/market/stocks/*.csv'))]); q=s[s.symbol.isin(['LITE','MRVL','COHR','CRWD','PANW'])].drop_duplicates(['date','symbol'],keep='last').pivot(index='date',columns='symbol',values='close'); print(q.round(2).to_string()); r=q.pct_change(fill_method=None); print(r.corr().round(2).to_string()); print((q.LITE/q.MRVL).round(3).to_dict())
