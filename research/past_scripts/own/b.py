import pandas as pd,numpy as np,warnings,pickle; warnings.filterwarnings('ignore')
D='/home/claude/ai-fund-tracker/data/sec_funds/'
M=pd.read_csv(D+'moves.csv.xz',dtype={'k':str}); P=pd.read_csv(D+'prices.csv.xz',dtype={'k':str}); SP=pd.read_csv(D+'splits.csv.xz',dtype={'k':str})
P['m']=P.d.str[:7]; px=P.sort_values('d').groupby(['m','k']).p.last().unstack(); px.index=pd.PeriodIndex(px.index,freq='M'); px=px.reindex(pd.period_range('2019-10','2026-07',freq='M'))
f=px.ffill(limit=2); R=f/f.shift(1)
for k,g in SP.groupby('k'):
    if k not in R: continue
    for x in g.x.unique():
        w=g[g.x==x]; a,b=pd.Period(w.d0.min()[:7],'M'),pd.Period(w.d.max()[:7],'M'); s=R.loc[a:b,k].dropna()
        if len(s)==0: continue
        e=(np.log(s*x)).abs(); i=e.idxmin()
        if e[i]<.45 and abs(np.log(s[i]))>e[i]: R.loc[i,k]*=x
gl=(R>3)&(R.shift(-1)<.5)|(R<.34)&(R.shift(-1)>2); print('glitches',int(gl.sum().sum())); R=R.mask(gl).mask(gl.shift(1).fillna(False)&((R>2)|(R<.5)))
R=R.clip(.03,4); R=R.where(R.notna()); L=np.log(R); 
spy=L['78462F103']; print('SPY yearly',np.round((np.exp(spy.groupby(spy.index.year).sum())-1)*100,1).to_dict())
alive=px.notna().rolling(3,min_periods=1).max().astype(bool); last=px.apply(lambda s:s.last_valid_index())
def own(kinds):
    z=M[M.kind.isin(kinds)].groupby(['mon','k']).holders.sum().unstack().fillna(0); z.index=pd.PeriodIndex(z.index,freq='M'); return z.reindex(px.index.union(z.index)).fillna(0).rolling(3).sum().reindex(px.index)
O={'theme':own(['topic']),'active':own(['active']),'all':own(['topic','active','index'])}; O={a:v.reindex(columns=px.columns).fillna(0) for a,v in O.items()}
# buyers minus sellers among theme funds
def mv(c): 
    z=M[M.kind=='topic'].groupby(['mon','k'])[c].sum().unstack().fillna(0); z.index=pd.PeriodIndex(z.index,freq='M'); return z.reindex(px.index).fillna(0).rolling(3).sum().reindex(columns=px.columns).fillna(0)
MV={c:mv(c) for c in('n_new','n_up','n_down','n_out')}
def fwd(h):
    c=L.fillna(0).cumsum(); g=np.exp(c.shift(-h)-c)-1; s=np.exp(spy.cumsum().shift(-h)-spy.cumsum())-1; ok=alive&px.notna(); g=g.where(ok); g.iloc[-h:]=np.nan; return g,s
def back(h):
    c=L.fillna(0).cumsum(); g=np.exp(c-c.shift(h))-1; s=np.exp(spy.cumsum()-spy.cumsum().shift(h))-1; return g.where(px.shift(h).notna()),s
pickle.dump((px,L,spy,O,MV),open('o.pkl','wb'))
def show(lab,mask,h,F,S,base=None,start='2020-12'):
    e=F.sub(S,axis=0).where(mask).loc[start:]; mo=e.mean(axis=1); n=e.notna().sum(axis=1); v=e.stack(); mo=mo[n>=3]
    if len(mo)<10: print(f'{lab:44s} few'); return
    b=''
    if base is not None: eb=F.sub(S,axis=0).where(base).loc[start:].mean(axis=1); dd=(mo-eb.reindex(mo.index)); b=f'| v typical theme-owned {dd.mean()*100:+5.1f} t{dd.mean()/dd.std()*np.sqrt(len(dd)/h):4.1f}'
    yr=mo.groupby(mo.index.year).mean()*100
    print(f'{lab:44s} n{len(v):6d} v SPY avg {mo.mean()*100:+5.1f} t{mo.mean()/mo.std()*np.sqrt(len(mo)/h):4.1f} mid {v.median()*100:+5.1f} beat {np.mean(v>0)*100:.0f}% big win(+50) {np.mean(v>.5)*100:.0f}% half lost {np.mean(F.where(mask).loc[start:].stack()<-.5)*100:.0f}% {b} | yr',yr.round(0).astype(int).tolist())
if __name__=='__main__':
    for who in('theme','active'):
        o=O[who]; 
        for h in(6,12):
            F,S=fwd(h); base=(O['theme']>=1); print('\n##',who,'funds; hold',h,'months; typical',end=' '); show('any stock theme funds own',base,h,F,S)
            print(' first time it reaches N funds (never above N in the 12 months before)')
            for N in(1,2,3,5,8,12,20,30,50):
                hit=(o>=N)&(o.shift(1).rolling(12,min_periods=9).max()<N)&(o.shift(12).notna()); show(f'reaches {N}',hit,h,F,S,base)
            print(' owned by that many now'); 
            for a,b in((1,1),(2,2),(3,4),(5,9),(10,19),(20,39),(40,999)): show(f'owned by {a}-{b}',(o>=a)&(o<=b),h,F,S,base)
