from k7 import *
q_=pickle.load(open('px.pkl','rb')); sy=q_[1]; G=lambda s:np.nan_to_num(q_[5][:,sy.index(s)]).astype(float); have=[s for s in('GLD','TLT','IEF','QQQ','EFA','XLU','XLV','XLP','UUP','HYG') if s in sy]; AS={s:G(s) for s in have}; print('other assets',have); BASE=SIG+NEW/2; O=dict(cap=3,scale=.10)
QQQ_['many']=QQQ_['old']
# how the idle money moves: replace SPY's return for the idle part
def idle(p_idle):
    global spr
    import k7,k6
    return p_idle
def dual(cands,look=126,step=21,cashr=0.0):
    C_={'SPY':spr,**{s:AS[s] for s in cands}}; L={k:np.cumsum(np.log1p(v)) for k,v in C_.items()}; o=np.zeros(n); cur='SPY'
    for t in range(1,n):
        o[t]=C_[cur][t] if cur else 0.
        if t%step==0 and t>look+1: m={k:L[k][t]-L[k][t-look] for k in L}; b=max(m,key=m.get); cur=b
    return o
def port3(key,a,b,N=20,keep=.8,cap=3,scale=.10,step=21,off=0,cost=.0015,idler=None,maxe=1.,dip=None,pool=.93,smooth=None):
    Q=QQQ_[key]; id_=spr if idler is None else idler; w=np.zeros(U.shape[1]); out=np.empty(b-a+1); out[0]=1; v=1.; hold=[]; s_=1.; to=0
    for t in range(a,b):
        g=(w*r[t+1]).sum()+s_*id_[t+1]-(max(0,-s_)*.0+0); v*=1+g; w=w*(1+r[t+1])/(1+g); s_=s_*(1+id_[t+1])/(1+g)
        if (t-a-off)%step==0 and t-a>=off:
            q=Q[t]; cl=clus(t,key); k=[]; cn={}
            def put(i):
                c=cl.get(i,-i-1)
                if cn.get(c,0)<cap: cn[c]=cn.get(c,0)+1; k.append(i)
            for i in sorted((i for i in hold if q[i]>=keep),key=lambda i:-q[i]): put(i)
            od=np.argsort(-q)[:TOP]
            if dip is not None: od=[i for i in od if q[i]>=pool]; od=sorted(od,key=lambda i:dip[t,i])
            for i in od:
                if len(k)>=N or q[i]<.85: break
                if i not in k: put(i)
            hold=k; h=np.array(k,int); z=np.ones(len(h))/len(h); x=(r[t-62:t+1,h]*z).sum(1)-spr[t-62:t+1]; e=min(maxe,scale/(x.std()*252**.5+1e-9)) if scale else 1.
            nw=np.zeros_like(w); nw[h]=z*e; ns=1-e; d=np.abs(nw-w).sum()+abs(ns-s_); v*=1-cost*d; to+=d/2; w=nw; s_=ns
        out[t+1-a]=v
    return out,to/((b-a)/252)
def many_(key,T,offs=(0,5,10,15),**o): return np.mean([port3(key,*T,off=s,**o)[0] for s in offs],0)
def rep(nm,fn):
    L=[]
    for T in(T1,T2): s=st(fn(T),*T); L+=[s[0]-s[1],s[2],s[3]]
    p=fn((T1[0],T2[1])); s=st(p,T1[0],T2[1]); l=np.diff(np.log(p)); print(f"{nm:56} 20-23 {L[0]:+5.1f} ({L[1]:+.2f}) dd {L[2]:.0f} | 24-25 {L[3]:+5.1f} ({L[4]:+.2f}) dd {L[5]:.0f} | return/risk {l.mean()/l.std()*252**.5:.2f}",flush=True)
mixer=lambda ws,T:sum(w*(q/q[0]) for w,q in ws)
def rebal(ps,ws,every=21):    # keep a blend at its weights, monthly
    R_=[p[1:]/p[:-1]-1 for p in ps]; v=1.; o=[1.]; w=np.array(ws,float)
    for t in range(len(R_[0])):
        g=sum(w[i]*R_[i][t] for i in range(len(w))); v*=1+g; w=np.array([w[i]*(1+R_[i][t])/(1+g) for i in range(len(w))]); o.append(v)
        if t%every==every-1: w=np.array(ws,float)
    return np.array(o)
if __name__=='__main__':
    rep('RULE',lambda T:many_('old',T)); rep('SPY',lambda T:SP[T[0]:T[1]+1]/SP[T[0]])
    print('- blend of versions'); V=[dict(N=N,cap=c,step=s,keep=k) for N in(10,20,30) for c in(3,4) for s in(21,42) for k in(.7,.85)]
    rep('all 24 versions blended',lambda T:np.mean([many_('old',T,offs=(0,10),**v) for v in V],0))
    for x in('l5','l21'):
        for pool in(.9,.95): rep(f'buy the weakest {x} among top {100-pool*100:.0f}%',lambda T:many_('old',T,dip=f_(x),pool=pool))
    print('- idle money'); 
    for c in(['GLD'],['TLT'],['QQQ'],['GLD','TLT'],['GLD','IEF','QQQ'],['XLU','XLP','XLV']):
        c=[x for x in c if x in AS]; d=dual(c); rep('idle in the strongest of SPY + '+'/'.join(c),lambda T:many_('old',T,idler=d))
    rep('idle in QQQ',lambda T:many_('old',T,idler=AS['QQQ'])); rep('idle in gold',lambda T:many_('old',T,idler=AS['GLD'])); rep('idle in cash',lambda T:many_('old',T,idler=np.zeros(n)))
    print('- a steady slice in gold or bonds, kept level each month'); 
    for w in(.1,.2,.3): rep(f'{w:.0%} gold',lambda T:rebal([many_('old',T),np.cumprod(1+AS['GLD'][T[0]:T[1]+1])/(1+AS['GLD'][T[0]])],[1-w,w])); rep(f'{w:.0%} bonds',lambda T:rebal([many_('old',T),np.cumprod(1+AS['TLT'][T[0]:T[1]+1])/(1+AS['TLT'][T[0]])],[1-w,w]))
