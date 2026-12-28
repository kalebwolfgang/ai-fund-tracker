import io,contextlib,itertools
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('s2.py').read().split('A=pd.Series(True')[0])
E['pro']=E.d.map({'2026-12-16':0,'2026-12-17':1,'2026-12-18':2,'2026-12-21':3})
D_=['2026-12-16','2026-12-17','2026-12-18','2026-12-21']; ent={'2026-12-16':'2026-12-17','2026-12-17':'2026-12-18','2026-12-18':'2026-12-21','2026-12-21':'2026-12-22'}
all_d=['2026-12-16','2026-12-17','2026-12-18','2026-12-21']
flow={}; so=pd.read_csv(R+'data/fund_stats.csv'); so=so[so.as_of>='2026-12-14']; so=so.pivot_table(index='fund',columns='as_of',values='shares_outstanding',aggfunc='last')
ids=P.columns; rows=[]
def cnt(k,col='co'): return k.groupby('security_id')[col].nunique().reindex(ids).fillna(0)
hs=h[['fund','security_id','d','weight_pct','act','co','theme']]
rank=h[h.act].copy(); rank['rk']=rank.groupby(['fund','d']).weight_pct.rank(ascending=False)
for n,d in enumerate(D_):
    win=[x for x in all_d if x<=d][-3:]; e=E[E.d.isin(win)]; a=e[e.act]; z=e[~e.act]; hd=hs[hs.d==d]; i=days.index(d)
    f=pd.DataFrame(index=ids)
    b=cnt(a[(a.chg>=.10)]); s=cnt(a[a.chg<=-.10]); b5=cnt(a[a.chg>=.03]); s5=cnt(a[a.chg<=-.03])
    f['1+ manager added 10%+']=b>=1; f['2+ managers added 3%+']=b5>=2; f['a manager opened it new']=cnt(a[a.chg>5])>=1
    f['1+ manager cut 10%+']=s>=1; f['2+ managers cut 3%+']=s5>=2; f['a manager sold out']=cnt(a[a.chg<=-.99])>=1
    f['managers disagree (one adds, one cuts)']=(b5>=1)&(s5>=1); f['no manager touched it']=(cnt(a[a.chg.abs()>=.03])==0)&(cnt(hd[hd.act])>0)
    f['added to an index fund']=cnt(z[z.chg>5],'fund')>=1; f['2+ index funds added 10%+']=cnt(z[z.chg>=.10],'fund')>=2; f['2+ index funds cut 10%+']=cnt(z[z.chg<=-.10],'fund')>=2; f['dropped by an index fund']=cnt(z[z.chg<=-.99],'fund')>=1
    o=cnt(hd[hd.act]); ro=cnt(hd[~hd.act],'fund')
    f['5+ manager companies own it']=o>=5; f['only 1 manager owns it']=o==1; f['no index fund owns it']=(ro==0)&(o>=1); f['5+ index funds own it']=ro>=5
    w=hd[hd.act].groupby('security_id').weight_pct.max().reindex(ids).fillna(0); f['a manager has 4%+ in it']=w>=4; f['only tiny manager stakes']=(w<.5)&(o>=1)
    top=rank[(rank.d==d)&(rank.rk<=10)].groupby('security_id').co.nunique().reindex(ids).fillna(0); f['top 10 holding at 2+ managers']=top>=2
    sc=hd[hd.co.isin(['Roundhill','KraneShares','Amplify','Global X','WisdomTree','Tema'])&hd.act]; f['a niche company owns it']=cnt(sc)>=1
    r5=peer(days[i-5],d).reindex(ids); r1=peer(days[i-1],d).reindex(ids); q5=r5.rank(pct=True); q1=r1.rank(pct=True)
    f['lagged peers 5 days']=q5<=.25; f['ran ahead of peers 5 days']=q5>=.75; f['fell vs peers today']=q1<=.25; f['jumped vs peers today']=q1>=.75
    hi=P.iloc[:i+1].max(); f['20%+ below its month high']=P.loc[d]/hi-1<=-.2; f['at its month high']=P.loc[d]>=hi*.99
    f['jumpy stock']=vol.rank(pct=True)>=.6; f['calm stock']=vol.rank(pct=True)<=.4; f['heavily traded']=dv.rank(ascending=False)<=500
    tb=a[a.chg>=.05].merge(th.rename('t'),left_on='security_id',right_index=True).groupby('t').co.nunique(); ts=a[a.chg<=-.05].merge(th.rename('t'),left_on='security_id',right_index=True).groupby('t').co.nunique(); nt=tb.sub(ts,fill_value=0)
    f['managers net buying its category']=th.map(nt).fillna(0)>=2; f['managers net selling its category']=th.map(nt).fillna(0)<=-2
    g=peer(ent[d],last).reindex(ids); g1=peer(ent[d],days[days.index(ent[d])+1]).reindex(ids)
    for nme,x in(('y',g),('y1',g1)):
        x=x.clip(x.quantile(.01),x.quantile(.99)); f[nme]=x-x.mean(); f[nme+'z']=(x-x.mean())/x.std()
    f['raw']=(P.loc[last]/P.loc[ent[d]]-1); f['spy']=C.SPY[last]/C.SPY[ent[d]]-1; f['qqq']=C.QQQ[last]/C.QQQ[ent[d]]-1
    f['day']=n; f['id']=ids; f=f[f.y.notna()&((o>0)|(ro>0))]; rows.append(f)
