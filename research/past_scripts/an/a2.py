from load import *
import warnings; warnings.filterwarnings('ignore')
gr=(1+ret.fillna(0)).cumprod().where(C.notna())
old=[f for f in funds if C[f].first_valid_index()<='2024-12-31']
def rot(uni,L,K,H=21,off=0,start=63,rnd=None,cost=0.0):
    r=ret[uni]; past=gr[uni]/gr[uni].shift(L)-1; cur=None;nxt=None;out={}
    for i in range(start+off,len(C)-1):
        if cur is None and nxt is None or (i-start-off)%H==0:
            s=past.iloc[i].dropna(); nxt=list(rnd.choice(s.index,K,replace=False)) if rnd is not None else list(s.nlargest(K).index); at=i+1
            c=0
        x=np.nan
        if nxt is not None and i>=at:
            c=cost*(len(set(nxt)-set(cur or []))/K)*2; cur,nxt=nxt,None
        else: c=0
        if cur: x=r.iloc[i+1][cur].mean()-c
        out[C.index[i+1]]=x
    return pd.Series(out).dropna()
def T(s): return ((1+s).prod()-1)*100
def avg(uni,L,K,**k): 
    z=[rot(uni,L,K,off=o,**k) for o in(0,5,10,15)]; 
    return z,np.mean([T(s) for s in z]),np.mean([T(ret['SPY'].reindex(s.index)) for s in z]),np.mean([T(ret['QQQ'].reindex(s.index)) for s in z]),np.mean([T(ret[uni].reindex(s.index).mean(axis=1)) for s in z])
base=avg(old,63,10); print('main 63/10: rule %.0f spy %.0f qqq %.0f all %.0f'%base[1:])
print('with 0.1%% cost each way %.0f'%avg(old,63,10,cost=.001)[1])
for nm,drop in(('no semis',['Semiconductors and memory']),('no semis/cyber',['Semiconductors and memory','Cybersecurity']),('no semis/cyber/AI/connect',['Semiconductors and memory','Cybersecurity','AI and software','Connectivity'])):
    u=[f for f in old if fr.theme[f] not in drop]; print(nm,len(u),'rule %.0f spy %.0f qqq %.0f all %.0f'%avg(u,63,10)[1:])
G=['XLK','XLC','XLY','XLP','XLF','XLV','XLI','XLE','XLB','XLU','XLRE','XBI','IWM','EFA','EEM','FXI','EWJ','EWY','EWT','TLT','GLD','USO','CPER']
sec=G[:11]
for L in(21,63,126):
    for K in(2,3,5): print('CONTROL general funds',L,K,'rule %.0f spy %.0f qqq %.0f all %.0f'%avg(G,L,K)[1:],'| sectors only','rule %.0f spy %.0f qqq %.0f all %.0f'%avg(sec,L,K)[1:])
rng=np.random.default_rng(0); R=np.array([T(rot(old,63,10,rnd=rng)) for _ in range(300)]); r0=T(base[0][0]); print('random 10-fund pickers: median %.0f 95th %.0f best %.0f; rule %.0f beats %.3f'%(np.median(R),np.percentile(R,95),R.max(),r0,(R<r0).mean()))
s=pd.concat(base[0],axis=1).mean(axis=1); d=pd.DataFrame({'rule':s,'spy':ret['SPY'],'qqq':ret['QQQ']}).dropna()
print('by quarter'); q=d.groupby(pd.PeriodIndex(d.index,freq='Q')).apply(lambda x:((1+x).prod()-1)*100).round(1); print(q)
for c in d: 
    g=(1+d[c]).cumprod(); print(c,'maxdrop %.0f vol %.0f'%((g/g.cummax()-1).min()*100,d[c].std()*252**.5*100))
b=np.cov(d.rule,d.qqq)[0,1]/d.qqq.var(); a=(d.rule-b*d.qqq); print('beta to QQQ %.2f, extra per year after beta %.0f%%, t %.1f'%(b,a.mean()*252*100,a.mean()/a.std()*len(a)**.5))
b=np.cov(d.rule,ret['SMH'].reindex(d.index))[0,1]/ret['SMH'].reindex(d.index).var(); a=(d.rule-b*ret['SMH'].reindex(d.index));print('beta SMH %.2f extra %.0f t %.1f'%(b,a.mean()*252*100,a.mean()/a.std()*len(a)**.5))
past=gr[funds].iloc[-1]/gr[funds].shift(63).iloc[-1]-1; print('NOW top 3-mo:',[(f,fr.company[f],fr.theme[f],round(v*100)) for f,v in past.nlargest(12).items()]); print('SPY/QQQ 3mo',[round((gr[x].iloc[-1]/gr[x].iloc[-64]-1)*100,1) for x in('SPY','QQQ')])
print('NOW bottom:',[(f,fr.theme[f],round(v*100)) for f,v in past.nsmallest(8).items()])
