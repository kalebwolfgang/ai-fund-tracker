from e1 import *
def account(Qs,a=A,b=Z,look=126,every=63,scale=None,cost=.0015,mode='calm',cap=1.,vs=range(24),detail=False,skip=1.):
    """the whole account the way it would run live. every version holds its own picks; teams are re-split every `every` days"""
    k=len(Qs); nv=len(vs); W=np.zeros((k,nv,m)); S_=np.ones((k,nv))/(k*nv); hold=[[[] for _ in vs] for _ in Qs]; out=np.empty(b-a+1); out[0]=1; sch=[sched(i,'spread out') for i in vs]; hist=[]
    CL=[{} for _ in Qs]
    for t in range(a,b):
        if t>a: pass
        # decisions at close t, filled at t+1 close: same timing as pv
        W*=1+r[t+1]; S_=S_*(1+spr[t+1])
        for j,Q in enumerate(Qs):
            cl=None
            for u,i in enumerate(vs):
                if t-a in sch[u]:
                    if cl is None: QQQ_['old']=Q; clus.cache_clear(); cl=clus(t,'old'); qq=Q[t]; od=[x for x in np.argsort(-qq)[:TOP] if qq[x]>=.85]
                    v=V[i]; kk=[]; cn={}
                    def put(x):
                        c=cl.get(x,-x-1)
                        if cn.get(c,0)<v['cap']: cn[c]=cn.get(c,0)+1; kk.append(x)
                    for x in sorted((x for x in hold[j][u] if qq[x]>=v['keep']),key=lambda x:-qq[x]): put(x)
                    for x in od:
                        if len(kk)>=v['N']: break
                        if x not in kk: put(x)
                    hold[j][u]=kk; tot=W[j,u].sum()+S_[j,u]; e=1.
                    if scale: x_=r[t-62:t+1][:,kk].mean(1)-spr[t-62:t+1]; e=min(1.,scale/(x_.std()*252**.5+1e-9))
                    e=e if kk else 0.; nw=np.zeros(m); nw[kk]=tot*e/max(len(kk),1); ns=tot*(1-e); d=np.abs(nw-W[j,u]).sum()+abs(ns-S_[j,u]); f=1-cost*d/tot; W[j,u]=nw*f; S_[j,u]=ns*f
        if (t-a)%every==0 and mode!='none':
            T_=W.sum((1,2))+S_.sum(1); tot=T_.sum()
            if mode=='calm':
                sd_=[]
                for j in range(k):
                    w=W[j].sum(0); s=S_[j].sum(); h=np.where(w>0)[0]; w_=w[h]/(w.sum()+s); x_=(r[t-look+1:t+1][:,h]*w_).sum(1)+spr[t-look+1:t+1]*(s/(w.sum()+s))-spr[t-look+1:t+1]; sd_.append(x_.std() if len(h) else np.nan)
                sd_=np.array(sd_); sd_=np.where(np.isfinite(sd_)&(sd_>1e-6),sd_,np.nanmax(sd_) if np.isfinite(sd_).any() else 1.); iv=1/sd_; tg=iv/iv.sum(); tg=np.minimum(tg,cap); tg/=tg.sum()
            else: tg=np.ones(k)/k
            hist.append((cal[t],np.round(tg,2))); f=tg*tot/T_; c=cost*np.abs(tg*tot-T_).sum(); W*=f[:,None,None]; S_*=f[:,None]; g=1-c/tot; W*=g; S_*=g
        out[t+1-a]=W.sum()+S_.sum()
    return (out,hist,W,S_) if detail else out
if __name__=='__main__':
    L3=[O,Qn,Qm]
    show('leader, full account sim (limit 10, equal)',account(L3,scale=.10,mode='eq')); p,h,_,_=account(L3,detail=True); show('NEW: full picks, calmer teams get more',p); print('    ',years(p)); print('     money strength/fame/managers:',[(d[:7],x.tolist()) for d,x in h[::4]])
    show('full picks, equal thirds',account(L3,mode='eq'))
    for k in(63,189,252): show(f'calm judged over {k} days',account(L3,look=k))
    for k in(21,126): show(f'money re-split every {k} days',account(L3,every=k))
    show('no team over half',account(L3,cap=.5)); show('swing limit 15',account(L3,scale=.15)); show('swing limit 25',account(L3,scale=.25)); show('double cost',account(L3,cost=.003))
    pd.to_pickle(p,'e3.pkl')
