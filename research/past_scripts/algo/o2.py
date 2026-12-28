import pickle,numpy as np
R=[]; 
for s in(1,2,3): d=pickle.load(open(f'o1_{s}.pkl','rb')); b=d[0]; R+=d[2:]
B=b[2]; A=np.array([r[2] for r in R]); a=A[:,:,0]; ir=A[:,:,1]; print(len(R),'recipes; benchmark',B[:,0].round(1),B[:,1].round(2)); print('share beating the market in each stretch',(a>0).mean(0).round(2),'all six',(a>0).all(1).mean().round(2)); print('share beating benchmark IR',(ir>B[:,1]).mean(0).round(2)); print('agreement between stretches\n',np.corrcoef(ir.T).round(2))
ok=np.where(A[:,:,3].min(1)>15)[0]; z=ir[ok].min(1)+ir[ok].mean(1); o=ok[np.argsort(-z)[:25]]
for i in o: c=R[i][1]; print(a[i].round(1),'avg IR %.2f'%ir[i].mean(),'dd',A[i,:,2].min().round(0),'n',A[i,:,3].astype(int).tolist(),c['k'],{k:v for k,v in c.items() if k!='k'})
print('--- what helps (avg yearly gain with minus without, each stretch)')
for k in sorted({k for r in R for k in r[1]['k']}): m=np.array([k in r[1]['k'] for r in R]); print(f'{k:8s}',(a[m].mean(0)-a[~m].mean(0)).round(1))
for k in('wb','bq','sq','cap','trail','hold','spots','fits'):
    for v in sorted({r[1][k] for r in R}): m=np.array([r[1][k]==v for r in R]); print(k,v,a[m].mean(0).round(1),'IR %.2f'%ir[m].mean())
