from f1 import *
L,wide,W=pickle.load(open('wk.pkl','rb')); G=U&wide
ra=lambda x:np.nan_to_num(pd.DataFrame(np.where(G,x,np.nan)).rank(axis=1,pct=True).values-.5); f=lambda s,has:rk(np.where(wide&has,s,-9))
has=np.isfinite(W['month vs year'])
# does it order stocks at all? average rank link with what the stock did against the others over the next month / quarter
lr=np.log1p(np.clip(r,-.9,1.5)); cs=np.cumsum(lr,0)
def ic(x,h,a,b):
    o=[]
    for t in range(a,min(b,len(cal)-h-2),h//2+1):
        k=G[t]&np.isfinite(x[t]); y_=cs[t+1+h,k]-cs[t+1,k]; z_=x[t,k]
        if k.sum()>100: o.append(np.corrcoef(pd.Series(z_).rank(),pd.Series(y_).rank())[0,1])
    o=np.array(o); return o.mean()*100,o.mean()/o.std()*len(o)**.5/1.4
B=T1[1]
W['month vs year, price quiet']=ra(W['month vs year'])-ra(SIG); W['month vs year + strength']=ra(W['month vs year'])+ra(SIG)
print('link with later returns (x100; t): 2020-23 1mo, 3mo | 2024-26 1mo, 3mo')
for k,x in {**W,'(strength, for scale)':SIG}.items(): x=np.where(has,x,np.nan); print(f'  {k:34}',' '.join('%+5.1f (%+.1f)'%ic(x,h,a,b) for a,b in((A,B),(B,Z)) for h in(21,63)),flush=True)
base3=account(L); show('NOW: three teams',base3)
P={}
for k,x in W.items():
    q_=f(ra(x)+3e-4*ra(SIG),has&np.isfinite(x)); P[k]=(q_,path(q_,T,scale=9.)); show('alone: '+k,P[k][1])
pickle.dump((base3,{k:a[1] for k,a in P.items()}),open('wt.pkl','wb'))
