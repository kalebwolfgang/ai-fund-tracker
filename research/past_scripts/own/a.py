import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
D='/home/claude/ai-fund-tracker/data/sec_funds/'
M=pd.read_csv(D+'moves.csv.xz',dtype={'k':str}); P=pd.read_csv(D+'prices.csv.xz',dtype={'k':str}); S=pd.read_csv(D+'stocks.csv.xz',dtype=str); SP=pd.read_csv(D+'splits.csv.xz',dtype={'k':str}); Rp=pd.read_csv(D+'reports.csv.xz')
print(Rp.pivot(index='mon',columns='kind',values='reports').iloc[[2,5,11,23,35,47,59,71,-3,-2,-1]])
P['m']=P.d.str[:7]; px=P.sort_values('d').groupby(['m','k']).p.last().unstack(); px.index=pd.PeriodIndex(px.index,freq='M'); px=px.sort_index()
print(px.shape,px.index.min(),px.index.max(),'stocks priced/month',px.notna().sum(axis=1).iloc[[3,20,40,60,-3,-2,-1]].tolist())
# splits: do prices need adjusting?
for t in ('NVDA','AVGO','WMT'):
    k=S[S.ticker==t].k.iloc[0]; print(t,px[k].dropna().iloc[-30:].round(1).tolist()[:30],SP[SP.k==k].values.tolist())
print(S[S.name.str.contains('SPDR S&P 500|S&P 500 ETF',na=False)].head(8).to_string())
