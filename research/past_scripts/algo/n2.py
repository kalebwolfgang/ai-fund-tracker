import pickle,numpy as np
A=np.array([r[2] for s in(1,2,3) for r in pickle.load(open(f'o1_{s}.pkl','rb'))[2:]]); C=[r[1] for s in(1,2,3) for r in pickle.load(open(f'o1_{s}.pkl','rb'))[2:]]; N=np.concatenate([pickle.load(open(f'n1_{s}.pkl','rb')) for s in(1,2,3)]); bn=pickle.load(open('n1_0.pkl','rb'))
ir=A[:,:,1]; z=ir.min(1)+ir.mean(1); z[A[:,:,3].min(1)<=15]=-9
print('benchmark, new:',bn[0].round(2).tolist()); print('all recipes new gain',N[:,:,0].mean(0).round(1),'share beating SPY',(N[:,:,0]>0).mean(0).round(2),'both',(N[:,:,0]>0).all(1).mean().round(3))
for lab,q in(('IR score old',z),('mean IR',ir.mean(1)),('mean gain',A[:,:,0].mean(1))): m=q>-9; print(lab,'link to 2020-23 %.2f, 2024-26 %.2f'%tuple(np.corrcoef(q[m],N[m,j,1])[0,1] for j in(0,1)))
print('2020-23 link to 2024-26 %.2f'%np.corrcoef(N[:,0,1],N[:,1,1])[0,1])
for lab,q in(('robust',z),('gain',A[:,:,0].mean(1))):
    for k in(10,25,100,400): o=np.argsort(-q)[:k]; print(lab,'top',k,'gain',N[o,:,0].mean(0).round(1),'IR',N[o,:,1].mean(0).round(2),'share beat SPY',(N[o,:,0]>0).mean(0).round(2),'drop',N[o,:,2].mean(0).round(0))
print('--- effect in new (gain with minus without)'); a=N[:,:,0]
for k in sorted({k for c in C for k in c['k']}): m=np.array([k in c['k'] for c in C]); print(f'{k:8s}',(a[m].mean(0)-a[~m].mean(0)).round(1))
for k in('wb','cap','trail','hold','spots','fits','bq','sq'): print(k,{v:a[np.array([c[k]==v for c in C])].mean(0).round(1).tolist() for v in sorted({c[k] for c in C})})
