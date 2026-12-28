from f1 import *
def go(lab,mask):
    ii=np.clip(mo-3-months[0].ordinal,0,len(months)-1); wide=np.nan_to_num(pd.DataFrame(np.where(U,np.log1p(mx)[ii],np.nan)).rank(axis=1,pct=True).values-.5)>=0; ra=lambda x:np.nan_to_num(pd.DataFrame(np.where(U&wide,x,np.nan)).rank(axis=1,pct=True).values-.5); f=lambda s,w=wide:rk(np.where(w,s,-9))
    g=wide&mask[ii]; L=[f(SIG+NEW/2),f(NEW+3e-4*SIG),f(sum(ra(x[ii]) for x in sig4),g)]; p=account(L); show(lab,p); print('  ',years(p),'| new-listing share of manager picks today',np.mean([not mask[ii][-1,i] for i in np.argsort(-L[2][-1])[:30]])); q_m=path(L[2],T,scale=9.); show('    manager team alone',q_m)
h=A2['holders']; go('as live',np.ones_like(h,bool))
for k,lo in((12,1),(12,10),(6,10)): go(f'needs {lo}+ managers {k} months before',np.nan_to_num(b3(h,k),nan=99)>=lo)
