exec(open('h1.py').read().split("if __name__")[0]); import itertools
X,_=pickle.load(open('SP.pkl','rb')); X=X[X.index>19750101]; Y=pd.read_csv('skf/datasets/nasdaq_dataset.csv.gz',index_col=0); T,_=pickle.load(open('KB_T.pkl','rb'))
P={'S':[],'N':[],'K':[]}
for o in(0,7,14):
    P['S'].append(panel(X,f'S{o}',1,first=o)); P['N'].append(panel(Y,f'N{o}',3,first=o)); P['K'].append(panel(T*100,f'K{o}',0,need=200,first=o))
def cellx(D,m,h=21,cost=.002): x=D[m].groupby('date')[f'x{h}'].agg(['mean','size']); return x[x['size']>=3]['mean'].dropna()-cost
def score(fn,h=21):
    o=[]
    for nm,cut in(('S',(0,20000101)),('S',(20000101,1e9)),('N',None),('K',None)):
        v=[]
        for D in P[nm]:
            D=D if cut is None else D[(D.date>=cut[0])&(D.date<cut[1])]; v.append(cellx(D,fn(D),h).mean()*100*21/h)
        o.append(np.mean(v))
    return o
print('CUTOFFS: strength top a (6 or 12mo), herd top a, resting under r; avg of 3 start days; extra %/month hold 21 | hold 63')
for a in(.7,.8,.9):
    for r in(.3,.4,.5,.6):
        f6=lambda D:(D.own6>a)&(D.herd6>a)&(D.own1<r); f12=lambda D:(D.own12>a)&(D.herd12>a)&(D.own1<r); print(a,r,'6mo',np.round(score(f6),2),np.round(score(f6,63),2),' 12mo',np.round(score(f12),2),np.round(score(f12,63),2))
print('ABLATION at .8/.5'); 
for nm,f in {'full 6mo':lambda D:(D.own6>.8)&(D.herd6>.8)&(D.own1<.5),'no herd':lambda D:(D.own6>.8)&(D.own1<.5),'herd NOT strong':lambda D:(D.own6>.8)&(D.herd6<.6)&(D.own1<.5),'not resting':lambda D:(D.own6>.8)&(D.herd6>.8)&(D.own1>=.5),'racing':lambda D:(D.own6>.8)&(D.herd6>.8)&(D.own1>=.8),'full 12mo':lambda D:(D.own12>.8)&(D.herd12>.8)&(D.own1<.5),'12 no herd':lambda D:(D.own12>.8)&(D.own1<.5),'12 herd NOT strong':lambda D:(D.own12>.8)&(D.herd12<.6)&(D.own1<.5),'12 not resting':lambda D:(D.own12>.8)&(D.herd12>.8)&(D.own1>=.5),'either, resting':lambda D:(((D.own6>.8)&(D.herd6>.8))|((D.own12>.8)&(D.herd12>.8)))&(D.own1<.5)}.items(): print(f'{nm:20s}',np.round(score(f),2),np.round(score(f,63),2))
# luck: sign flips by month, jointly for every rule tried
ms=[];nmz=None
for nm in('S','N','K'):
    D=P[nm][0]; R=rules(D); M=pd.DataFrame({k:cellx(D,v) for k,v in R.items()}).fillna(0); ms.append(M.values)
nmz=list(M.columns); sets=[ms[0][:len(ms[0])//2],ms[0][len(ms[0])//2:],ms[1],ms[2]]
def stat(ss): return np.sum([s.mean(0)/s.std(0)*np.sqrt(len(s)) for s in ss],axis=0)/2, np.min([s.mean(0)/s.std(0)*np.sqrt(len(s)) for s in ss],axis=0)
a,b=stat(sets); rng=np.random.default_rng(0); L=np.array([[v.max() for v in stat([s*rng.choice([-1,1],len(s))[:,None] for s in sets])] for _ in range(5000)]); print('POOLED t'); 
for i in np.argsort(-a)[:6]: print(' ',nmz[i],'pooled',a[i].round(2),'worst set',b[i].round(2),'chance the best of all rules does this by luck %.0f%% / %.0f%%'%((L[:,0]>=a[i]).mean()*100,(L[:,1]>=b[i]).mean()*100))
# as a portfolio
print('PORTFOLIO, monthly, equal weight, .2% a month cost')
f=lambda D:(((D.own6>.8)&(D.herd6>.8))|((D.own12>.8)&(D.herd12>.8)))&(D.own1<.5)
for nm in('S','N','K'):
    for lab,fn in(('strong+herd+resting',f),('strong 6mo',lambda D:D.own6>.8),('average stock',lambda D:D.own6>=0)):
        A=[]
        for D in P[nm]:
            x=D[fn(D)].groupby('date').f21.mean().dropna()-(0 if 'average' in lab else .002); v=(1+x).cumprod(); A.append((v.iloc[-1]**(12/len(v))-1,(v/v.cummax()-1).min(),len(v)))
        A=np.array(A); print(nm,lab,'%.1f%%/yr worst drop %.0f%% months %d'%(A[:,0].mean()*100,A[:,1].min()*100,A[0,2]))
