import sys,os; os.chdir('/home/claude/ai-fund-tracker'); sys.path.insert(0,'.')
import pandas as pd,numpy as np,pickle
from collections import defaultdict
from collector import combos,site_data,market
def grab(all_dates,builds,funds,stats,known,slim=None,px=None,traded=None): grab.x=(all_dates,builds,funds,known); raise SystemExit
combos.build=grab
try: site_data.build()
except SystemExit: pass
dates,B,F,known=grab.x; sy=market.symbols_by_id()
PX=pd.read_csv('data/market/history/us_stocks_2y.csv.xz'); C=PX.pivot(index='date',columns='symbol',values='close').loc['2026-12-14':]
bm={t:pd.read_csv(f'data/benchmarks/{t}.csv').set_index('date').nav for t in('SPY','QQQ')}; E=pd.DataFrame(market.total_returns({'SPY','QQQ'})).sort_index(); print(E.loc['2026-12-15':].round(2).to_string()); print('days',list(C.index))
def rank(d1,lo):   # managers' choices from file at/just after lo to d1; swaps, mergers and new money taken out
    usd,co,sell=defaultdict(float),defaultdict(set),defaultdict(set)
    for f in B.managers:
        ds=[x for x in B.dates[f] if lo<=x<=d1]
        if len(ds)<2: continue
        r=B.window(f,ds[-1],len(ds)-1)
        if not r: continue
        for k,x in r['bought'].items():
            usd[k]+=x['usd']; 
            if x['pts']>=.1: co[k].add(F[f]['company'])
        for k,x in r['sold'].items():
            usd[k]-=x['usd']
            if x['pts']>=.1: sell[k].add(F[f]['company'])
    return usd,co,sell
H=pickle.load(open('/tmp/H.pkl','rb')); H=H[(H.line_type=='stock')&H.shares.notna()]
def allf(d1,d0):  # every fund, raw share change
    a=H[H.date==d0].groupby(['fund','security_id']).shares.sum(); b=H[H.date==d1].groupby(['fund','security_id']).shares.sum(); fs=set(a.index.get_level_values(0))&set(b.index.get_level_values(0)); a,b=[x[x.index.get_level_values(0).isin(fs)] for x in(a,b)]; return b.sub(a,fill_value=0).groupby('security_id').sum()
ret=lambda s,a,b:(C.loc[b,s]/C.loc[a,s]-1)*100; er=lambda t,a,b:(E.loc[b,t]/E.loc[a,t]-1)*100
def show(lab,ks,buy,end):
    o=[]
    for k in ks:
        s=sy.get(k); 
        if s in C and np.isfinite(C.loc[buy,s]): o.append((s,round(ret(s,buy,end),1)))
    print(f'  {lab}',o[:6]); return o
end='2026-12-24'; print('\nWEEK Dec 15-18, bought at Dec 21 close, to',end,'SPY %.1f QQQ %.1f'%(er('SPY','2026-12-21',end),er('QQQ','2026-12-21',end)))
u,c,s=rank('2026-12-18','2026-12-15'); us=lambda k:sy.get(k) in C.columns
late=[(f,known.get((f,'2026-12-18'))) for f in B.managers if (known.get((f,'2026-12-18')) or '')>'2026-12-21T20:30']; print('manager files that came after the buy:',len(late),late[:4])
T1=show('managers, most dollars',[k for k in sorted(u,key=lambda k:-u[k]) if us(k)][:6],'2026-12-21',end); print('     $M',[round(u[k]/1e6,1) for k in sorted(u,key=lambda k:-u[k]) if us(k)][:6])
net=lambda k:(len(c[k])-len(s[k]),u[k]); show('managers, most companies',[k for k in sorted(c,key=net,reverse=True) if us(k)][:6],'2026-12-21',end); print('     co',[(len(c[k]),len(s[k])) for k in sorted(c,key=net,reverse=True) if us(k)][:6])
x=allf('2026-12-18','2026-12-15'); x=pd.Series({k:v*C.loc['2026-12-18',sy[k]] for k,v in x.items() if sy.get(k) in C.columns}).dropna().sort_values(ascending=False); show('all funds, most dollars',list(x.index[:6]),'2026-12-21',end); print('     $M',(x.head(6)/1e6).round().tolist())
allst=[(C.loc[end]/C.loc['2026-12-21']-1).median()*100]; print('  typical stock',round(allst[0],1))
u2,c2,s2=rank('2026-12-24','2026-12-18'); print('WEEK Dec 18-24 (buy Mon Dec 28)','dollars',[(sy.get(k),round(u2[k]/1e6,1)) for k in sorted(u2,key=lambda k:-u2[k])][:6]); n2=lambda k:(len(c2[k])-len(s2[k]),u2[k]); print('  companies',[(sy.get(k) or B.names.get(k,('',))[0],len(c2[k]),len(s2[k])) for k in sorted(c2,key=n2,reverse=True)][:6])
# seven years: one stock, the most bought, each month
src=open('/home/claude/an/sf2.py').read().split("if __name__")[0]; exec(src); f1=fwd(1).clip(-.95,3); f3=fwd(3).clip(-.95,3)
new_=(a['n_new']/a['holders'].clip(lower=5)); wide=rk(a['holders'])>.6
SC={'most dollars moved in (size)':a['pts'],'most funds buying, net count':a['n_new']+a['n_up']-a['n_down']-a['n_out'],'most brand new owners, count':a['n_new'],'biggest share of new owners, widely owned':new_.where(wide)}
sp1=spy.shift(-1)/spy-1; ann=lambda r:((1+r).prod()**(12/len(r))-1)*100; dd=lambda r:(((1+r).cumprod()/(1+r).cumprod().cummax()).min()-1)*100
print('\nSEVEN YEARS, switched monthly')
for q,S_ in SC.items():
    S_=S_.where(ok)
    for K in(1,5,20):
        R_=S_.rank(axis=1,ascending=False,method='first'); r=f1.where(R_<=K).mean(axis=1).dropna(); r=r[r.index>='2020-03']; b=sp1.reindex(r.index); print(f'  {q:44s} top {K:2d}: {ann(r):6.1f}%/yr SPY {ann(b):.1f} beat SPY {(r>b).mean()*100:.0f}% of months, worst drop {dd(r):.0f} (SPY {dd(b):.0f}) n {len(r)}  ex best 3 months {ann(r.sort_values().iloc[:-3]):.1f}')
    R_=S_.rank(axis=1,ascending=False,method='first'); m_=[m for m in M if (R_.loc[m]<=1).any()][-6:]; print('     recent picks',[(m,st.ticker.get(R_.loc[m].idxmin()),round(float(f1.loc[m,R_.loc[m].idxmin()])*100) if f1.loc[m,R_.loc[m].idxmin()]==f1.loc[m,R_.loc[m].idxmin()] else None) for m in m_])
