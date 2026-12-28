from k9b import *
R=P.pct_change(fill_method=None).where(lambda x:x.abs()<.8).values; cal=list(P.index); mk=M.reindex(P.index).fillna(0).values; g=pd.read_csv('gold.csv'); g.columns=['d','p']; g=g.set_index(g.d.str[:7]).p.astype(float).pct_change()
o,st,ew=run(R,mk,cal,20,3,.10); mth=np.array([f"{c//10000}-{c//100%100:02d}" for c in cal]); f=lambda x:pd.Series(np.log1p(x[st+1:])).groupby(mth[st+1:]).sum().pipe(np.expm1); rule=f(o.mean(0)); m=f(mk); e=f(ew); G=g.reindex(rule.index).fillna(0); print(rule.index[0],rule.index[-1])
def q(x,a,b): x=x[(x.index>=a)&(x.index<=b)]; c=(1+x).cumprod(); return ((c.iloc[-1])**(12/len(x))-1)*100,x.mean()/x.std()*12**.5,(c/c.cummax().clip(lower=1)-1).min()*100
for a,b in(('1980','1989-12'),('1990','1999-12'),('2000','2009-12'),('2010','2015-12'),('1980','2015-12')):
    print(a,b,' '.join(f"{n}: {q(x,a,b)[0]:.0f}%/yr rr {q(x,a,b)[1]:.2f} drop {q(x,a,b)[2]:.0f} |" for n,x in(('market',m),('average stock',e),('rule',rule),('rule+10% gold',.9*rule+.1*G),('rule+20% gold',.8*rule+.2*G),('gold',G))))
