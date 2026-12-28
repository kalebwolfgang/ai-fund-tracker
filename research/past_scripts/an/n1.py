from load import *
import warnings; warnings.filterwarnings('ignore')
Op=e.pivot(index='date',columns='symbol',values='open').reindex(C.index)
old=[f for f in funds if C[f].first_valid_index()<='2024-12-31']
print('A. OVERNIGHT vs DAYTIME, 2 years (no costs)')
on=(Op+D)/C.shift(1)-1; dy=C/Op-1
for s in('SPY','QQQ','SMH','IGV','CIBR','BOTZ'): print('  ',s,'overnight %+.0f%% daytime %+.0f%% hold %+.0f%%'%tuple(((1+x[s].dropna()).prod()-1)*100 for x in(on,dy,ret)),'| overnight after 0.04%% round trip %+.0f%%'%(((1+on[s].dropna()-.0004).prod()-1)*100))
t=pd.Series({f:((1+on[f].dropna()).prod()-1)*100 for f in old}); u=pd.Series({f:((1+dy[f].dropna()).prod()-1)*100 for f in old}); print('   114 funds: median overnight %.0f%% daytime %.0f%%'%(t.median(),u.median()))
print('B. FUND SNAP-BACK vs its own twins (same theme), 2 years')
th=fr.theme.reindex(funds); liqf=(C*V)[funds].median()
R=ret[funds]; vix=C['^VIX'].ffill()
def fundrev(L,H,k=5,minT=4,mask=None,liq=0,sign=1,cost=0.0):
    p=(1+R.fillna(0)).cumprod().where(C[funds].notna()); out=[]
    for i in range(max(L,5),len(C)-H-1):
        if mask is not None and not mask(i): continue
        r=(p.iloc[i]/p.iloc[i-L]-1)[liqf>liq].dropna(); g=r.groupby(th.reindex(r.index)); r=r[g.transform('count')>=minT]; x=r-r.groupby(th.reindex(r.index)).transform('median')
        lo=(sign*x).nsmallest(k).index; f=(p.iloc[i+1+H]/p.iloc[i+1]-1)[r.index]; fx=f-f.groupby(th.reindex(f.index)).transform('median')
        out.append((C.index[i],fx[lo].mean()-cost,f[lo].mean()-cost,f.mean(),C.SPY.iloc[i+1+H]/C.SPY.iloc[i+1]-1,C.QQQ.iloc[i+1+H]/C.QQQ.iloc[i+1]-1,vix.iloc[i]))
    return pd.DataFrame(out,columns='d x r all spy qqq vix'.split())
def pr(n,z,H):
    tt=z.x.mean()/z.x.std()*(len(z)/H)**.5
    print('   %-34s n=%3d vs twins %+.2f%% (t %.1f) | raw %+.2f all %+.2f SPY %+.2f QQQ %+.2f | beat both %.0f%%'%(n,len(z),z.x.mean()*100,tt,z.r.mean()*100,z['all'].mean()*100,z.spy.mean()*100,z.qqq.mean()*100,((z.r>z.spy)&(z.r>z.qqq)).mean()*100))
for L in(1,3,5,10):
    for H in(1,5): pr(f'fell {L}d vs twins, hold {H}d',fundrev(L,H),H)
for sg,n in((1,'laggards'),(-1,'leaders')):
    z=fundrev(5,5,sign=sg); q=z.vix.quantile([1/3,2/3]).values
    pr(n+' 5/5 calm market',z[z.vix<=q[0]],5); pr(n+' 5/5 middle',z[(z.vix>q[0])&(z.vix<=q[1])],5); pr(n+' 5/5 fearful market VIX>%.0f'%q[1],z[z.vix>q[1]],5)
print('C. MARKET DIP RULES on QQQ, SPY: buy after fear')
for s in('SPY','QQQ','SMH'):
    r=C[s]; f5=r.shift(-6)/r.shift(-1)-1; j=(vix/vix.rolling(20).mean()); base=f5.mean()
    for n,m in(('VIX 20%+ above its month avg',j>1.2),('VIX low vs avg',j<.92),('down 3 days in a row',(ret[s]<0)&(ret[s].shift(1)<0)&(ret[s].shift(2)<0)),('new 20d high',r>=r.rolling(20).max())):
        x=f5[m].dropna(); print('   %-4s %-30s n=%3d next week %+.2f%% (usual %+.2f) up %.0f%%'%(s,n,len(x),x.mean()*100,base*100,(x>0).mean()*100))
print('D. CATEGORY rotation short term with VIX: worst category bounce'); 
cat=R.T.groupby(th).mean().T; cat=cat[[c for c in cat if (th[old]==c).sum()>=4]]; cp=(1+cat.fillna(0)).cumprod()
for L,H in((5,5),(21,5),(21,21),(63,21)):
    o=[]
    for i in range(L,len(cp)-H-1):
        s=cp.iloc[i]/cp.iloc[i-L]-1; f=cp.iloc[i+1+H]/cp.iloc[i+1]-1; o.append((f[s.nsmallest(2).index].mean()-f.mean(),f[s.nlargest(2).index].mean()-f.mean(),vix.iloc[i]))
    o=pd.DataFrame(o,columns=['w','b','v']); hi=o.v>o.v.quantile(2/3); n=(len(o)/H)**.5
    print('   past %2d next %2d: worst 2 %+.2f%% (t %.1f), best 2 %+.2f%% (t %.1f) | when fearful worst %+.2f best %+.2f'%(L,H,o.w.mean()*100,o.w.mean()/o.w.std()*n,o.b.mean()*100,o.b.mean()/o.b.std()*n,o.w[hi].mean()*100,o.b[hi].mean()*100))
print('E. PREMIUM: fund closes above/below what its holdings are worth')
s=pd.read_csv('/home/claude/ai-fund-tracker/data/fund_stats.csv'); s['nav']=pd.to_numeric(s.nav,errors='coerce'); N=s[s.nav>0].pivot_table(index='as_of',columns='fund',values='nav',aggfunc='last').reindex(C.index); us=[f for f in N if f in funds and N[f].notna().sum()>250 and fr.theme[f]!='China and Asia tech']
pm=(C[us]/N[us]-1); pm=pm.where(pm.abs()<.05); print('   funds',len(us),'typical size %.3f%%'%(pm.abs().stack().median()*100)); f1=(C[us].shift(-1)/C[us]-1); nx=N[us].shift(-1)/N[us]-1
z=pd.DataFrame({'p':pm.stack(),'f':(f1.sub(f1.mean(axis=1),axis=0)).stack()}).dropna(); 
for n,m in(('0.2%+ below',z.p<-.002),('0.2%+ above',z.p>.002)): print('   %s: next day vs others %+.3f%% (n=%d)'%(n,z.f[m].mean()*100,m.sum()))
print('F. CALMER QQQ: cut size when jumpy'); q=ret['QQQ'].dropna(); v=q.rolling(21).std().shift(1); w=(v.expanding(60).median()/v).clip(upper=1).fillna(1); m=q*w
for n,x in(('QQQ',q),('sized',m)): cc=(1+x).cumprod(); print('   ',n,'total %.0f%% worst drop %.0f%% return per risk %.2f'%((cc.iloc[-1]-1)*100,(cc/cc.cummax()-1).min()*100,x.mean()/x.std()*252**.5))
