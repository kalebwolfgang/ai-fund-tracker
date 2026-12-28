import e3; from e3 import *
import sys
M=pd.read_csv('/home/claude/ai-fund-tracker/data/sec_funds/moves.csv.xz',dtype={'k':str}); J=pd.read_csv('/home/claude/algo/joined_moves.csv.xz',dtype={'k':str}); ok=pickle.load(open('match.pkl','rb')); S_=[q_[1][i] for i in np.load('sml_base.npz')['ix']]; sj={s:j for j,s in enumerate(S_)}
o_=M[(M.kind=='active')&M.k.isin(J.k)].holders.sum(); n_=J[J.kind=='active'].holders.sum(); print('joined stocks',J.k.nunique(),'manager counts x%.2f'%(n_/o_))
M=pd.concat([M[~M.k.isin(set(J.k))],J]); M=M[(M.kind=='active')&M.k.isin(ok)]; KK=sorted(set(M.k)); kj=np.array([sj.get(ok[k],-1) for k in KK])
A2={}; mx=None
for c in('holders','weight','n_new','n_up','n_down','n_out','pts'):
    a=M.pivot_table(index='mon',columns='k',values=c,aggfunc='sum'); a.index=pd.PeriodIndex(a.index,freq='M'); a=a.reindex(months).reindex(columns=KK).fillna(0).rolling(3).sum().values; o=np.zeros((len(months),m)); g=np.where(kj>=0)[0]
    for j in g: o[:,kj[j]]+=a[:,j]
    A2[c]=o
    if c=='holders': mx=np.zeros((len(months),m)); [np.maximum.at(mx,(slice(None),kj[j]),np.nan_to_num(a[:,j])) if False else mx.__setitem__((slice(None),kj[j]),np.maximum(mx[:,kj[j]],np.nan_to_num(a[:,j]))) for j in g]
us=lambda x:np.stack([b3(x,k) for k in(3,6,9,12)]); H=np.maximum(A2['holders'],1); nw=A2['n_new']/(A2['holders']+3); br=(A2['n_new']+A2['n_up'])/H; ph=A2['pts']/H; cv=np.log(np.maximum(A2['weight'],.01)/H)
sig4=[nw-np.nanmean(us(nw),0),br-np.nanmean(us(br),0),(ph-np.nanmean(us(ph),0))/(np.nanstd(us(ph),0)+.01),cv-b3(cv,3)]
def teams(lag=1,flag=None):
    ii=np.clip(mo-lag-months[0].ordinal,0,len(months)-1); jj=np.clip(mo-(flag or max(lag,1))-months[0].ordinal,2,len(months)-1)
    wide=np.nan_to_num(pd.DataFrame(np.where(U,np.log1p(mx)[jj],np.nan)).rank(axis=1,pct=True).values-.5)>=0; ra=lambda x:np.nan_to_num(pd.DataFrame(np.where(U&wide,x,np.nan)).rank(axis=1,pct=True).values-.5); f=lambda s:rk(np.where(wide,s,-9))
    return [f(SIG+NEW/2),f(NEW),f(sum(ra(x[ii]) for x in sig4))]
if __name__=='__main__':
    for lab,a,b in(('ALL FIXED, manager data on time',1,3),('all fixed, wide filter also on time',1,1),('2 months late',3,3),('5 months late',6,6)):
        L=teams(a,b); p,h,_,_=account(L,detail=True); show(lab,p); print('     ',years(p)); 
        if a==1 and b==3: pickle.dump((L,p),open('f1.pkl','wb')); print('money',h[-1])
    e=p/base
