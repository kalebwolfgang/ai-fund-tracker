# creative signals, all known at close of day t. saved as centered ranks inside the universe
import lzma,glob,pickle,gc,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
cal,sy,C,H,V,R=pickle.load(open('px.pkl','rb')); n=len(cal); zz=np.load('sml_base.npz'); U,ix=zz['U'],zz['ix']; S=[sy[i] for i in ix]; m=len(S); si={s:i for i,s in enumerate(sy)}
O=np.full((n,m),np.nan,np.float32); L=O.copy(); ci={d:i for i,d in enumerate(cal)}; sj={s:j for j,s in enumerate(S)}
for f in sorted(glob.glob('px8_*.csv.xz')):
    D=pd.read_csv(f,header=None,names='s d o h l c v div'.split(),dtype={'s':str},na_values=['None'],keep_default_na=False); D=D[D.s.isin(sj)&D.d.isin(ci)]; a,b=D.d.map(ci).values,D.s.map(sj).values; O[a,b]=pd.to_numeric(D.o,errors='coerce'); L[a,b]=pd.to_numeric(D.l,errors='coerce'); del D; gc.collect()
np.savez('ol.npz',O=O,L=L)
sp=np.nan_to_num(R[:,si['SPY']]).astype(np.float32); C,H,V,R=[np.asarray(x[:,ix],np.float32) for x in(C,H,V,R)]
r=np.clip(np.nan_to_num(R),-.9,1.5); lr=np.log1p(r); ls=np.log1p(sp); rel=lr-ls[:,None]; dv=np.nan_to_num(C*V)
D2=lambda x,k,mp=None:pd.DataFrame(x).rolling(k,min_periods=mp or k*2//3); mean=lambda x,k:D2(x,k).mean().values.astype(np.float32); sm=lambda x,k:D2(x,k).sum().values.astype(np.float32); sd=lambda x,k:D2(x,k).std().values.astype(np.float32); lag=lambda x,k:np.concatenate([np.full((k,m),np.nan,np.float32),x[:-k]])
F={}
# --- money traded
u126=lag(D2(dv,126).median().values.astype(np.float32),1); vx=dv/np.maximum(u126,1); lv=np.log(np.clip(vx,.05,50))
F['money_5d_vs_usual']=mean(lv,5); F['money_21d_vs_usual']=mean(lv,21); s63=sd(rel,63); F['money_in_price_flat']=mean(lv,10)-np.abs(sm(rel,10))/(s63*10**.5)
rng=np.clip((C-L)/np.maximum(H-L,1e-6),0,1); rng=np.where(H>L,rng,.5); w=np.clip(vx,0,8)
F['closes_near_high']=sm(rng*w,21)/sm(w,21); big=(vx>2); F['big_money_days']=sm((big&(rng>.6)&(rel>0)).astype(np.float32)-(big&(rng<.4)&(rel<0)),42)
F['up_money_share']=sm((r>0)*dv,42)/np.maximum(sm(dv,42),1); F['volume_dries_up']=-(mean(lv,5)-mean(lv,42)); F['biggest_trade_day_ever']=(D2(vx,5).max().values)/np.maximum(lag(D2(vx,252,120).max().values,5),.1)
# --- the busiest day of the quarter is nearly always earnings: how did it go
x3=np.concatenate([(lr[:-1]+lr[1:]),lr[-1:]])-np.concatenate([(ls[:-1]+ls[1:]),ls[-1:]])[:,None]   # that day and the next
best=np.full((n,m),np.nan,np.float32); age=best.copy(); prev=best.copy()
vv=np.where(np.isfinite(vx),vx,0)
for t in range(130,n):
    w_=vv[t-63:t]; k=w_.argmax(0); at=t-63+k; best[t]=x3[at,np.arange(m)]; age[t]=t-at; w2=vv[t-126:t-63]; k2=w2.argmax(0); prev[t]=x3[t-126+k2,np.arange(m)]
sdq=s63; F['earnings_reaction']=best/np.maximum(sdq,.005); F['earnings_reaction_fresh']=np.where(age<=21,best/np.maximum(sdq,.005),0); F['two_good_earnings']=np.minimum(best,prev)/np.maximum(sdq,.005); F['drift_since_earnings']=np.where(age>0,(np.cumsum(rel,0)-np.cumsum(rel,0)[np.clip(np.arange(n)[:,None]-np.nan_to_num(age).astype(int)+1,0,n-1),np.arange(m)]),0)
# --- night against day: big money trades the close, small money the open
on=np.log(np.clip(O[1:]/C[:-1],.5,2)); on=np.concatenate([np.zeros((1,m)),np.nan_to_num(on)]).astype(np.float32); on=np.where(np.abs(on)<.4,on,0); idy=lr-on
F['night_gains_3mo']=sm(on,63); F['day_gains_3mo']=sm(idy,63); F['day_minus_night']=sm(idy,63)-sm(on,63); F['night_gains_1yr']=sm(on,252); F['day_gains_1yr']=sm(idy,252)
# --- character: what does it do on bad days
q20=pd.Series(ls).rolling(126,min_periods=100).quantile(.2).shift(1).values; dn=(ls<q20); q80=pd.Series(ls).rolling(126,min_periods=100).quantile(.8).shift(1).values; up=ls>q80
cov=mean(lr*ls[:,None],126)-mean(lr,126)*pd.Series(ls).rolling(126).mean().values[:,None]; beta=cov/pd.Series(ls).rolling(126).var(ddof=0).values[:,None]; res=lr-lag(beta.astype(np.float32),1)*ls[:,None]
F['strong_on_bad_days']=sm(np.where(dn[:,None],res,0),126); F['strong_on_good_days']=sm(np.where(up[:,None],res,0),126); F['low_beta']=-beta; F['strong_on_quiet_days']=sm(np.where((~dn&~up)[:,None],res,0),126); F['beta_free_6mo']=sm(res,126); F['beta_free_12_1']=lag(sm(res,231),21)
F['stair_climber']=sm(np.sign(rel),126); F['no_lottery']=-D2(rel,21).max().values; F['calm']=-sd(rel,126); cl=np.cumsum(lr,0); mx=D2(cl,252,150).max().values; F['near_1yr_high']=cl-mx; F['higher_lows']=D2(cl,21).min().values-lag(D2(cl,63).min().values.astype(np.float32),21); F['last_month']=-sm(rel,21); F['last_week']=-sm(rel,5)
F['same_season']=np.nanmean(np.stack([sm(rel,21)[np.clip(np.arange(n)-252*k+21,0,n-1)]*np.where(np.arange(n)-252*k<21,np.nan,1)[:,None] for k in(1,2,3,4,5)]),0)
F['speeding_up']=sm(rel,63)-lag(sm(rel,63),63)
# --- news
nd=np.load('nd.npy'); Z=pickle.load(open('/home/claude/news/agg.pkl','rb')); canon=Z['canon']; ei={e:i for i,e in enumerate(Z['ents'])}; ok=pickle.load(open('match.pkl','rb')); ks={}
for k,s in ok.items():
    if s in sj: ks.setdefault(s,[]).append(k)
e2=np.full(len(ei),-1)
for s,kk in ks.items():
    for k in kk:
        if 'K:'+k in canon: e2[ei[canon['K:'+k]]]=sj[s]
cd=np.searchsorted(pd.DatetimeIndex(cal).values,Z['days'].values); q=e2[nd[:,1]]; tt=cd[nd[:,0]]; g=(q>=0)&(tt<n); HN=np.zeros((n,m),np.float32); DN=HN.copy(); np.add.at(HN,(tt[g],q[g]),nd[g,3]); np.add.at(DN,(tt[g],q[g]),nd[g,4]); np.savez_compressed('news2.npz',HN=HN,DN=DN)
z=rel/np.maximum(lag(s63,1),.004); hd=HN>0; F['shrugs_off_headlines']=sm(np.where(hd,z,0),63)/np.maximum(sm(hd.astype(np.float32),63),2); F['news_burst']=np.log((sm(DN+HN,10)+1)/(lag(sm(DN+HN,126),10)*10/126+1)); l126=sm(rel,126)
F['named_inside']=sm(DN,21); F['in_headlines']=sm(HN,21); F['inside_not_headline']=sm(DN,63)/(sm(HN,63)+2); rk=lambda x:pd.DataFrame(np.where(U,x,np.nan)).rank(axis=1,pct=True).values-.5
F['strong_and_nobody_talks']=np.nan_to_num(rk(l126))-np.nan_to_num(rk(sm(DN+HN,63))); F['strong_and_everybody_talks']=np.nan_to_num(rk(l126))+np.nan_to_num(rk(sm(DN+HN,63)))
# --- managers. a month's reports are public by its end, so month-1 is the newest; each fund reports once a quarter, so 3 months together
M=pd.read_csv('/home/claude/ai-fund-tracker/data/sec_funds/moves.csv.xz',dtype={'k':str}); M=M[M.k.isin(ok)]; months=pd.period_range('2019-10','2026-09',freq='M'); mo=np.array([pd.Period(c[:7],'M').ordinal for c in cal]); mi=np.clip(mo-1-months[0].ordinal,0,len(months)-1); KK=sorted(set(M.k)); kj=np.array([sj.get(ok[k],-1) for k in KK])
def P(kind,col):
    a=M[M.kind==kind].pivot_table(index='mon',columns='k',values=col,aggfunc='sum'); a.index=pd.PeriodIndex(a.index,freq='M'); a=a.reindex(months).reindex(columns=KK).fillna(0).values; o=np.zeros((len(months),m)); g=kj>=0; hs=a.sum(0); 
    for j in np.where(g)[0]: o[:,kj[j]]+=a[:,j]
    return pd.DataFrame(o).rolling(3).sum().values
A={k:{c:P(k,c) for c in('holders','weight','n_new','n_up','n_down','n_out','pts')} for k in('active','topic','index')}; pickle.dump((A,months,S),open('mgr.pkl','wb'))
back3=lambda x,k:np.concatenate([np.full((k,m),np.nan),x[:-k]]); day=lambda x:np.asarray(x,np.float32)[mi]
def usual(x): h=np.stack([back3(x,3),back3(x,6),back3(x,9),back3(x,12)]); return np.nanmean(h,0),np.nanstd(h,0)
for k in('active','topic'):
    a=A[k]; h=np.maximum(a['holders'],1); b=a['n_new']+a['n_up']; s_=a['n_down']+a['n_out']; ph=a['pts']/h; u,v=usual(ph); F[k+'_bigger_bet_than_usual']=day((ph-u)/(v+.01)); F[k+'_points_added']=day(ph); br=b/h; u,_=usual(br); F[k+'_more_buyers_than_usual']=day(br-u); F[k+'_net_buyers']=day((b-s_)/(h+3)); nw=a['n_new']/(h+3); u,_=usual(nw); F[k+'_newcomers']=day(nw-u); F[k+'_nobody_sells']=day(-s_/(h+3)); F[k+'_size_of_each_add']=day(a['pts']/np.maximum(b,1)); F[k+'_conviction']=day(a['weight']/h); cv=np.log(np.maximum(a['weight'],.01)/h); F[k+'_conviction_up']=day(cv-back3(cv,3)); F[k+'_owners_growing']=day(np.log(h+2)-back3(np.log(h+2),12)); F[k+'_quitters']=day(a['n_out']/(h+3))
F['stars_vs_crowd']=day((A['active']['n_up']-A['active']['n_down'])/(A['active']['holders']+3)-(A['topic']['n_up']-A['topic']['n_down'])/(A['topic']['holders']+3))
q3=l63=sm(rel,63); nb=F['active_net_buyers']; F['managers_buy_the_drop']=np.nan_to_num(rk(nb))-np.nan_to_num(rk(q3)); F['managers_and_price_agree']=np.nan_to_num(rk(nb))+np.nan_to_num(rk(l126)); F['owners_wide']=day(A['active']['holders']); F['hidden_gem']=np.nan_to_num(rk(F['active_owners_growing']))-np.nan_to_num(rk(F['owners_wide']))
# --- cousins: stocks that usually move with it
FN,G,vint=pickle.load(open('G.pkl','rb')); q0=np.array(vint)-1; end=np.append(q0[1:],n); gm=np.full((n,m),np.nan,np.float32); jx={x:j for j,x in enumerate(ix)}
for v,qq,mem in G:
    js=[jx[x] for x in mem if x in jx]; a,b=q0[v],end[v]
    if len(js)>1:
        y=l63[a:b][:,js]; gm[a:b,js]=y.mean(1)[:,None]
F['cousins_3mo']=gm; F['behind_its_cousins']=gm-l63; g21=np.full((n,m),np.nan,np.float32); r21=sm(rel,21); r5=sm(rel,5); g5=g21.copy()
for v,qq,mem in G:
    js=[jx[x] for x in mem if x in jx]; a,b=q0[v],end[v]
    if len(js)>1: g21[a:b,js]=r21[a:b][:,js].mean(1)[:,None]; g5[a:b,js]=r5[a:b][:,js].mean(1)[:,None]
F['cousins_just_moved']=g21-r21; F['snap_back_week']=g5-r5; F['leader_of_cousins']=l126-np.nan_to_num(gm)
nm=list(F); X=np.lib.format.open_memmap('CR.npy','w+',np.float16,(len(nm),n,m))
for i,k in enumerate(nm): X[i]=np.nan_to_num(rk(np.where(np.isfinite(F[k]),F[k],np.nan)))
X.flush(); pickle.dump(nm,open('cr.pkl','wb')); print(len(nm),'signals',nm)
