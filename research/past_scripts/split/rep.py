from moves3 import *; import pickle,numpy as np
K,M,R,sc,fits,lead,l1,l3,l6=pickle.load(open('/tmp/new.pkl','rb')); F=final3(); T=groups(F)
now=sc[-1]; m1=sc[-22]; m2=sc[-43]; ix={x['topic']:j for j,x in enumerate(K)}
print('trends',len(T),'scored',len(K),'full >=60 now',(now>=.6).sum(),'1mo',(m1>=.6).sum(),'2mo',(m2>=.6).sum())
A=collections.defaultdict(list)
for j,x in enumerate(K): A[x['area']].append(j)
for a,js in sorted(A.items(),key=lambda z:-np.mean(l3[z[1]])): print(f"{a:28} {len(js):3} on now {sum(now[js]>=.6)} 2mo ago {sum(m2[js]>=.6)} avg 3m {np.mean(l3[js]):+.1%} 6m {np.mean(l6[js]):+.1%}")
print('\nNEW since a month ago (<40 -> >=60)'); 
for j in np.argsort(-l3): 
    if now[j]>=.6 and m1[j]<.4: print(f"  {K[j]['topic']} {m1[j]:.0%}>{now[j]:.0%} 1m {l1[j]:+.0%} 3m {l3[j]:+.0%} 6m {l6[j]:+.0%} n{len(K[j]['main'])} fits{int(fits[-1,j])}")
print('\nEMERGING 25-60 now, <=15 two months ago, 1m>0')
for j in np.argsort(-now):
    if .25<=now[j]<.6 and m2[j]<=.15 and m1[j]<now[j] and l1[j]>0: print(f"  {K[j]['topic']} {m2[j]:.0%}>{m1[j]:.0%}>{now[j]:.0%} 1m {l1[j]:+.0%} 3m {l3[j]:+.0%} 6m {l6[j]:+.0%} n{len(K[j]['main'])}: {' '.join(K[j]['main'][:8])}")
print('\nWORST 3m'); 
for j in np.argsort(l3)[:22]: print(f"  {K[j]['topic']} 1m {l1[j]:+.0%} 3m {l3[j]:+.0%} 6m {l6[j]:+.0%}")
print('\nHIDDEN'); old=collections.defaultdict(collections.Counter)
for i,x in F.items(): old[S[i]['trend']][x[1]]+=1
for o,c in old.items():
    p=[(t,l3[ix[t]]) for t,k in c.items() if t in ix and k>=3 and k>=.5*len(T[(next(a for a,b in T if b==t),t)])]
    if len(p)>=2 and max(v for _,v in p)-min(v for _,v in p)>.12: p.sort(key=lambda z:-z[1]); print(' ',o,':',', '.join(f"{t} {v:+.0%}" for t,v in p))
ch=sum(1 for i,x in F.items() if x[1]!=S[i]['trend']); print('changed',ch,'untouched trends',len({x[1] for x in F.values()}&{s['trend'] for s in S}))
print('new names',len({x[1] for x in F.values()}-{s['trend'] for s in S}))
us3=sum(1 for v in T.values() if sum(1 for i in v if ussym(i))>=3); print('>=3 US',us3); import statistics as st; print('median',st.median(map(len,T.values())),'max',sorted(((len(v),t[1]) for t,v in T.items()),reverse=True)[:8])
