exec(open('gt.py').read().split("lr=np.log1p")[0]); import time
B=T1[1]; keep={}
def go(n,Ls): p=account(Ls); keep[n]=p; e=np.diff(np.log(p))-np.diff(np.log(base3)); show(n,p); print('      against now: 20-23 %+.1f  24-26 %+.1f /yr'%tuple(x.mean()*25200 for x in(e[:T1[1]-A],e[T1[1]-A:])),flush=True)
rs=lambda x:rr(x,G); n_='big new contracts, 2 months'; ra=lambda x:np.nan_to_num(pd.DataFrame(np.where(U&wide,x,np.nan)).rank(axis=1,pct=True).values-.5); S0=SIG+NEW/2; wd=lambda s:rk(np.where(wide,s,-9)); st_=ra(SIG)
for k in(n_,'quarter vs same quarter last year','quarter vs own usual','lives off the government','civilian money vs usual'): go('+4th team: '+k,L+[f(rs(W[k]))])
go('+4th: big new contracts and strong',L+[f(rs(W[n_])+st_)]); go('+4th: growing money and strong',L+[f(rs(W['quarter vs same quarter last year'])+st_)])
c=rs(W[n_]); go('strength: + big new contracts',[wd(S0+c/2),L[1],L[2]]); go('fame: + big new contracts',[L[0],wd(L[1]-.5+c/2),L[2]]); go('managers: + big new contracts',[L[0],L[1],wd(L[2]-.5+c/2)])
o=[];o2=[]
for s in range(6):
    g_=np.random.default_rng(s); cur=g_.normal(size=m); b=np.zeros((len(cal),m),np.float32)
    for t in range(len(cal)):
        if t%5==0: cur=.9*cur+.436*g_.normal(size=m)
        b[t]=cur
    Q=f(b); p=path(Q,T,scale=9.); o.append(ann(p,T)); 
    p=account(L+[Q]); o2.append(ann(p,T)); 
print('random contractors alone, vs SPY',np.round(o,1),'| as 4th team',np.round(o2,1)); pickle.dump(keep,open('gt2.pkl','wb'))
