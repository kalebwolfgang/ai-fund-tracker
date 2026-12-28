import os,sys; os.chdir('/home/claude/long'); sys.path[:0]=['/home/claude/long','/home/claude/ai-fund-tracker']
from sw3 import *; from sw6 import stag,v
q=v(s=3,x=2,p=2); q8=v(s=2,x=2,p=2); qa=v(s=3,x=2); qs=v(s=3,x=2,t=3)
for lab,qq in(('CHAMP 12, take30, sell<40',q),('no take',qa),('stop18',qs),('8',q8)):
    print('\n',lab)
    for nm in list(BD)[:4]:
        L=[]
        for B,ky in zip(BD[nm],[x[1] for x in O if x[0]=={'IND1':'IND','IND2':'IND','SP g':'SP','Nasd':'NQ'}[nm[:4]] and (x[1]<1977 if nm[:4]=='IND1' else x[1]>=1977 if nm[:4]=='IND2' else True)]):
            r,a,m,tt,iv=runrule([B],qq); L.append((ky,np.prod(1+r)-1,np.prod(1+m)-1,np.prod(1+a)-1,tt[0],tt[5],tt[4],tt[1]))
        D=pd.DataFrame(L,columns='y r m a n w d wm'.split()); dec=D.groupby(D.y//10*10).apply(lambda x:pd.Series({'rule':((1+x.r).prod()**(1/len(x))-1)*100,'mkt':((1+x.m).prod()**(1/len(x))-1)*100,'grp':((1+x.a).prod()**(1/len(x))-1)*100})); r,a,m,tt,iv=runrule(BD[nm],qq); s=stats(r,a,m); mc=np.cumprod(1+m); print(nm,'rule %.1f mkt %.1f grp %.1f drop %.0f (market drop %.0f) sharpe %.2f mkt %.2f'%(*s[:4],(mc/np.maximum.accumulate(mc)-1).min()*100,s[4],m.mean()/m.std()*252**.5),'years ahead %d of %d'%((D.r>D.m).sum(),len(D)),'trades made money %.0f%% beat mkt %.0f%% days %.0f per yr %.0f'%(D.w.sum()/D.n.sum()*100,D.wm.sum()/D.n.sum()*100,D.d.sum()/D.n.sum(),D.n.mean())); print(dec.round(1).T.to_string())
    # after tax, taxable account: short-term 28%, SPY 1.3% dividend taxed 19% a year, gain taxed 19% at the end of 10 years
    t=stag(BD['Your 100 topics'],qq); print('your topics',t.mean(0).round(1),'worst start',t[:,0].min().round(0),'best',t[:,0].max().round(0))
    for i,B in enumerate(BD['Your stocks, blind groups']): u=stag([B],qq); print('  blind half',i+1,'rule %.0f avg group %.0f SPY %.0f'%tuple(u.mean(0)[:3]))
# thirds of your period
r=[];B=BD['Your 100 topics'][0]
for o in range(0,45,3):
    x,a,m,_,_=runrule([(*B[:6],B[6]+o)],q); r.append(np.r_[np.full(o,np.nan),x])
idx=k1[3].index[B[6]:]; R=pd.DataFrame(np.array(r).T,index=idx); m=pd.Series(B[1][B[6]:],idx); a=pd.Series(B[0][B[6]:].mean(1),idx); 
for lo,hi in((20250901,20260101),(20260101,20260401),(20260401,20260701),(20260701,20261001),(20261001,20270101)): 
    z=(idx>=lo)&(idx<hi); f=lambda s:((1+s[z]).prod()-1)*100; print(lo,'rule %.0f avg topic %.0f SPY %.0f'%(f(R).mean(),f(a),f(m)))
# luck: same rule, scores slid in time and moved to other topics
rr,mm,E,K,X,g,b=B; rng=np.random.default_rng(1); real=stag([B],q)[:,0].mean(); c=[]
for _ in range(300):
    k=int(rng.integers(30,340)); p=int(rng.integers(5,95)); sh=lambda Z:np.concatenate([Z[:,:b],np.roll(np.roll(Z[:,b:],k,axis=1),p,axis=2)],axis=1); c.append(stag([(rr,mm,sh(E[[9]*15]),sh(K[[3]*10]),sh(X[[2]*8]),g,b)],q,offs=(0,15,30))[:,0].mean())
print('real %.0f, scrambled scores median %.0f, 95th %.0f, as good by luck %.0f%%'%(real,np.median(c),np.percentile(c,95),np.mean(np.array(c)>=real)*100))
