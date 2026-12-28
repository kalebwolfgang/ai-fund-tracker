from f1 import *
live=set(pd.read_csv('/home/claude/ai-fund-tracker/data/labels/trend_stocks.csv').us_ticker.dropna())
def teams2(cut,lag=3):
    ii=np.clip(mo-lag-months[0].ordinal,0,len(months)-1); wide=np.nan_to_num(pd.DataFrame(np.where(U,np.log1p(mx)[ii],np.nan)).rank(axis=1,pct=True).values-.5)>=cut; ra=lambda x:np.nan_to_num(pd.DataFrame(np.where(U&wide,x,np.nan)).rank(axis=1,pct=True).values-.5); f=lambda s:rk(np.where(wide,s,-9)); return [f(SIG+NEW/2),f(NEW),f(sum(ra(x[ii]) for x in sig4))]
for c in(-.1,0,.1,.2): p=account(teams2(c)); show(f'only the most owned {50-c*100:.0f}%',p); print('     ',years(p))
