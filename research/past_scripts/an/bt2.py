exec(open('/home/claude/an/bt.py').read())
def look():
    R=r1.values; out=np.zeros(C.shape,bool); o=np.where(o1)[0]
    for i in range(20,n):
        w=R[i-13:i+1,o]; ok=np.isfinite(w).all(0)&(w.std(0)>0)&np.isfinite(P[i,o])&np.isfinite(P[i-5,o]); k=o[ok]; x=w[:,ok]; x=x-x.mean(0); x=x/np.sqrt((x**2).sum(0)); c=x.T@x; np.fill_diagonal(c,-1); b=c.argmax(1); f=P[i,k]/P[i-5,k]-1; g=f-f[b]; ok2=c[np.arange(len(k)),b]>=.85
        if ok2.sum()<100: continue
        kk=np.where(ok2)[0]; s=kk[np.argsort(g[kk])[:round(len(kk)*.1)]]; out[i,k[s]]=True
    return pd.DataFrame(out,index=C.index,columns=sy)
S['Look-alikes']=look()
def run(X,H=5,start=30,minn=4,cost=.001,cap=None):
    X=X.values if hasattr(X,'values') else X; o=[]
    for i in range(start,n-H-1):
        k=np.where(X[i]&np.isfinite(tr[i+1]))[0]
        if len(k)<minn: continue
        a=tr[i+1,k]; e=tr[i+1+H,k]
        miss=~np.isfinite(e)
        if miss.any():
            for j in np.where(miss)[0]:
                c=tr[i+1:i+2+H,k[j]]; e[j]=c[np.isfinite(c)][-1]
        f=e/a-1; o.append((i+1,f.mean()-cost,spy[i+1+H]/spy[i+1]-1,qqq[i+1+H]/qqq[i+1]-1,pool[H][i+1],len(k)))
    return pd.DataFrame(o,columns='i r s q p n'.split())
pool={}
for H_ in(3,5,10,21):
    z=np.full(n,np.nan)
    for i in range(1,n-H_): 
        f=tr[i+H_]/tr[i]-1; z[i]=np.nanmean(f)
    pool[H_]=z
def stat(z,H):
    out={}; N=len(z)/H
    for k,c in(('SPY','s'),('QQQ','q'),('pool','p')):
        d=z.r-z[c]; out['vs '+k]=d.mean()*100; out['t '+k]=d.mean()/d.std()*N**.5
    h=n//2; d=z.r-z.s; dp=z.r-z.p; 
    return dict(starts=len(z),wks=round(N),picks=round(z.n.mean()),avg=z.r.mean()*100,spy=z.s.mean()*100,qqq=z.q.mean()*100,**out,yr1_spy=d[z.i<h].mean()*100,yr2_spy=d[z.i>=h].mean()*100,yr1_pool=dp[z.i<h].mean()*100,yr2_pool=dp[z.i>=h].mean()*100,both=((z.r>z.s)&(z.r>z.q)).mean()*100,worst=z.r.min()*100)
def total(z,H):
    t=[]
    for off in range(H):
        q=z[(z.i-z.i.min())%H==off]; t.append([np.prod(1+q[c])-1 for c in('r','s','q','p')])
    return [round(x*100) for x in np.mean(t,0)]
if __name__=='__main__':
    pd.set_option('display.width',280); pd.set_option('display.max_columns',40)
    for H_ in(5,21,3):
        R={k:stat(run(X,H_),H_) for k,X in S.items() if X.values.any()}; print('HOLD',H_); print(pd.DataFrame(R).T.round(2).to_string())
    print('TOTAL compounding 5-day trades: picks, SPY, QQQ, all stocks'); 
    for k,X in S.items(): z=run(X,5); len(z)>300 and print(k,total(z,5))
    q=lambda i:days[i][:4]+'Q'+str((int(days[i][5:7])+2)//3)
    t={}
    for k in S: z=run(S[k],5); t[k]=(z.r-z.p).groupby(z.i.map(q)).mean()*100
    z=run(S['Snap-back'],5); t['SPY week']=z.s.groupby(z.i.map(q)).mean()*100; print('BY QUARTER vs all stocks'); print(pd.DataFrame(t).T.round(2).to_string())
