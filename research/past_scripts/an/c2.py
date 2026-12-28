import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('s2.py').read().split('A=pd.Series(True')[0])
F=pd.read_pickle('F.pkl'); ids=P.columns
o15=h[(h.d=='2026-12-15')&h.act]; W15=o15.groupby('security_id').weight_pct.max().reindex(ids).fillna(0); O15=o15.groupby('security_id').co.nunique().reindex(ids).fillna(0); A15=h[h.d=='2026-12-15'].security_id.unique(); held=pd.Series(ids.isin(A15),index=ids)
liq=dv.rank(ascending=False)<=500; jump=vol.rank(pct=True)>=.6; niche=o15[o15.co.isin(['Roundhill','KraneShares','Amplify','Global X','WisdomTree','Tema'])].groupby('security_id').size().reindex(ids).fillna(0)>0
def earlier(name,fn,H_):
    out=[];av=[];ct=set();n=0
    for i in range(5,len(days)-1-H_):
        if days[i+1+H_]>'2026-12-16': break
        r5=peer(days[i-5],days[i]).reindex(ids);r1=peer(days[i-1],days[i]).reindex(ids);q5=r5[held].rank(pct=True).reindex(ids);q1=r1[held].rank(pct=True).reindex(ids); hi=P.iloc[:i+1].max()
        m=fn(q5,q1,P.iloc[i]>=hi*.99)&held; f=peer(days[i+1],days[i+1+H_]).reindex(ids); f=f.clip(f.quantile(.01),f.quantile(.99)); f=f-f[held].mean(); x=f[m].dropna(); ct|=set(x.index)
        if len(x)<3: continue
        raw=(P.loc[days[i+1+H_]]/P.loc[days[i+1]]-1)[x.index].mean(); s=C.SPY[days[i+1+H_]]/C.SPY[days[i+1]]-1;q=C.QQQ[days[i+1+H_]]/C.QQQ[days[i+1]]-1
        out.append((x.mean(),(x>0).mean(),raw,s,q))
    z=pd.DataFrame(out); print('  %-40s hold %d: %d start days, %d stocks | vs peers %+.1f%% (ahead %d days) win %.0f%% | raw %+.1f SPY %+.1f QQQ %+.1f, beat both on %d'%(name,H_,len(z),len(ct),z[0].mean()*100,(z[0]>0).sum(),z[1].mean()*100,z[2].mean()*100,z[3].mean()*100,z[4].mean()*100,((z[2]>z[3])&(z[2]>z[4])).sum()))
print('EARLIER DATES (sold by Dec 16, before the search window)')
for H_ in(1,3,5):
    earlier('4%+ + fell today + heavily traded',lambda a,b,c:(W15>=4)&(b<=.25)&liq,H_)
    earlier('4%+ + ran 5d + fell today',lambda a,b,c:(W15>=4)&(a>=.75)&(b<=.25),H_)
    earlier('lagged 5d + heavily traded',lambda a,b,c:(a<=.25)&liq,H_)
    earlier('niche owns + fell today + heavy',lambda a,b,c:niche&(b<=.25)&liq,H_)
    earlier('jumpy + jumped today',lambda a,b,c:jump&(b>=.75),H_)
    earlier('one manager + jumped today + jumpy',lambda a,b,c:(O15==1)&jump&(b>=.75),H_)
def see(name,m,show=True):
    x=F[m]; 
    if not len(x): print(name,'NONE'); return
    print('%-60s stocks %d, picks %d, vs peers %+.1f win %.0f%% | raw %+.1f SPY %+.1f QQQ %+.1f beat both %.0f%%'%(name,x.id.nunique(),len(x),x.y.mean()*100,(x.y>0).mean()*100,x.raw.mean()*100,x.spy.mean()*100,x.qqq.mean()*100,((x.raw>x.spy)&(x.raw>x.qqq)).mean()*100)); 
    if show: print('     ',[(nm.get(i),round(r*100,1)) for i,r in x.sort_values('day').drop_duplicates('id')[['id','raw']].values][:26])
