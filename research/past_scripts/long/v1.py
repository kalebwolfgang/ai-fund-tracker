exec(open('ex.py').read().split("def exam")[0])
CAT,CR,F,th_=pickle.load(open('CAT.pkl','rb')); ix=[int(str(d)[:10].replace('-','')) for d in CAT.index]; K=CAT.pct_change(fill_method=None).fillna(0); K.index=ix; km=E_.SPY.pct_change().fillna(0); km.index=ix
mA=A[1].copy(); mA.index=A[0].index
def defs(X,m,surv):
    c,nt,x,R,P,z=feats(X,m); e=np.log1p(X).sub(np.log1p(m),axis=0); on={}
    short=len(X)<900; L=[k for k in LEAD if not(short and '12mo' in k)]; xs=[k for k in EX if not(short and '12mo' in k)]+['line<100d']
    return c,x,R,z,L,xs
def held(B,L,xs,need):   # membership of each version, uncapped, as a W x N vote share
    W,N=B.W,B.N; V=np.zeros((W,N)); I={n:i for i,n in enumerate(B.names)}; un=lambda a:((a[:,None]>>np.arange(N,dtype=np.uint64))&np.uint64(1)).astype(bool); ok=un(B.ok); q=np.ones((W,N),bool)
    for k in need: q&=un(B.c[I[k]])
    for a in L:
        en=un(B.c[I[a]])&ok&q
        for e in xs:
            s=np.zeros(N,bool); pk=np.zeros(N); 
            xm=un(B.x[B.xn.index(e)]) if 'stop' not in e else None
            for w in range(W):
                if xm is not None: s=(s&~xm[w]&ok[w])|(en[w]&~xm[w])
                else:
                    pk=np.where(s,np.maximum(pk,B.line[w]),0); s2=s&ok[w]&(B.line[w]>=pk*.85); new=en[w]&~s2&~(s&~s2); pk=np.where(new,B.line[w],pk); s=s2|new
                V[w]+=s
    return V/(len(L)*len(xs))
def sim(V,B,cap,thr,cost=.001):
    w=np.zeros(B.N); o=np.zeros(B.W); inn=np.zeros(B.N,bool)
    for t in range(B.W):
        keep=np.where(inn&(V[t]>=thr-.2))[0]; new=[g for g in np.argsort(-V[t]) if V[t][g]>=thr and not inn[g]]; h=list(keep[np.argsort(-V[t][keep])][:cap]); h+=new[:cap-len(h)]; n=np.zeros(B.N); n[h]=1/cap; o[t]=n@(B.ret[t]-B.mk[t])-cost*2*np.abs(n-w).sum(); w=n; inn=n>0
    return o
beds={'INDUSTRIES 1930-2025':(A[0],mA,19300101,1000,DEC,(0,)),'THEME FUNDS 2012-2026':(r,mm,20120101,int((r.index<20120101).sum()),[(2012,2015),(2015,2018),(2018,2021),(2021,2024),(2024,2027)],(0,1,2,3,4)),'YOUR 16 CATEGORIES since Jul 2025':(K,km,20250701,126,[(2025,2026),(2026,2027)],(0,1,2,3,4))}
tot=lambda e,mk:(np.prod(1+e+mk)-1)*100
for nm,(X,m,st0,start,dec,offs) in beds.items():
    c,x,R,z,L,xs=defs(X,m,0); print('\n##',nm); S={}
    for o in offs:
        B=Bed(X,m,c,x,R,z,[(st0,20991231)],start=start,off=o); g=B.d>=st0
        for lab,need in(('vote',[]),('vote, survives best day',['gain survives losing best day']),('vote, no jolt',['no jolt'])):
            V=held(B,L,xs,need)
            for cap in(3,5):
                for thr in(.4,.6): S.setdefault((lab,cap,thr),[]).append((sim(V,B,cap,thr)[g],B.mk[g],B.d[g]))
            if 'YOUR' in nm and o==offs[-1] and cap==5: print('  latest vote',lab,B.d[-1],{X.columns[i]:round(float(V[-1][i]),2) for i in np.argsort(-V[-1])[:7]})
    for k,v in S.items():
        n=min(len(a[0]) for a in v); e=np.mean([a[0][:n] for a in v],0); mk=np.mean([a[1][:n] for a in v],0); 
        if 'YOUR' in nm: print(f'  {str(k):42s} total',[round(tot(a[0],a[1])) for a in v],'SPY',round(np.mean([tot(0,a[1]) for a in v])))
        else: st(e,mk,'  '+str(k),dec,v[0][2][:n])
