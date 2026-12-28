from opt1 import *
import multiprocessing as mp
S,F,Q=pickle.load(open('/tmp/prod.pkl','rb')); X,km,V,area,use=pickle.load(open('/tmp/v100.pkl','rb')); T=pd.read_pickle('KB_T.pkl')[0]; T.index=[int(d.replace('-','')) for d in T.index]; L=T.reindex(S.index).ffill(); names=list(S.columns); ar=[area[n] for n in names]; mk=km.reindex(S.index).fillna(0).values
cols=sorted({t for n in names for t in use[n]}); ci={c:i for i,c in enumerate(cols)}; PX=L[cols].values; RR=np.vstack([np.zeros(len(cols)),PX[1:]/PX[:-1]-1]); us=[[ci[t] for t in use[n]] for n in names]
Pt=np.cumprod(1+X.reindex(S.index).fillna(0).values,axis=0); E=(S.values>=.6)&F.values; K=S.values>=.4; XX=S.values.round(4)*100+np.nan_to_num(Q.values); b0=int((S.index<20250715).sum())
def job(a):
    nm,mku,ba,take=a; IV=ivol(RR,mku); f=ST[nm]; memo={}
    def path(g,x,y):
        if (g,x,y) not in memo: memo[g,x,y]=np.mean([f(PX[x:y+1,j],IV[x:y+1,j],ba) for j in us[g] if np.isfinite(PX[x,j])],axis=0)*(np.r_[np.full(y-x,1),.997] if nm=='stock' else np.r_[np.full(y-x,1),.997])
        return memo[g,x,y]
    o=[];R=[]
    for s in range(b0,b0+40,4):
        ev=events(E,K,XX,Pt,s,ar,take); p,r=account(ev,s,len(S),mk,path); o.append((p[-1]*100-100,(p/np.maximum.accumulate(p)-1).min()*100)); R+=r
    R=pd.DataFrame(R,columns='g a e r m c'.split()); return a,np.mean(o,axis=0),np.min(o,axis=0)[0],np.max(o,axis=0)[0],R
if __name__=='__main__':
    J=[(n,m,b,t) for t in(.3,9) for n in ST for m,b in((1.1,.03),)]+[(n,m,b,.3) for n in ST if n!='stock' for m,b in((1.,.01),(1.25,.05))]
    with mp.Pool(2) as p: Z=p.map(job,J,chunksize=1)
    print('SPY',(np.prod(1+mk[b0+20:])-1)*100); pickle.dump(Z,open('/tmp/opt2.pkl','wb'))
    for a,o,lo,hi,R in Z:
        r=R.r*100; print('%-36s iv x%.2f spread %.0f%% take %s | acct %5.0f (%.0f to %.0f) drop %.0f | trade avg %.1f median %.1f win %.0f%% best %.0f worst %.0f'%(a[0],a[1],a[2]*100,a[3],o[0],lo,hi,o[1],r.mean(),r.median(),(r>0).mean()*100,r.max(),r.min()))
    R=Z[0][4]; r=R.r.sort_values(ascending=False); print('share of total gain from best 10%% / 20%% of trades: %.0f%% %.0f%%'%(r[:len(r)//10].sum()/r.sum()*100,r[:len(r)//5].sum()/r.sum()*100),len(r)/10)
    # trade by trade: what each does when the stock trade is a loser, small, good, huge (take off)
    A=Z[len(ST)][4].copy(); D={z[0][0]:z[4].r.values for z in Z[len(ST):2*len(ST)]}; q=pd.cut(A.r,[-1,-.1,0,.1,.3,.6,9]); print(pd.DataFrame(D).groupby(q.values).mean().mul(100).round(0).T.to_string(),'\n',q.value_counts(sort=False).tolist())