# user's literal: 2 funds added 10%, 1 manager cutting, added to an index fund (3-day window)
r=[]
for n,d in enumerate(['2026-12-16','2026-12-17','2026-12-18','2026-12-21','2026-12-22','2026-12-23']):
    w=['2026-12-16','2026-12-17','2026-12-18','2026-12-21','2026-12-22','2026-12-23'][:n+1]; e=E[E.d.isin(w)]
    b=e[e.act&(e.chg>=.10)].groupby('security_id').fund.nunique().reindex(ids).fillna(0); s=e[e.act&(e.chg<=-.05)].groupby('security_id').fund.nunique().reindex(ids).fillna(0); x=e[~e.act&(e.chg>5)].groupby('security_id').fund.nunique().reindex(ids).fillna(0); xb=e[~e.act&(e.chg>=.10)].groupby('security_id').fund.nunique().reindex(ids).fillna(0)
    r.append((d,b,s,x,xb))
for d,b,s,x,xb in r: print('YOUR COMBO by',d,'exact:',[nm[i] for i in ids[(b>=2)&(s>=1)&(x>=1)]],'| 2 buy + index add:',[nm[i] for i in ids[(b>=2)&(x>=1)]],'| 2 buy + index buying 10%:',[nm[i] for i in ids[(b>=2)&(xb>=1)]],'| 2 buy + 1 sell:',[nm[i] for i in ids[(b>=2)&(s>=1)]])
G=lambda c:F[c].astype(bool)
print('COMBOS'); a10,fell,hv=G('1+ manager added 10%+'),G('fell vs peers today'),G('heavily traded')
see('added10 + fell + heavy',a10&fell&hv); see('added10 + fell',a10&fell); see('added10 + jumped',a10&G('jumped vs peers today')); see('added10 + jumped + heavy',a10&G('jumped vs peers today')&hv)
see('4% + fell + heavy',G('a manager has 4%+ in it')&fell&hv,False); see('4% + ran + fell',G('a manager has 4%+ in it')&G('ran ahead of peers 5 days')&fell)
see('added10 + only1 + high',a10&G('only 1 manager owns it')&G('at its month high')); see('added10 + only 1 + jumpy',a10&G('only 1 manager owns it')&G('jumpy stock'))
see('4+% + fell + heavy + index5',G('a manager has 4%+ in it')&fell&hv&G('5+ index funds own it'),False)
see('added10 + index added',a10&G('added to an index fund')); see('added10+cut10',a10&G('1+ manager cut 10%+')); see('added10+cut10+2 index added',a10&G('1+ manager cut 10%+')&G('2+ index funds added 10%+')); see('2+mgr add + index 10%',G('2+ managers added 3%+')&G('2+ index funds added 10%+')); see('added10 + index funds cutting',a10&G('2+ index funds cut 10%+')); see('added10+dropped by index',a10&G('dropped by an index fund')); see('manager cut10 + index added10',G('1+ manager cut 10%+')&G('2+ index funds added 10%+'))
# matches from Dec 23
d='2026-12-23'; hd=h[(h.d==d)&h.act]; w=hd.groupby('security_id').weight_pct.max().reindex(ids).fillna(0); i=days.index(d); hh=pd.Series(ids.isin(h[h.d=='2026-12-23'].security_id.unique()),index=ids)
q5=peer(days[i-5],d).reindex(ids)[hh].rank(pct=True).reindex(ids);q1=peer(days[i-1],d).reindex(ids)[hh].rank(pct=True).reindex(ids); e=E[E.act&E.d.isin(['2026-12-21','2026-12-22','2026-12-23'])&(E.chg>=.10)]; b=pd.Series(ids.isin(e.security_id),index=ids)
print('NOW big stake+fell+heavy',[nm[i] for i in ids[(w>=4)&(q1<=.25)&liq]]); print('NOW 4%+ran+fell',[nm[i] for i in ids[(w>=4)&(q5>=.75)&(q1<=.25)]]); print('NOW added10+fell+heavy',[(nm[i],sorted(e[e.security_id==i].fund.unique())) for i in ids[b&(q1<=.25)&liq]])
on=hd.groupby('security_id').co.nunique().reindex(ids).fillna(0); print('NOW lone chaser',[nm[i] for i in ids[b&(on==1)&(P.loc[d]>=P.max()*.99)]])
