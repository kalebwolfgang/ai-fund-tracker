import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from f1 import *
s=pd.read_csv(R+'data/fund_stats.csv'); s=s[s.fund.map(fr.company).isin(['State Street','VanEck'])]; s['nav']=pd.to_numeric(s.nav,errors='coerce'); N=s[s.nav>0].pivot_table(index='as_of',columns='fund',values='nav',aggfunc='last').sort_index(); N=N[N['XLK'].notna()]; g=N.pct_change(fill_method=None); g=g.where(g.abs()<.3); NN=(1+g.fillna(0)).cumprod().where(N.notna()); q=NN.values; ix=list(NN.columns).index('XLK')
print('funds',[(c,N[c].first_valid_index(),fr.theme.get(c) if 'theme' in fr else '') for c in N.columns])
print('SPY in NAV history?', 'SPY' in N.columns, 'dates',N.index[0],N.index[-1])
def run(LB=63,VW=21,K=4,H=21,cost=.001,off=0,start=1500,detail=False,rand=None):
    X=((NN/NN.shift(LB)-1)/g.rolling(VW).std()).values; o=[];prev=set()
    for t in range(start+off,len(NN)-H-1,H):
        k=np.where(np.isfinite(X[t])&np.isfinite(q[t+1])&np.isfinite(q[t+1+H]))[0]
        if len(k)<8: continue
        pk=list(rand.choice(k,K,replace=False)) if rand is not None else list(k[np.argsort(-X[t][k])][:K]); f=q[t+1+H]/q[t+1]-1; o.append((f[pk].mean()-cost*len(set(pk)-prev)/K,f[k].mean(),f[ix],t)); prev=set(pk)
    o=np.array(o); y=len(o)*H/252; c=[(np.prod(1+o[:,j])**(1/y)-1)*100 for j in(0,1,2)]; d=o[:,0]-o[:,1]; r=(*c,d.mean()/d.std()*len(d)**.5)
    return (r,o) if detail else r
print('start date',N.index[1500])
for LB in(42,63,126,189):
  for VW in(21,63):
    for K in(2,4,6): 
        z=np.array([run(LB,VW,K,off=o) for o in(0,5,10,15)]).mean(0); print('look back',LB,'swing',VW,'pick',K,'| picks %.1f all %.1f XLK %.1f t %.1f'%tuple(z))
r,o=run(detail=True); d=pd.DataFrame(o,columns=['p','a','x','t']); d['y']=[NN.index[int(t)][:4] for t in d.t]; print(d.groupby('y')[['p','a','x']].apply(lambda v:((1+v).prod()-1)*100).round(1).to_string())
rg=np.random.default_rng(3); L=[run(rand=rg)[0] for _ in range(300)]; print('random 4 funds: median %.1f, 95th %.1f, max %.1f; rule %.1f'%(np.median(L),np.percentile(L,95),max(L),r[0]))
# single stocks, one month
import glob,os
print('files',[os.path.basename(p) for p in glob.glob(R+'data/*.csv')])
