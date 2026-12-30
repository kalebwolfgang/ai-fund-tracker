import pandas as pd,numpy as np,glob,os
A='/tmp/quantsoftware/quantsoftwaretoolkit/QSTK/QSData/Yahoo/'; P={}
for f in glob.glob(A+'*.csv'):
    s=os.path.basename(f)[:-4]
    try: x=pd.read_csv(f)
    except Exception: continue
    if s.startswith('ML4T'): continue
    if 'Adj Close' in x: P[s]=pd.Series(x['Adj Close'].values,index=x.Date.astype(str)).groupby(level=0).last()
X=pd.DataFrame(P).sort_index(); print([c for c in X if c.startswith('$') or c=='SPY']); sp=X[next(c for c in('SPY','$SPX','$GSPC','$DJI') if c in X and X[c].notna().sum()>2000)].dropna(); X=X.loc[sp.index]
etf=[c for c in X if c.startswith('$') or c in('SPY','QQQ','DIA','IWM')]; X=X.drop(columns=etf); print('made up left',[c for c in X if not c.replace('-','').replace('.','').replace('_','').isalpha()][:10]); r=X.pct_change(fill_method=None); r=r.where((r<1.5)&(r>-.9)); print(X.shape,X.index[0],X.index[-1],'stocks with prices each year',{y:int(X[X.index.str[:4]==str(y)].notna().any().sum()) for y in range(1998,2013)})
R=r.fillna(0).values.copy()
for j in range(R.shape[1]):      # a jump that comes straight back within 6 days is a wrong price
    l=np.log1p(R[:,j])
    for u in np.where(np.abs(l)>.45)[0]:
        for v in range(u+1,min(u+7,len(l))):
            if abs(l[u]+l[v])<.3*abs(l[u]): l[u]=l[v]=0; break
    R[:,j]=np.expm1(l)
ok=X.notna().values; L=np.cumsum(np.log1p(R),0); m=sp.pct_change().fillna(0).values; S=np.cumsum(np.log1p(m)); c=np.cumsum(np.exp(L),0); N=len(R); D=list(X.index); Pz=X.values
def acct(n,off,rnd=None):
    w={};idle=1.;eq=[1.];pend=None; rng=np.random.default_rng(rnd)
    for t in range(253+off,N-1):
        if pend is not None: tot=idle+sum(w.values()); z={j:tot/n for j in pend}; tr=sum(abs(z.get(j,0)-w.get(j,0)) for j in set(z)|set(w)); w=z; idle=tot-sum(z.values())-.0015*tr; pend=None
        if (t-253-off)%21==0:
            e=ok[t]&ok[t-252]&(np.nan_to_num(Pz[t])>5); up=np.exp(L[t])>(c[t]-c[t-200])/200; js=np.where(e)[0]; rk=lambda x:np.argsort(np.argsort(x)); s=(rk((L[t]-L[t-126])[js])+rk((L[t]-L[t-252])[js])).astype(float)
            if rnd is not None: s=rng.random(len(js))
            else: s[~up[js]]=-1
            o=[js[i] for i in np.argsort(-s) if s[i]>=0][:3*n]; stay=[j for j in o if j in w][:n]; pend=(stay+[j for j in o if j not in stay])[:n]
        for j in w: w[j]*=1+R[t+1,j]
        idle*=1+m[t+1]; eq.append(idle+sum(w.values()))
    return np.array(eq)
def rep(nm,p):
    t0=N-len(p); q=np.exp(S[t0:]-S[t0]); y=len(p)/252; an=lambda x:(x[-1]/x[0])**(1/y)*100-100; ys=np.array([int(d[:4]) for d in D[t0:]]); by=' '.join(f"{v%100:02d}:{((p[ys==v][-1]/p[max(np.where(ys==v)[0][0]-1,0)])-(q[ys==v][-1]/q[max(np.where(ys==v)[0][0]-1,0)]))*100:+.0f}" for v in sorted(set(ys))); print(f"{nm:28} a year {an(p):.1f} market {an(q):.1f} deepest {100*(p/np.maximum.accumulate(p)-1).min():.0f}  {by}")
e=np.array([np.nanmean(np.where(ok[t]&ok[t+1],R[t+1],np.nan)) for t in range(253,N-1)]); rep('average stock of the list',np.r_[1,np.cumprod(1+e)])
for n in(10,20,30):
    p=[acct(n,o) for o in range(0,21,3)]; k=min(map(len,p)); rep(f'{n} best climbers',np.mean([x[-k:]/x[-k] for x in p],0))
print('--- check')
for y in('2001','2002','2008','2009'):
    i=[k for k,d in enumerate(D) if d[:4]==y]; z=R[i]; tot=np.expm1(np.log1p(z).sum(0)); g=ok[i].mean(0)>.9; print(y,'median stock year %.2f mean %.2f'%(np.median(tot[g]),tot[g].mean()),'market %.2f'%np.expm1(np.log1p(m[i]).sum()),'daily moves over 50%:',int((np.abs(z)>.5).sum()),'zero days %.3f'%(z[:,g]==0).mean())
t=D.index('2009-01-05') if '2009-01-05' in D else 2200
for t in (D.index('2005-07-01'),D.index('2008-07-01')):
    s=L[t]-L[t-252]; o=np.argsort(-np.where(ok[t]&ok[t-252],s,-9))[:12]; print(D[t],[(X.columns[j],round(np.expm1(s[j])*100),round(np.expm1(L[t+21][j]-L[t][j])*100)) for j in o])
print(X[['AAPL','XOM','JPM']].iloc[[0,1000,2000,-1]] if 'AAPL' in X else '')
big=np.argwhere(np.abs(R)>.6); print(len(big),[(X.columns[b],D[a],round(R[a,b],2)) for a,b in big[:25]])
