import pickle,numpy as np,pandas as pd,numba as nb,sys
cal,sy,C,H,V,R=pickle.load(open('/home/claude/algo/px.pkl','rb')); FN,G,vint=pickle.load(open('/home/claude/algo/G.pkl','rb')); F=np.load('/home/claude/algo/F.npy',mmap_mode='r'); fi={k:i for i,k in enumerate(FN)}
W=F.shape[2]; n=len(cal); NG=len(G); spyr=np.nan_to_num(R[:,sy.index('SPY')]); SP=np.cumprod(1+spyr).astype(np.float64); LV=np.cumprod(1+np.nan_to_num(R).astype(np.float64),0)
gvi=np.array([g[0] for g in G]); q0=np.array(vint)-1; mx=max(len(g[2]) for g in G); MEM=np.full((NG,mx),-1,np.int32)
for i,g in enumerate(G): MEM[i,:len(g[2])]=g[2]
ML=np.array([len(g[2]) for g in G],np.int32); first=np.searchsorted(gvi,np.arange(len(vint)+1)).astype(np.int64)
OV=np.zeros((NG,NG),np.float32); mb=np.zeros((NG,len(sy)),np.float32)
for i,g in enumerate(G): mb[i,g[2]]=1
OV=(mb@mb.T)/np.minimum(ML[:,None],ML[None,:]); DAY=np.array([int(c.replace('-','')) for c in cal]); d2=lambda s:int(np.searchsorted(cal,s))
@nb.njit(cache=True)
def _run(S,OKB,X,q0,first,gvi,MEM,ML,OV,LV,SP,t0,t1,spots,th,cap,trail,tafter,cost,szp,cool,maxov,maxhold):
    nV=len(q0); W=S.shape[1]; cash=np.full(spots,1.0/spots); at=np.full(spots,t0); top=np.full(spots,-1); pk=np.zeros(spots); path=np.empty(t1-t0+1); ps=np.zeros(spots,nb.boolean); pb=np.full(spots,-1); npb=0; last=np.full(S.shape[0],-999); TR=np.empty((4000,6)); nt=0; v=0; val=np.empty(spots)
    def_g=0.0
    for t in range(t0,t1+1):
        for k in range(spots):
            g=top[k]
            if g<0: val[k]=cash[k]*SP[t]/SP[at[k]]
            else:
                s=0.0
                for m in range(ML[g]): s+=LV[t,MEM[g,m]]/LV[at[k],MEM[g,m]]
                val[k]=cash[k]*s/ML[g]
        for k in range(spots):
            if ps[k]:
                if nt<4000: TR[nt,0]=top[k];TR[nt,1]=at[k];TR[nt,2]=t;TR[nt,3]=val[k]/cash[k]*(1-cost)**2-1;TR[nt,4]=SP[t]/SP[at[k]]-1;TR[nt,5]=pk[k]; nt+=1
                last[top[k]]=t; cash[k]=val[k]*(1-cost); val[k]=cash[k]; top[k]=-1; at[k]=t; pk[k]=0; ps[k]=False
        # refill free spots with waiting buys; money in free spots is pooled so bigger scores can get more
        if npb>0:
            fr=0; pool=0.0
            for k in range(spots):
                if top[k]<0: fr+=1; pool+=val[k]
            ws=0.0
            for b in range(min(npb,fr)): 
                g=pb[b]; ws+=np.exp(szp*S[g,t-1-q0[gvi[g]]]) 
            b=0; used=0.0; nb_=min(npb,fr); each=pool/fr if fr>0 else 0
            for k in range(spots):
                if top[k]<0 and b<nb_:
                    g=pb[b]; a=each*nb_*np.exp(szp*S[g,t-1-q0[gvi[g]]])/ws if szp!=0 else each
                    cash[k]=a*(1-cost); val[k]=cash[k]; top[k]=g; at[k]=t; pk[k]=0; b+=1; used+=a
                elif top[k]<0: cash[k]=each; val[k]=each; at[k]=t
            npb=0
        path[t-t0]=val.sum()
        if t==t1: break
        while v+1<nV and q0[v+1]<=t: v+=1
        cnt=0
        for k in range(spots):
            g=top[k]
            if g<0: continue
            tau=t-q0[gvi[g]]; G_=val[k]/cash[k]-1; pk[k]=max(pk[k],G_)
            if tau>=W-3 or X[g,tau] or G_>=cap or (pk[k]>=tafter and 1+G_<(1+pk[k])*(1-trail)) or t-at[k]>=maxhold: ps[k]=True
            else: cnt+=1
        need=spots-cnt
        if need>0:
            tau=t-q0[v]
            if tau<W:
                lo,hi=first[v],first[v+1]; o=np.argsort(-S[lo:hi,tau])
                for z in o:
                    g=lo+z
                    if npb>=need or not S[g,tau]>=th: break
                    if not OKB[g,tau] or t-last[g]<cool: continue
                    bad=False
                    for k in range(spots):
                        if top[k]>=0 and OV[g,top[k]]>maxov: bad=True;break
                    if bad: continue
                    for b in range(npb):
                        if OV[g,pb[b]]>maxov: bad=True;break
                    if bad: continue
                    pb[npb]=g; npb+=1
    return path,TR[:nt]
def run(S,OKB,X,t0,t1,spots=12,th=.6,cap=9.,trail=1.,tafter=0.,cost=.0015,szp=0.,cool=5,maxov=.4,maxhold=9999):
    return _run(np.nan_to_num(S,nan=-9.).astype(np.float64),OKB,X,q0,first,gvi,MEM,ML,OV,LV,SP,t0,t1,spots,th,cap,trail,tafter,cost,szp,cool,maxov,maxhold)
f=lambda k:np.asarray(F[fi[k]])
yr=lambda p,m:((p[-1]/p[0])/(m[-1]/m[0]))**(252/(len(p)-1))*100-100
def ann(p): return (p[-1]/p[0])**(252/(len(p)-1))*100-100
dd=lambda p:(p/np.maximum.accumulate(p)-1).min()*100
