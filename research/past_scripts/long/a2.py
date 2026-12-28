import numpy as np,pandas as pd,pickle,ctypes,itertools,time,sys
L=ctypes.CDLL('./eng.so')
def pack(Z): return (Z.astype(np.uint64)<<np.arange(Z.shape[1],dtype=np.uint64)).sum(1,dtype=np.uint64)
class Bed:
    def __init__(s,X,m,c,x,R,z,eras,H=5,start=600,off=0):
        s.names=list(c); s.xn=list(x)+['stop 10% off lead','stop 15% off lead','stop 20% off lead']; ix=np.arange(start+off,len(X)-H-1,H); s.ix=ix; s.N=X.shape[1]; s.W=len(ix); lx=np.log1p(X.fillna(0).values).cumsum(0); lm=np.log1p(m.values).cumsum()
        s.ret=np.expm1(lx[ix+1+H]-lx[ix+1]).astype(np.float32); s.mk=np.expm1(lm[ix+1+H]-lm[ix+1]).astype(np.float32); s.ok=pack(np.isfinite(z.values[ix])&X.notna().values[ix+1])
        s.c=np.stack([pack(v.values[ix]) for v in c.values()]); s.x=np.stack([pack(v.fillna(False).values[ix]) for v in x.values()]); s.line=np.nan_to_num(R.values[ix]).astype(np.float32); s.rank=np.argsort(-np.nan_to_num(z.values[ix],nan=-99),axis=1).astype(np.uint8); s.d=X.index.values[ix]
        s.era=np.full(s.W,-1,np.int32); 
        for i,(a,b) in enumerate(eras): s.era[(s.d>=a)&(s.d<=b)]=i
        s.NE=len(eras)
    def run(s,rules,cost=.001,path=False,cond=None):
        r=np.ascontiguousarray(np.array(rules,np.int32)); S=len(r); out=np.zeros((S,s.NE,7),np.float32); P=np.zeros((S,s.W),np.float32) if path else None; p=lambda a:a.ctypes.data_as(ctypes.c_void_p) if a is not None else None
        c=s.c if cond is None else np.ascontiguousarray(cond)
        L.run(s.W,s.N,len(c),p(c),len(s.x),p(np.ascontiguousarray(s.x)),p(s.ok),p(s.ret),p(s.mk),p(s.line),p(s.rank),p(s.era),s.NE,S,p(r),ctypes.c_float(cost),p(out),p(P)); return (out,P) if path else out
    def nm(s,r): return ' + '.join(s.names[k] for k in r[:3] if k>=0)+' | out: '+s.xn[r[3]]+' | max '+str(r[4])
ER=[(19290101,19630630),(19630701,19941231),(19950101,20091231),(20100101,20251231)]
def allrules(nq,nt,nx,caps=(3,5,8)):
    E=set()
    for a in range(nt):
        E.add((a,-1,-1)); 
        for b in range(nq):
            if b!=a: E.add(tuple(sorted((a,b),reverse=False))+(-1,))
            for d in range(b+1,nq):
                if a not in(b,d): E.add(tuple(sorted((a,b,d))))
    return [e+(x,k) for e in E for x in range(nx) for k in caps]
if __name__=='__main__':
    X,m,c,nt,x,R,P,z=pickle.load(open('A.pkl','rb')); B=Bed(X,m,c,x,R,z,ER); ru=allrules(len(c),nt,len(B.xn)); print('rules',len(ru),'weeks',B.W,[int((B.era==i).sum()) for i in range(4)]); t=time.time(); o=B.run(ru); print('sec',time.time()-t); pickle.dump((ru,o),open('A2.pkl','wb'))
    ru=np.array(ru); yr=o[:,:,0]*5200; tt=o[:,:,0]/np.maximum(o[:,:,1],1e-9)*np.sqrt([max((B.era==i).sum(),1) for i in range(4)]); ok=o[:,1,3]>.8
    print('all combos: median extra/yr by era',np.median(yr[ok],0).round(2),'share positive',(yr[ok]>0).mean(0).round(2)); print('rank tie train->later',[round(np.corrcoef(tt[ok,1].argsort().argsort(),tt[ok,j].argsort().argsort())[0,1],2) for j in(0,2,3)])
    top=np.argsort(-np.where(ok,tt[:,1],-9))[:2000]; print('top 2000 in 1963-94: later extra/yr',yr[top].mean(0).round(2),'share positive',(yr[top]>0).mean(0).round(2))
    for i in top[[0,1,2,5,10,20,50,100,200,400]]: print(yr[i].round(1),tt[i].round(1),'trades/yr %.0f held %.1f'%(o[i,1,2],o[i,1,3]),B.nm(ru[i]))
    # ingredient lift: average t with the ingredient minus without, three-way with same trend/exit/cap mix
    print('INGREDIENT LIFT, extra points a year, by era [1929-63, 1963-94, 95-09, 10-25]'); base=yr[ok]; rr=ru[ok]; F=[]
    for k in range(len(c)):
        h=(rr[:,:3]==k).any(1); F.append((B.names[k],*(base[h].mean(0)-base[~h].mean(0)).round(2)))
    print(pd.DataFrame(F).sort_values(2,ascending=False).to_string(index=False,header=False))
    print('EXITS',{B.xn[k]:yr[ok&(ru[:,3]==k)].mean(0).round(2).tolist() for k in range(len(B.xn))}); print('MAX HELD',{k:yr[ok&(ru[:,4]==k)].mean(0).round(2).tolist() for k in(3,5,8)})
