from k7 import *
sy=pickle.load(open('px.pkl','rb'))[1]; ixs=np.load('sml_base.npz')['ix']; names=[sy[i] for i in ixs]; ok=pickle.load(open('match.pkl','rb')); ni_={s:i for i,s in enumerate(names)}
M=pd.read_csv('/home/claude/ai-fund-tracker/data/sec_funds/moves.csv.xz',dtype={'k':str}); M=M[M.k.isin(ok)]; M['j']=M.k.map(ok).map(ni_); M=M.dropna(subset=['j']); M['j']=M.j.astype(int); pm=pd.period_range('2019-06','2026-12',freq='M'); pi={str(p):i for i,p in enumerate(pm)}; M['i']=M.mon.map(pi); M=M.dropna(subset=['i']); M['i']=M.i.astype(int)
def cube(kind,col):
    a=np.zeros((len(pm),len(names))); q=M[M.kind==kind] if kind else M; np.add.at(a,(q.i.values,q.j.values),q[col].fillna(0).values); return a
tr3=lambda a:np.stack([a[max(0,i-3):i].sum(0) for i in range(len(pm))])          # filed in the 3 months before this one
C3={(k,c):tr3(cube(k,c)) for k in('active','topic') for c in('holders','weight','pts','n_new','n_up','n_down','n_out')}
di=np.array([pi.get(c[:7],0) for c in cal]); day=lambda x:x[di]; J=lambda x:rr(day(x).astype(np.float32))
ah,aw=C3['active','holders'],C3['active','weight']; conv=np.where(ah>=5,aw/np.maximum(ah,1),np.nan)
def lag(x,k): return np.concatenate([np.full((k,x.shape[1]),np.nan),x[:-k]])
E_={'conviction (avg size of the bet)':J(conv),'conviction rising (6 mo)':J(conv-lag(conv,6)),'active points in':J(C3['active','pts']/np.maximum(ah,1)),'more managers than a year ago':J(np.log((ah+3)/(lag(ah,12)+3))),'active net buyers':J((C3['active','n_new']+C3['active','n_up']-C3['active','n_down']-C3['active','n_out'])/np.maximum(ah,5)),'theme funds net buyers':J((C3['topic','n_new']+C3['topic','n_up']-C3['topic','n_down']-C3['topic','n_out'])/np.maximum(C3['topic','holders'],3)),
'weak last week':-f_('l5'),'weak last month':-f_('l21'),'no lottery days':-f_('maxday'),'calm':-f_('vol126'),'near 1 year high':f_('hi252'),'group strong 6 mo':f_('grp_l126'),'group score':f_('grp_score'),'strong on quiet days':f_('quietret'),'strong on news days':f_('newsret'),'name drops growing':f_('dropr21'),'headlines, plain count':f_('head21'),'buyers in charge':f_('upv'),'volume calm':-f_('volx21')}
BASE=SIG+NEW/2; yr=np.array([c[:4] for c in cal]); O=dict(cap=3,scale=.10)
if __name__=='__main__':
    pickle.dump({k:v.astype(np.float16) for k,v in E_.items()},open('E_.pkl','wb'),protocol=5)
    Y=np.load('Y21.npy'); L=[]
    # does it help INSIDE the strong, widely owned stocks we would pick from?
    QB=rk(no(BASE,~many)); 
    for k,x in E_.items():
        c={y:[] for y in('2020','2021','2022','2023','2024','2025')}
        for t in range(d2('2020-02-03'),d2('2025-11-25'),10):
            o=np.where((QB[t]>.85)&np.isfinite(Y[t]))[0]
            if len(o)<40: continue
            a=x[t,o]; hi=a>=np.quantile(a,.67); lo=a<=np.quantile(a,.33); yy=np.clip(Y[t,o],-1,1.5); c[yr[t]].append(yy[hi].mean()-yy[lo].mean())
        v=[np.mean(q)*1200 if q else np.nan for q in c.values()]; L.append((k,*v,np.nanmean(v),sum(np.array(v)>0)))
    print('top third minus bottom third among candidates, points a year, by year'); print(pd.DataFrame(L,columns=['what','20','21','22','23','24','25','avg','good years']).sort_values('avg',ascending=False).round(0).to_string(index=False))
    ev('RULE','old',**O)
    for k,x in E_.items():
        QQQ_[k]=rk(no(BASE+x/2,~many)); ev('+ '+k,k,**O); del QQQ_[k]; clus.cache_clear()
