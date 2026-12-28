import sys; sys.argv=['x']
src=open('/home/claude/an/bt2.py').read().split("if __name__=='__main__':")[0]; exec(src)
def grp(mask,H):
    z=np.full(n,np.nan); 
    for i in range(1,n-H): z[i]=np.nanmean(tr[i+H][mask]/tr[i][mask]-1)
    return z
q=lambda i:days[i][:4]+'Q'+str((int(days[i][5:7])+2)//3)
rng=np.random.default_rng(0)
G={'Snap-back':('5+',o5),'Quiet Buying':('2+',o2),'Quiet Laggard':('2+',o2),'  weak and closing LOW':('2+',o2),'Look-alikes':('1+',o1),'  strongest 20%, owned by 5+':('5+',o5),'Dip Buyer, price part':('1+ & big',o1),'Breather, price part':('1+',o1),'MACD up below zero':('all',np.ones(len(sy),bool)),'MACD below zero, 2+ managers':('2+',o2)}
print('EDGE OVER ITS OWN GROUP (cost 0.1% per trade taken off the picks)')
for H_ in(3,5,10,21):
    print('hold',H_)
    for k,(g,mask) in G.items():
        z=run(S[k],H_); gz=grp(mask,H_); d=(z.r-gz[z.i.values]); N=len(z)/H_; h=n//2; qq=d.groupby(z.i.map(q)).mean()*100
        print(f"  {k:32s} group {g:8s} n {len(z)} group makes {np.nanmean(gz[z.i.values])*100:.2f} picks {z.r.mean()*100:.2f} edge {d.mean()*100:+.2f} t {d.mean()/d.std()*N**.5:.1f} margin ±{1.96*d.std()/N**.5*100:.2f} yr1 {d[z.i<h].mean()*100:+.2f} yr2 {d[z.i>=h].mean()*100:+.2f} quarters up {(qq>0).sum()}/{len(qq)} without best 5% of starts {np.sort(d)[:int(len(d)*.95)].mean()*100:+.2f}")
# snap-back: how deep, luck test, non-AI, group sizes, before the live rule was found
print('SNAP-BACK by fifth (owned 5+), 5 days, before costs')
rr=rk(A5,o5); g5=grp(o5,5)
for a,b in((0,.2),(.2,.4),(.4,.6),(.6,.8),(.8,1.01)):
    z=run((rr>a)&(rr<=b) if a else rr<=b,5,cost=0); d=z.r-g5[z.i.values]; print(' ',a,b,round(z.r.mean()*100,2),'vs group',round(d.mean()*100,2),'t',round(d.mean()/d.std()*(len(z)/5)**.5,1))
z=run(S['Snap-back'],5,cost=0); real=(z.r-g5[z.i.values]).mean()*100; o=np.where(o5)[0]; L=[]
f5=np.full(tr.shape,np.nan); f5[:-6]=tr[6:]/tr[1:-5]-1
X=S['Snap-back'].values[:,o]; F=f5[:,o]; 
for _ in range(2000):
    p=rng.permutation(len(o)); Y=X[:,p]&np.isfinite(F); w=np.where(Y,F,0).sum(1)/np.maximum(Y.sum(1),1); idx=z.i.values-1; L.append((w[idx]-np.nanmean(F[idx],1)).mean()*100)
print('  same number of random stocks from the group (same stock kept through time shuffle): real',round(real,2),'95% of shuffles below',round(np.percentile(L,95),2),'share beating it',np.mean(np.array(L)>=real))
AI={'AI and software','Semiconductors and memory','Components and optics','Cloud and data centers','Robotics and physical AI','Quantum','Cybersecurity','Broad tech','Connectivity','China and Asia tech'}
tech=th.isin(AI).values; print('  5+ stocks',o5.sum(),'tech',(o5&tech).sum())
for nm,mk in(('2+ managers',o2),('2 to 4 managers',o2&~o5),('1+',o1),('no manager',~o1),('1+, not tech',o1&~tech),('1+, tech',o1&tech)):
    for H_ in(5,):
        z=run(rk(A5,mk)<=.2,H_); gz=grp(mk,H_); d=z.r-gz[z.i.values]; print('  laggards among',nm,mk.sum(),'edge',round(d.mean()*100,2),'t',round(d.mean()/d.std()*(len(z)/H_)**.5,1),'yr1',round(d[z.i<n//2].mean()*100,2),'yr2',round(d[z.i>=n//2].mean()*100,2))
E5=pd.Series((z.r).values)
# MACD with its own exit
print('MACD: buy the close after it crosses up below zero, sell the close after it crosses down')
allm=grp(np.ones(len(sy),bool),1); lp=np.concatenate([[0],np.nancumsum(np.log1p(np.nan_to_num(allm)))])
U,Dn,M=up.values,dn.values,m.values; 
def trades(cond,mask):
    o=[]
    for j in np.where(mask)[0]:
        i=30
        while i<n-2:
            if U[i,j] and cond(i,j) and np.isfinite(tr[i+1,j]):
                e=next((k for k in range(i+1,n-1) if Dn[k,j]),None); 
                x=(e+1) if e is not None else n-1; done=e is not None
                if x>i+1 and np.isfinite(tr[x,j]): o.append((i+1,x,tr[x,j]/tr[i+1,j]-1-.001,spy[x]/spy[i+1]-1,qqq[x]/qqq[i+1]-1,np.exp(lp[x]-lp[i+1])-1))
                i=x
            i+=1
    return pd.DataFrame(o,columns='b e r s q p'.split())
for nm,c,mk in(('below zero, all stocks',lambda i,j:M[i,j]<0,np.ones(len(sy),bool)),('above zero, all stocks',lambda i,j:M[i,j]>=0,np.ones(len(sy),bool)),('below zero, 2+ managers',lambda i,j:M[i,j]<0,o2),('below zero, 5+ managers',lambda i,j:M[i,j]<0,o5)):
    t=trades(c,mk); w=t.r>0; print(f"  {nm}: {len(t)} trades, held {(t.e-t.b).mean():.0f} days, avg {t.r.mean()*100:.2f} SPY {t.s.mean()*100:.2f} QQQ {t.q.mean()*100:.2f} all stocks {t.p.mean()*100:.2f} | wins {w.mean()*100:.0f}% avg win {t.r[w].mean()*100:.1f} loss {t.r[~w].mean()*100:.1f} median {t.r.median()*100:.1f} beat both {((t.r>t.s)&(t.r>t.q)).mean()*100:.0f}% | yr1 vs SPY {(t.r-t.s)[t.b<n//2].mean()*100:.2f} yr2 {(t.r-t.s)[t.b>=n//2].mean()*100:.2f}")
