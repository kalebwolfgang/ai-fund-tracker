from sim import *
from groups import L_,S_,cs
import warnings; warnings.filterwarnings('ignore')
T=table(); V=np.array(V); a=day('2012-01-03'); g_=lambda k,t,j: np.array(T[k][t])[j]
rev=lambda x,y: np.where((x>0)&(y>0),np.log(x/y),np.nan)
# managers, by quarter, known 47 days later
h=pd.read_csv(LONG+'holders.csv.xz'); ki={k:i for i,k in enumerate(KS)}; h=h[h.k.isin(ki)]; h['j']=h.k.map(ki); PK=np.full((N,M),np.nan,np.float32); CH=PK.copy()
for q,x in h.groupby('quarter'):
    r=int(np.searchsorted(DATES,str((pd.Timestamp(q)+pd.Timedelta(days=47)).date()))); r2=min(r+75,N)
    if r<N: PK[r:r2,x.j.values]=x.pickers.values; CH[r:r2,x.j.values]=((x.new+x.up-x.down-x.gone)/x.all_holders.clip(lower=3)).values
i_=pd.read_csv(LONG+'insiders.csv.xz',dtype={'cik':str}); i_=i_[i_.code=='P']; i_['r']=known_from(i_.public,DATES); i_=i_[i_.r<N]; IB=np.zeros((N,M),np.float32)
for c,x in i_.groupby('cik'):
    for j in lab._col.get(c,[]): np.add.at(IB[:,j],x.r.values,1.)
IB=np.cumsum(IB,0)
n=pd.read_csv(LONG+'news_named.csv.xz',dtype={'cik':str}); n['r']=np.searchsorted(DATES,pd.to_datetime(n.day.astype(str)).dt.strftime('%Y-%m-%d').values)+1; n=n[n.r<N]; NW=np.zeros((N,M),np.float32)
for c,x in n.groupby('cik'):
    for j in lab._col.get(c,[]): np.add.at(NW[:,j],x.r.values,x.stories.values)
NW=np.cumsum(NW,0); SPA=np.cumsum(np.exp(S_)); SIC=CO.sic.fillna(0).astype(int).values; TECH=np.isin(SIC//100,[35,36,48,73])|np.isin(SIC//10,[382,384*0])
LCn=np.cumsum(np.where(R>-9,np.log1p(R)**2,0),0)
rows=[];GR=[]
for (top,t) in sorted(GG):
    if (t-a)%21: continue
    d=GG[top,t][126]; used=[]; v=np.nan_to_num(V[t],nan=-1); U=np.argsort(-v)[:top]; ldU=(L_[t]-L_[t-126])[U]-(S_[t]-S_[t-126])
    x=L_[t-242:t+1][:,U]-L_[t-252:t-9][:,U]; x=np.clip(x-x.mean(1,keepdims=True),-.4,.4); x-=x.mean(0); x/=np.maximum(np.sqrt((x**2).sum(0)),1e-6); pos={j:i for i,j in enumerate(U)}
    for i,g in enumerate(d['G']):
        if d['med'][i]<np.log(1.3): break
        s=set(g)
        if any(len(s&u)>=2 for u in used): continue
        used.append(s); j=np.array(g); m=np.nanmedian; ld=lambda k: float(m((L_[t]-L_[t-k])[j]))-(S_[t]-S_[t-k])
        q=g_('q_revenue',t,j);qa=g_('q_revenue_ago',t,j);b=g_('q_revenue_before',t,j);ba=g_('q_revenue_before_ago',t,j);op=g_('q_operating_income',t,j);opa=g_('q_operating_income_ago',t,j);ta=g_('total_assets',t,j)
        z=x[:,[pos[k] for k in g]].mean(1); z/=np.sqrt((z**2).sum()); c=z@x; clu=((c>.5)&(ldU>.1)).sum(); vol=np.sqrt((LCn[t]-LCn[t-126])[j]/126*252)
        hi=np.nanmax(L_[max(0,t-756):t+1][:,j],0); nn=(NW[t]-NW[t-63])[j]; no=(NW[t-252]-NW[t-315])[j] if t>315 else nn*np.nan
        w=np.exp(L_[min(t+1,N-1):min(t+254,N)][:,j]-L_[min(t+1,N-1),j]).mean(1); sp_=np.exp(S_[min(t+1,N-1):min(t+254,N)]-S_[min(t+1,N-1)])
        rel=w/sp_
        rows.append(dict(top=top,t=t,date=DATES[t],r21=ld(21),r63=ld(63),r126=d['med'][i],r252=ld(252),link=d['co'][i],swings=m(vol),size=np.log(m(V[t,j])),near_high=m(L_[t,j]-hi),sales_growth=m(rev(q,qa)),sales_speed=m(rev(q,qa)-rev(b,ba)),margin=m(np.where(q>0,op/q,np.nan)),margin_up=m(np.where((q>0)&(qa>0),op/q-opa/qa,np.nan)),profit_assets=m(g_('operating_income',t,j)/ta),new_shares=m(rev(g_('shares',t,j),g_('shares_ago',t,j))),research=np.nanmean(np.nan_to_num(g_('research_and_development',t,j)/V[t,j])),news=np.log1p(m(nn)),news_up=np.log((nn.sum()+5)/(no.sum()+5))-np.log((NW[t]-NW[t-63]).sum()+5)+np.log((NW[t-252]-NW[max(t-315,0)]).sum()+5) if t>day('2014-07-01') else np.nan,managers=m(PK[t,j]),managers_buying=np.nanmean(CH[t,j]),insiders=np.log1p((IB[t]-IB[t-126])[j].sum()),cluster=np.log1p(clu),same_ind=max(np.bincount(SIC[j]//100))/6,tech=TECH[j].mean(),spy_up=float(np.exp(S_[t])>(SPA[t]-SPA[t-200])/200),
          f126=rel[126]-1 if len(rel)>126 else np.nan,f252=rel[252]-1 if len(rel)>252 else np.nan,peak=rel.max()-1 if len(rel)>252 else np.nan,abs252=w[252]-1 if len(rel)>252 else np.nan)); GR.append(j)
D=pd.DataFrame(rows); D['g']=[tuple(int(k) for k in g) for g in GR]; D.to_pickle(B+'cases.pkl'); print(D.shape,D.groupby('top').size().to_dict())
print(D.groupby('top')[['f126','f252','peak']].describe(percentiles=[.1,.25,.5,.75,.9]).T.round(2).to_string())
for top,x in D.dropna(subset=['f252']).groupby('top'):
    print(top,'all',len(x),'ahead',(x.f252>0).mean().round(3),'boom',(x.peak>=1).mean().round(3),'+50 at end',(x.f252>.5).mean().round(3),'-30 or worse',(x.f252<-.3).mean().round(3))
