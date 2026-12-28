from ssim import *
import itertools,os
A0,A1=d2('2021-07-02'),d2('2023-12-29'); rows=[]
uni=[]; 
for s in range(0,60,20): rng=np.random.default_rng(s); q=pct(rng.random(U.shape)); uni.append(test(q,A0,A1,N=50,buy=.5,sell=-2,mxh=63))
print('random stocks: extra %.1f IR %.2f drop %.0f n%d'%tuple(np.mean(uni,0)))
Q={}
for h in(5,21,63):
    if os.path.exists(f'P{h}.pkl'):
        for k,v in pickle.load(open(f'P{h}.pkl','rb')).items(): Q[k,h]=pct(v)
if ('trees',21) in Q and ('trees',63) in Q: Q['blend','']=pct(Q['points',21]+Q['trees',21]+Q['points',63]+Q['trees',63])
for (k,P) in Q.items():
    for N,sell,cap,trail,mxh in itertools.product((15,30),(.5,.8),(9.,.3),(1.,.15),(42,9999)): rows.append((k,N,sell,cap,trail,mxh)+tuple(test(P,A0,A1,N=N,sell=sell,cap=cap,trail=trail,mxh=mxh,starts=(0,10))))
T=pd.DataFrame(rows,columns='model N sell cap trail hold extra IR drop n'.split()); T.to_pickle('s1.pkl'); print('stock recipes',len(T)); print(T.groupby('model')[['extra','IR','drop','n']].mean().round(2)); 
for c in('N','sell','cap','trail','hold'): print(T.groupby(c)[['extra','IR','n']].mean().round(2).to_string())
print(T.sort_values('IR',ascending=False).head(10).round(2).to_string())
