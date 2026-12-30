import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier as HB,HistGradientBoostingRegressor as HR
from sklearn.linear_model import RidgeCV; from sklearn.metrics import roc_auc_score as auc
D=pd.read_pickle('cases.pkl'); X=[c for c in D if c not in('top','t','date','f126','f252','peak','abs252','g')]
D['boom']=(D.peak>=1).astype(float).where(D.peak.notna()); D['big']=(D.peak>=.5).astype(float).where(D.peak.notna())
def ic(d,c,y):   # link inside each date, averaged; sureness with yearly overlap counted
    r=[(t,x[c].rank().corr(x[y].rank())) for t,x in d.groupby('t') if x[c].notna().sum()>=8 and x[c].nunique()>2]; v=np.array([b for _,b in r if b==b]); 
    if len(v)<12: return np.nan,np.nan
    k=12; se=np.sqrt(max(np.mean([np.mean((v[i:i+k]-v.mean()))**2 for i in range(0,len(v)-k+1)])*k/len(v),1e-9)); return v.mean(),v.mean()/se
for top in(1000,3000):
    d=D[(D.top==top)&D.f252.notna()]; o=d[d.date<'2019']; n=d[d.date>='2019']; R=[]
    for c in X:
        a,b=ic(o,c,'f252'),ic(n,c,'f252'); 
        def tb(z,y): 
            q=z[c].rank(pct=True); return z[y][q>=.8].mean(),z[y][q<=.2].mean()
        R.append((c,*a,*b,*tb(o,'f252'),*tb(n,'f252'),*tb(o,'big'),*tb(n,'big')))
    r=pd.DataFrame(R,columns='clue ic_old sure ic_new sure2 top_old bot_old top_new bot_new big_top_old big_bot_old big_top_new big_bot_new'.split()); r['same']=np.sign(r.ic_old)==np.sign(r.ic_new); print('\nUNIVERSE',top,'n',len(o),len(n),'base big',o.big.mean().round(3),n.big.mean().round(3)); print(r.round(3).to_string(index=False))
# learner, year by year, finished cases only
P=[]
for top in(1000,3000):
    d=D[D.top==top].copy(); 
    for y in range(2016,2027):
        te=d[d.date.str[:4]==str(y)]; t0=te.t.min(); tr=d[(d.t+253<t0)&d.f252.notna()]
        if len(te)==0 or len(tr)<200: continue
        z=tr.f252.clip(-.6,1.5); p=dict(max_iter=150,learning_rate=.04,max_leaf_nodes=8,min_samples_leaf=60,l2_regularization=5.)
        te=te.assign(p_big=np.mean([HB(**p,random_state=s).fit(tr[X],tr.big).predict_proba(te[X])[:,1] for s in range(3)],0),p_ret=np.mean([HR(**p,random_state=s).fit(tr[X],z).predict(te[X]) for s in range(3)],0))
        mu,sd=tr[X].mean(),tr[X].std()+1e-9; A=lambda q:((q[X]-mu)/sd).clip(-3,3).fillna(0); te['p_line']=RidgeCV(np.logspace(1,5,9)).fit(A(tr),z).predict(A(te)); P.append(te)
P=pd.concat(P); P.to_pickle('pred.pkl')
for top,q in P.groupby('top'):
    f=q[q.f252.notna()]; print('\nLEARNER',top,'n',len(f),'all alarms f252 %.3f big %.3f'%(f.f252.mean(),f.big.mean()))
    for s in('p_big','p_ret','p_line','r126','swings'):
        h=f.groupby('t')[s].rank(pct=True); 
        for nm,z in(('2016-18',f.date<'2019'),('2019-22',(f.date>='2019')&(f.date<'2023')),('2023-25',f.date>='2023')):
            a=f[z]; b=a[h[z]>=.9]; print(f"  {s:7} {nm} rank big>dud {auc(a.big,a[s])*100:.0f} | beats SPY {auc(a.f252>0,a[s])*100:.0f} | best tenth: f252 {b.f252.mean():+.3f} (all {a.f252.mean():+.3f}) median {b.f252.median():+.3f} big {b.big.mean():.2f} (all {a.big.mean():.2f}) ahead {(b.f252>0).mean():.2f}")
