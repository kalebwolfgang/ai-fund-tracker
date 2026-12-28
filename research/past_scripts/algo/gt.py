from f1 import *
L,wide,_=pickle.load(open('wk.pkl','rb')); w1,w0,JJ=pickle.load(open('gk.pkl','rb'))
def big(x): o=np.full((len(cal),m),np.nan,np.float32); o[:,JJ]=x; return o
W={k:big(x) for k,x in w1.items()}; W0={k:big(x) for k,x in w0.items() if k in('quarter vs own usual','big new contracts, 2 months','quarter vs same quarter last year')}; has=np.isfinite(W['lives off the government']); G=U&has
rr=lambda x,g:np.nan_to_num(pd.DataFrame(np.where(g,x,np.nan)).rank(axis=1,pct=True).values-.5)
f=lambda s:rk(np.where(has,s,-9)); base3=pickle.load(open('wt.pkl','rb'))[0]; show('NOW: three teams',base3); B=T1[1]
lr=np.log1p(np.clip(r,-.9,1.5)); cs=np.cumsum(lr,0)
def ic(x,h,a,b):
    o=[]
    for t in range(a,min(b,len(cal)-h-2),h//2+1):
        k=G[t]&np.isfinite(x[t]); y_=cs[t+1+h,k]-cs[t+1,k]
        if k.sum()>60: o.append(np.corrcoef(pd.Series(x[t,k]).rank(),pd.Series(y_).rank())[0,1])
    o=np.array(o); return o.mean()*100,o.mean()/o.std()*len(o)**.5/1.4
for lab,Q in(('AS PUBLIC (90 days late for defense)',W),('IF KNOWN NEXT DAY (not possible)',W0)):
    print(lab); [print(f'  {k:36}',' '.join('%+5.1f (%+.1f)'%ic(x,h,a,b) for a,b in((A,B),(B,Z)) for h in(21,63)),flush=True) for k,x in Q.items()]
P={}
def grp(g):   # equal weight of a group, re-set daily, no costs
    o=[1.]; [o.append(o[-1]*(1+np.nan_to_num(r[t+1])[g[t]].mean())) for t in range(A,Z)]; return np.array(o)
show('all contractors, equal',grp(G)); show('all stocks, equal',grp(U))
for k,x in W.items(): q_=f(rr(x,G)); P[k]=q_; show('alone: '+k,path(q_,T,scale=9.))
pickle.dump(P,open('gt.pkl','wb'))
