from ssim import *
XR=np.load('XR.npy',mmap_mode='r'); ni={k:i for i,k in enumerate(nms)}; x=lambda k:np.asarray(XR[:,:,ni[k]],np.float32)
f_=lambda k:np.nan_to_num(x(k))
SIG=(f_('l12_1')+f_('l126')+f_('g200'))/3; FUN=(f_('fact')-f_('fnet'))/2; NEW=f_('drop21')
adv=np.exp(np.where(U,1,0)); A_=f_('adv')+.5    # 0..1 rank of dollars traded
r=np.zeros_like(LV); r[1:]=LV[1:]/LV[:-1]-1
m200=pd.Series(SP).rolling(200,min_periods=150).mean().values; brk=SP>m200
rk=lambda S:np.nan_to_num(pd.DataFrame(np.where(U,S,np.nan)).rank(axis=1,pct=True).values,nan=-1.)
def port(S,a,b,N=30,keep=.8,wt='eq',brake=False,step=21,off=0,cost=.0015,Q=None,cash='SPY'):
    """decide on day t close data, trade at t+1's close. returns daily growth path from a to b, turnover a year"""
    w=np.zeros(U.shape[1]); out=np.empty(b-a+1); out[0]=1; v=1.; pend=None; hold=np.zeros(0,int); to=0; spyw=1.
    for t in range(a,b):
        # move from t to t+1
        g=(w*r[t+1]).sum()+(spyw*spr[t+1]); v*=1+g
        w=w*(1+r[t+1])/(1+g); spyw=spyw*(1+spr[t+1])/(1+g)
        if (t-a-off)%step==0 and t-a>=off:      # known at close t, filled at close t+1
            q=Q[t]; k=[i for i in hold if q[i]>=keep]; c=np.argsort(-q); 
            for i in c:
                if len(k)>=N or q[i]<.9: break
                if i not in k: k.append(i)
            hold=np.array(k,int); nw=np.zeros_like(w); z=np.ones(len(hold)) if wt=='eq' else np.exp(3*A_[t,hold]); exp_=1. if (not brake or brk[t]) else .5
            nw[hold]=exp_*z/z.sum() if len(hold) else 0; ns=(1-exp_)*0 if brake else 0; d=np.abs(nw-w).sum()+abs(ns-spyw); v*=1-cost*d; to+=d/2; w=nw; spyw=ns
        out[t+1-a]=v
    return out,to/((b-a)/252)
def multi(S,a,b,offs=(0,5,10,15),**o):
    Q=rk(S); P=[port(S,a,b,off=s,Q=Q,**o) for s in offs]; return np.mean([p[0] for p in P],0),np.mean([p[1] for p in P])
def st(p,a,b): m=SP[a:b+1]/SP[a]; e=np.diff(np.log(p))-np.diff(np.log(m)); y=(b-a)/252; return ((p[-1]**(1/y)-1)*100,(m[-1]**(1/y)-1)*100,e.mean()/e.std()*252**.5,(p/np.maximum.accumulate(p)-1).min()*100,(m/np.maximum.accumulate(m)-1).min()*100)
T1=(d2('2020-02-03'),d2('2023-12-29')); T2=(d2('2023-12-29'),d2('2025-12-31')); T3=(d2('2025-12-31'),n-1)
SC={'signals':SIG,'funds':FUN,'news':NEW,'signals+funds':SIG+FUN,'signals+news':SIG+NEW/2,'funds+news':FUN+NEW/2,'all three':SIG+FUN+NEW/2}
if __name__=='__main__':
    rows=[]
    for k,S in SC.items():
        for N in(20,40):
            for wt in('eq','big'):
                for bk in(False,True):
                    c=[k,N,wt,bk]
                    for T in(T1,T2): p,to=multi(S,*T,N=N,wt=wt,brake=bk); s=st(p,*T); c+=[s[0]-s[1],s[2],s[3]]
                    rows.append(c+[to])
    d=pd.DataFrame(rows,columns='what N wt brake ex1 ir1 dd1 ex2 ir2 dd2 turn'.split()); d.to_pickle('k2.pkl')
    print('SPY a year and worst drop',[np.round(st(SP[a:b+1]/SP[a],a,b)[1::3],1) for a,b in(T1,T2)])
    print(d.groupby('what')[['ex1','ir1','dd1','ex2','ir2','dd2','turn']].mean().round(2).to_string())
    for c in('N','wt','brake'): print(d.groupby(c)[['ex1','ir1','dd1','ex2','ir2','dd2']].mean().round(2).to_string())
    print(d[d.what=='all three'].round(1).to_string(index=False)); print(d.sort_values('ir1',ascending=False).head(8).round(2).to_string(index=False))
