from load import *
import warnings; warnings.filterwarnings('ignore')
h=pd.read_pickle('h.pkl');E=pd.read_pickle('E.pkl');P=pd.read_pickle('P.pkl'); P=P.sort_index()
tl=pd.read_csv(R+'data/labels/stock_themes.csv').drop_duplicates('id',keep='last').set_index('id')['value']; th=tl.reindex(P.columns).fillna('Other')
nm=h.groupby('security_id').ticker.agg(lambda s:s.dropna().mode().iloc[0] if len(s.dropna()) else '?')
print('stocks',P.shape[1],th.value_counts().to_dict())
# individual stock vs peers: residual return = stock - median of same-theme stocks
days=list(P.index); 
def peer(a,b):
    r=(P.loc[b]/P.loc[a]-1).dropna(); r=r[r.abs()<1]; g=r.groupby(th.reindex(r.index)); return r-g.transform('median')
last='2026-12-23'
own=h[h.act].groupby(['d','security_id']).co.nunique().unstack(0).fillna(0); rul=h[~h.act].groupby(['d','security_id']).co.nunique().unstack(0).fillna(0)
wt=h[h.act].groupby(['d','security_id']).weight_pct.max().unstack(0)
def line(n,x): 
    x=x.dropna(); 
    if len(x)<5: print('   %-44s n=%d too few'%(n,len(x))); return
    print('   %-44s n=%4d vs peers avg %+.1f%% median %+.1f%% beat peers %.0f%%  t %.1f'%(n,len(x),x.mean()*100,x.median()*100,(x>0).mean()*100,x.mean()/x.std()*len(x)**.5))
E['known']=E.d.map({'2026-12-16':'2026-12-17','2026-12-17':'2026-12-18','2026-12-18':'2026-12-21','2026-12-21':'2026-12-22'})
# one-day-after results: signal d, buy at close of next trading day, measure 1 day and to the end
print('MANAGER MOVES vs same-category stocks (buy next close, hold to Dec 23)')
for nme,sel in (('all',lambda e:e),):
    parts={k:[] for k in('any new','new, 0.5%+ of fund','added 5-25%','added 25%+','sold out/cut 25%+','cut 5-25%','rule-fund buys','rule-fund cuts')}
    one={k:[] for k in parts}
    for d,k in E.dropna(subset=['known']).groupby('d'):
        b=k.known.iloc[0]; f=peer(b,last); nx=days[days.index(b)+1]; f1=peer(b,nx); a=k[k.act]; z=k[~k.act]
        sets={'any new':a[a.chg>5],'new, 0.5%+ of fund':a[(a.chg>5)&(a.w>=.5)],'added 5-25%':a[(a.chg>.05)&(a.chg<=.25)],'added 25%+':a[(a.chg>.25)&(a.chg<=5)],'sold out/cut 25%+':a[a.chg<-.25],'cut 5-25%':a[(a.chg<-.05)&(a.chg>=-.25)],'rule-fund buys':z[z.chg>.05],'rule-fund cuts':z[z.chg<-.05]}
        for n,s in sets.items(): i=s.security_id.unique(); parts[n].append(f.reindex(i)); one[n].append(f1.reindex(i))
    for n in parts: line(n,pd.concat(parts[n]).groupby(level=0).mean()); 
    print('  one day only'); 
    for n in one: line(n,pd.concat(one[n]).groupby(level=0).mean())
print('LEVELS on Dec 15, buy Dec 16 close -> Dec 18 | Dec 18 -> 23 | full')
sig={'managers owning it':own['2026-12-15'],'biggest manager weight':wt['2026-12-15'],'managers minus rule funds':own['2026-12-15'].sub(rul['2026-12-15'],fill_value=0)}
for n,s in sig.items():
    o=[]
    for a,b in(('2026-12-16','2026-12-18'),('2026-12-18',last),('2026-12-16',last)):
        x=pd.concat([s,peer(a,b)],axis=1).dropna(); o.append('%.2f'%x.iloc[:,0].corr(x.iloc[:,1],method='spearman'))
    print('  ',n,'rank correlation',o,'n',len(x))
only=own['2026-12-15'][(own['2026-12-15']>=2)].index.difference(rul['2026-12-15'][rul['2026-12-15']>0].index)
line('2+ managers own it, no rule fund',peer('2026-12-16',last).reindex(only))
print('PRICE BEHAVIOR of single stocks vs peers, rolling through the month (buy 1 day later)')
res={}
for L in(1,3,5,10):
  for H_ in(1,3,5):
    cs=[];sp=[]
    for i in range(L,len(days)-H_-1):
        s=peer(days[i-L],days[i]); f=peer(days[i+1],days[i+1+H_]); x=pd.concat([s,f],axis=1).dropna(); 
        if len(x)<300: continue
        x.columns=['s','f']; q=x.s.rank(pct=True); cs.append(x.s.corr(x.f,method='spearman')); sp.append(x.f[q>.9].mean()-x.f[q<.1].mean())
    cs,sp=np.array(cs),np.array(sp); print('   past %2dd -> next %dd: corr %+.3f, up days %.0f%%, strongest 10%% minus weakest 10%% %+.2f%%  (n=%d days, t~%.1f)'%(L,H_,cs.mean(),(cs>0).mean()*100,sp.mean()*100,len(cs),cs.mean()/cs.std()*(len(cs)/max(1,H_))**.5))