F=pd.concat(rows,ignore_index=True); F.to_pickle('F.pkl')
feat=[c for c in F.columns if c not in('y','yz','y1','y1z','raw','spy','qqq','day','id')]; print(len(F),len(feat)); 
M=F[feat].values.astype(bool); Y=F.yz.values; day=F.day.values; stock=pd.factorize(F.id)[0]
print('single'); 
def summ(m):
    x=F[m]; g=x.groupby('id').agg(z=('yz','mean'),y=('y','mean')); return dict(n=len(g),days=x.day.nunique(),t=g.z.mean()/g.z.std()*len(g)**.5 if len(g)>2 else 0,avg=x.y.mean()*100,win=(x.y>0).mean()*100,both=((x.raw>x.spy)&(x.raw>x.qqq)).mean()*100,raw=x.raw.mean()*100,spy=x.spy.mean()*100,qqq=x.qqq.mean()*100)
S1=pd.DataFrame({c:summ(M[:,k]) for k,c in enumerate(feat)}).T.sort_values('t'); print(S1.round(1).to_string())
# all pairs and triples
combos=[]
for r in(2,3):
    for c in itertools.combinations(range(len(feat)),r): combos.append(c)
print('combos',len(combos)); keep=[];I=[]
for c in combos:
    m=M[:,c].all(axis=1); k=m.sum()
    if k<12: continue
    u=np.unique(stock[m]); dd=np.unique(day[m])
    if len(u)<12 or len(dd)<3: continue
    keep.append(c); I.append(np.flatnonzero(m))
print('usable',len(keep))
from scipy import sparse
indptr=np.r_[0,np.cumsum([len(x) for x in I])]; X=sparse.csr_matrix((np.ones(indptr[-1],np.float32),np.concatenate(I),indptr),shape=(len(I),len(F))); ln=np.diff(indptr)
u_=np.array([len(np.unique(stock[x])) for x in I]); eff=np.sqrt(u_)   # one vote per stock, roughly
def score(y): return X@y/ln*eff
base=score(Y); rng=np.random.default_rng(1)
# luck test: shuffle whole stocks (keep each stock's returns path together)
piv=F.pivot(index='id',columns='day',values='yz'); sid=piv.index; pv=piv.values; loc=pd.Series(range(len(sid)),index=sid)[F.id].values
mx=[];mn=[];cn=[]
full=~np.isnan(pv).any(axis=1)
for _ in range(400):
    p=np.arange(len(sid)); fi=np.flatnonzero(full); p[fi]=rng.permutation(fi); y=pv[p][loc,day]; y=np.nan_to_num(y); s=score(y); mx.append(s.max());mn.append(s.min());cn.append(((s>3).sum(),(s<-3).sum()))
print('best real %.1f, luck best typical %.1f, 95%% %.1f | worst real %.1f, luck %.1f, 5%% %.1f'%(base.max(),np.median(mx),np.percentile(mx,95),base.min(),np.median(mn),np.percentile(mn,5)))
print('count above 3: real',(base>3).sum(),'luck median',np.median([a for a,b in cn]),'95%',np.percentile([a for a,b in cn],95),'| below -3 real',(base<-3).sum(),'luck',np.median([b for a,b in cn]),np.percentile([b for a,b in cn],95))
import pickle; pickle.dump((feat,keep,I,base,u_),open('combos.pkl','wb'))
def show(order,n=25):
    seen=[]
    for j in order:
        s=set(I[j]); 
        if any(len(s&t)/len(s|t)>.6 for t in seen): continue
        seen.append(s); m=np.zeros(len(F),bool); m[I[j]]=True; q=summ(m); byd=F[m].groupby('day').y.mean().mul(100).round(1).to_dict()
        print('%.1f n=%d avg %+.1f win %.0f both %.0f raw %+.1f spy %+.1f qqq %+.1f'%(base[j],q['n'],q['avg'],q['win'],q['both'],q['raw'],q['spy'],q['qqq']),byd,' + '.join(feat[k] for k in keep[j]))
        if len(seen)>=n: break
print('BEST'); show(np.argsort(-base)); print('WORST'); show(np.argsort(base))
