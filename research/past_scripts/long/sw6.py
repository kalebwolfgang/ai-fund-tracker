import os,sys; os.chdir('/home/claude/long'); sys.path[:0]=['/home/claude/long','/home/claude/ai-fund-tracker']
from sw3 import *
b0=(9,3,1,3,0,0,0,0,0,0); v=lambda **k:tuple({**dict(zip('eKxstmpigk',b0)),**k}[c] for c in 'eKxstmpigk')
def stag(B,q,offs=range(0,45,3),cost=.0015):
    """same rule begun on 15 different days, averaged; extra vs market over the identical days"""
    Z=[]
    for o in offs:
        B2=[(r,m,E,K,X,g,b+o) for (r,m,E,K,X,g,b) in B]; r,a,m,tt,iv=runrule(B2,q,cost); f=lambda x:(np.prod(1+x)-1)*100; c=np.cumprod(1+r); Z.append((f(r),f(a),f(m),(c/np.maximum.accumulate(c)-1).min()*100,tt[1]/max(tt[0],1)*100,tt[0],tt[4]/max(tt[0],1)))
    return np.array(Z)
C={}
for ex,ekw in {'sell<20':dict(x=1),'sell<40':dict(x=2),'behind SPY 100d':dict(x=7),'max 20d':dict(x=2,m=3),'max 40d':dict(x=2,m=4),'max 63d':dict(x=2,m=5),'stop 18% + sell<40':dict(x=2,t=3),'take30 + sell<40':dict(x=2,p=2),'max 10d':dict(x=2,m=2),'max 5d':dict(x=2,m=1)}.items():
    for s in(1,2,3,4): C[f'{ex} | {SL[s]} slots']=v(s=s,**ekw)
if __name__!="__main__": C={}
rows=[]
for k,q in C.items():
    o=[]
    for nm in('IND1 1930-76','IND2 1977-2025','SP groups 1987-2015','Nasdaq groups 2019-23'):
        r,a,m,tt,iv=runrule(BD[nm],q); s=stats(r,a,m); o+= [s[0]-s[2]]
    t=stag(BD['Your 100 topics'],q); u=[stag([B],q) for B in BD['Your stocks, blind groups']]; bl=np.mean([(x[:,0]-x[:,2]).mean() for x in u]); rows.append([k,*o,bl,t[:,0].mean(),t[:,0].min(),t[:,0].max(),t[:,2].mean(),t[:,1].mean(),t[:,3].mean(),t[:,4].mean(),t[:,5].mean(),t[:,6].mean()])
if __name__=="__main__": D=pd.DataFrame(rows,columns='rule I1 I2 SP NQ blind6mo T100 worst best SPY avgtopic drop win n days'.split()); D['old']=D[['I1','I2','SP','NQ']].mean(axis=1); print(D.sort_values('old',ascending=False).round(1).to_string(index=False)); D.to_pickle('/tmp/sw6.pkl')
