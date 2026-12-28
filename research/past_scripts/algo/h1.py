from w2 import *
fin=pickle.load(open('w3b.pkl','rb')); mg=names_.index
def paths(c,a,b,starts=(0,5,10,15),S=None,**o):
    c=dict(c,**o); S=make(c) if S is None else S; z=S[dev]; th=(np.quantile(z,c['buyq']),np.quantile(z,c['sellq'])); OK=win&(fits if c['fits'] else True)
    if c['mkt']>=0: OK=OK&(A[c['mkt']]>0)
    X=~(S>=min(th[1],th[0]-1e-6)); P=[];nn=0
    for s in starts: p,tr=run(S,OK,X,a+s,b,spots=c['spots'],th=max(th[0],1e-6),cap=c['cap'],trail=c['trail'],maxhold=c['maxhold'],szp=c['szp'],cost=c.get('cost',.0015)); P.append(np.concatenate([np.ones(s)*1.0*SP[a:a+s]/SP[a],p/p[0]*SP[a+s]/SP[a]])); nn+=len(tr)
    return np.array(P),nn/len(starts)
def rp(lab,P,a,b,nn=0):
    m=SP[a:b+1]; r=np.array([ex(p,m)+(dd(p),) for p in P]).mean(0); an=np.mean([ann(p) for p in P]); print(f'{lab:44s} {an:5.1f}%/yr extra {r[0]:+5.1f} IR {r[1]:+.2f} drop {r[2]:.0f} n{nn:.0f}'); return r
if __name__=='__main__':
    core=dict(checks=[mg(k) for k in('swing>1','swing>1.5','typical stock ahead 3mo','60% beat SPY 1mo','funds selling most')],w=[1]*5,style='equal',basew=1.,buyq=.95,sellq=.4,cap=.3,trail=1.,maxhold=42,spots=12,fits=True,mkt=-1,szp=0.,bonus=0,pow=.3,pairs=[])
    bX=~(base>=.4)
    for lab,a,b in(('EARLY 2020-23 (used to pick)',D0,D1),('LATER 2024-26 (never seen)',E0,E1)):
        print('\n##',lab,'SPY %.1f%%/yr'%ann(SP[a:b+1])); B=np.array([np.concatenate([SP[a:a+s]/SP[a],run(base,fits&win,bX,a+s,b,spots=12,th=.6,cap=.3)[0]/1*SP[a+s]/SP[a]]) for s in(0,5,10,15)]); rp('BENCHMARK 100-point, +30%',B,a,b)
        B=np.array([np.concatenate([SP[a:a+s]/SP[a],run(base,fits&win,bX,a+s,b,spots=12,th=.6,cap=.3,maxhold=42)[0]*SP[a+s]/SP[a]]) for s in(0,5,10,15)]); rp('benchmark + 42 day limit',B,a,b)
        AP=[]; 
        P,nn=paths(core,a,b); rp('CORE (what the net agreed on)',P,a,b,nn)
        for q,s,c,r in fin: P,nn=paths(c,a,b); AP.append(P); rp((names_[c['mkt']] if c['mkt']>=0 else 'any market')+' / '+c['style'],P,a,b,nn)
        AP=np.array(AP); rp('all 16 together',AP.mean(0),a,b); [rp(f'4 together: {k}',AP[i:i+4].mean(0),a,b) for i,k in((0,'any market'),(4,'most stocks beat SPY'),(8,'VIX>25'),(12,'SPY>200d'))]; [rp('style '+k,AP[i::4].mean(0),a,b) for i,k in enumerate(('equal','weights','combo','exp'))]
