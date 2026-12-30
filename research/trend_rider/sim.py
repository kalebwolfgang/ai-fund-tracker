import numpy as np,pickle
from eng import *
V=np.load(B+'V.npy',mmap_mode='r'); R=np.load(B+'R.npy'); R=np.nan_to_num(R); PX=np.isfinite(PRICE); a0=day('2012-01-03'); LC=np.cumsum(np.log1p(R),0,dtype=np.float32); SC=np.cumsum(np.log1p(SPY)); _c=np.cumsum(np.exp(LC),0,dtype=np.float64); ABV=np.zeros(R.shape,bool); ABV[200:]=np.exp(LC[200:])>(_c[200:]-_c[:-200])/200; del _c
GG=pickle.load(open(B+'groups.pkl','rb'))
def sim(top,L,X,n,conf='none',kind='G',off=0,log=None,cost=None,share=2,ex='',floor=0.,tog=0.):
    c=cost if cost is not None else(.0015 if top==1000 else .004); idle=1.; bs=[]; eq=[1.]; todo_buy=[]; 
    for t in range(a0+off,N-1):
        # trade decided yesterday happens at today's close t (buy at close t, earn from t+1)
        new=[]
        for b in bs:
            if b['sell']:
                v=b['w'].sum(); idle+=v*(1-c); 
                if log is not None: log.append((b['t0'],t,tuple(b['j']),v*(1-c)/b['c0'],b['L0'],b['hi']/b['s0']))
            else: new.append(b)
        bs=new
        for g in todo_buy:
            tot=idle+sum(b['w'].sum() for b in bs); m=min(tot/n,idle)
            if m<tot/n*.3: continue
            g=[j for j in g if PX[t,j]]
            if len(g)==0: continue
            idle-=m; w=np.full(len(g),m*(1-c)/len(g)); bs.append(dict(j=np.array(g),w=w,hi=w.sum(),s0=w.sum(),c0=m,t0=t,L0=np.log1p(SPY[:t+1]).sum(),sell=False))
        todo_buy=[]
        # decide at close t
        for b in bs:
            v=b['w'].sum()
            if v<b['hi']*(1-X): b['sell']=True
            if ex and (t-a0-off)%21==0 and t-b['t0']>=20:
                j=b['j']
                if ex=='C': 
                    if ABV[t,j].sum()<len(j)/2: b['sell']=True
                else:
                    k=63 if ex=='A' else 126
                    if np.log(np.mean(np.exp(LC[t,j]-LC[t-k,j])))<SC[t]-SC[t-k]: b['sell']=True
        if (t-a0-off)%21==0 and (top,t) in GG:
            d=GG[top,t][L]; keep=[b for b in bs if not b['sell']]; held=set(j for b in keep for j in b['j']); free=n*(6 if kind=='own' else 1)//(6 if kind=='own' else 1)-len(keep)
            just=set(j for b in bs if b['sell'] for j in b['j'])
            cand=d['G'] if kind=='G' else d['rnd'] if kind=='rnd' else d['own'].reshape(-1,1)
            for i,g in enumerate(cand):
                if free<=0: break
                if kind!='own' and (d['med'][i]<floor or (tog and d['co'][i]<tog)): continue
                if kind=='own' and floor and LC[t,g[0]]-LC[t-L,g[0]]-SC[t]+SC[t-L]<floor: continue
                if kind=='G' and conf=='speed' and d['speed'][i]<3: continue
                if kind=='G' and conf=='news' and d['news'][i]<3: continue
                g=list(dict.fromkeys(int(j) for j in g)); 
                if sum(j in held for j in g)>(share if kind!='own' else 0) or sum(j in just for j in g)>share: continue
                g=[j for j in g if j not in held]; todo_buy.append(g); held|=set(g); free-=1
        # earn day t+1
        for b in bs:
            dead=~PX[t+1,b['j']]; b['w']*=1+R[t+1,b['j']]
            if dead.any():      # bought out or failed: what is left goes to SPY, the group's high shrinks with it
                tot=b['w'].sum(); x=b['w'][dead].sum(); idle+=x; k=~dead; b['hi']*=(tot-x)/max(tot,1e-12); b['j']=b['j'][k]; b['w']=b['w'][k]
                if not k.any(): b['sell']=True
            b['hi']=max(b['hi'],b['w'].sum())
        idle*=1+SPY[t+1]; eq.append(idle+sum(b['w'].sum() for b in bs))
    if log is not None:
        for b in bs: log.append((b['t0'],N-1,tuple(b['j']),b['w'].sum()/b['c0'],b['L0'],b['hi']/b['s0']))
    return np.array(eq)
def runs(**k):
    n=[sim(off=o,**k) for o in(0,7,14)]; m=min(map(len,n)); return np.mean([x[len(x)-m:]/x[len(x)-m] for x in n],0),N-m
