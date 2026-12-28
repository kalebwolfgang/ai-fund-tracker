import sys; sys.path.insert(0,'/home/claude/out'); import gm
from f1 import *
import re
d,_=gm.load('contracts'); d=d[d.t!='']; nz=lambda s:re.sub(r'[-./]','',str(s)); sjx={nz(s):j for j,s in enumerate(S_)}; print('old names',[x for x in('ABC','VEC','COR','VVX','UTX','RTN','GLDD','OMI','ABCO','FRC') if x in sjx]); [sjx.setdefault(a,sjx[b]) for a,b in(('COR','ABC'),('VVX','VEC')) if b in sjx]; d['j']=d.t.map(lambda t:sjx.get(nz(t),-1)); print('money that maps to test stocks %.2f'%(d[d.j>=0].usd.sum()/d.usd.sum()),'missing',d[d.j<0].groupby('t').usd.sum().nlargest(8).div(1e9).round(1).to_dict())
d=d[d.j>=0]; JJ=np.unique(d.j.values); full_m=m; m=len(JJ); d['j']=np.searchsorted(JJ,d.j.values); print('contractor columns',m); dod=d.dod.astype(str).str.lower().eq('true').values; day=pd.to_datetime(d.day); days=pd.date_range('2017-10-01','2026-12-31'); N=len(days); base0=days[0]
def daily(col,mask,shift):
    o=np.zeros((N,m),np.float64); k=(day-base0).dt.days.values+shift; g=mask&(k>=0)&(k<N)&np.isfinite(d[col].values); np.add.at(o,(k[g],d.j.values[g]),d[col].values[g]); return o
pos=dict(zip(days.strftime('%Y-%m-%d'),range(N))); ti=np.array([pos.get(c,-1) for c in cal]); on=lambda F:np.where((ti>=0)[:,None],F[np.maximum(ti,0)],np.nan)
dvol=pd.DataFrame(np.nan_to_num(dvx)).rolling(126,min_periods=60).median().values if False else None
if dvol is None:
    c_,s2,C_,H_,V_x,R_x=pickle.load(open('px.pkl','rb')); ix=np.load('sml_base.npz')['ix']; dvol=pd.DataFrame(np.nan_to_num(C_[:,ix[JJ]]*V_x[:,ix[JJ]])).rolling(126,min_periods=60).median().values; assert list(c_)==list(cal)
size=np.maximum(dvol,1e6)
sm=lambda x,k:np.cumsum(x,0)-np.concatenate([np.zeros((k,m)),np.cumsum(x,0)[:-k]]); bk=lambda x,k:np.concatenate([np.full((k,m),np.nan),x[:-k]])
allm=np.ones(len(d),bool)
def make(sd,sc):   # days until defense and civilian money is public
    u=daily('usd',dod,sd)+daily('usd',~dod,sc); w=daily('new_award',dod,sd)+daily('new_award',~dod,sc); n_=daily('n',dod,sd)+daily('n',~dod,sc); cv=daily('usd',~dod,sc)
    q1,y1=sm(u,91),sm(u,364); ok=y1>1e7; old=np.arange(N)>=364+sd; ok=ok&old[:,None]
    G={'quarter vs own usual':q1-bk(y1,91)/4,'quarter vs same quarter last year':q1-bk(q1,364),'year vs year before':y1-bk(y1,364)}
    o={k:on(np.where(ok,x,np.nan))/size for k,x in G.items()}
    o['growth of year, %']=on(np.where(ok,np.log((np.maximum(y1,0)+1e6)/(np.maximum(bk(y1,364),0)+1e6)),np.nan))
    o['lives off the government']=on(np.where(ok,y1,np.nan))/size
    o['big new contracts, 2 months']=on(np.where(ok,sm(w,63),np.nan))/size
    o['civilian money vs usual']=on(np.where(ok&(sm(cv,364)>1e7),sm(cv,91)-bk(sm(cv,364),91)/4,np.nan))/size
    o['more contract actions']=on(np.where(ok,np.log((sm(n_,91)+5)/(bk(sm(n_,364),91)/4+5)),np.nan))
    return o
W=make(93,7); W0=make(1,1); has=np.isfinite(W['lives off the government']); print('contractors that can be bought, by year',{Y:int((has&U[:,JJ])[[i for i,c in enumerate(cal) if c[:4]==Y]].sum(1).mean()) for Y in('2020','2021','2023','2025','2026')})
pickle.dump(({k:x.astype(np.float32) for k,x in W.items()},{k:x.astype(np.float32) for k,x in W0.items()},JJ),open('gk.pkl','wb'))
