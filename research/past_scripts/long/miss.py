from owned import *
P=pd.read_csv('data/sec_funds/prices.csv.xz',dtype={'k':str}); S=pd.read_csv('data/sec_funds/splits.csv.xz',dtype={'k':str}); P['m']=P.d.str[:7]; print(P.m.max(), P.groupby('m').k.nunique().tail(6).to_dict())
for a,zs in(('2025-06',('2025-12','2026-06')),('2025-12',('2026-05','2026-06','2026-07'))):
    for l in(1,3):
        o=owned(a,['topic'],l); p0=P[P.m==a].groupby('k').p.last(); sp=S[(S.d>a)].groupby('k').x.prod()
        for z in zs:
            p1=P[P.m==z].groupby('k').p.last(); R={True:[],False:[]}; gone=0
            for k,t in o.items():
                if k in p0.index and p0[k]>0:
                    if k in p1.index: R[t in g].append(np.clip(p1[k]*sp.get(k,1)/p0[k]-1,-1,3))
                    elif t not in g: gone+=1
            print(a,z,'>=',l,{('priced' if k else 'missing'):(len(v),'mean %.1f median %.1f'%(np.mean(v)*100,np.median(v)*100)) for k,v in R.items()},'no price later',gone)
o=owned('2025-12',['topic'],3); mi=[(k,t) for k,t in o.items() if t not in g]; nm={r['k']:r['name'] for r in csv.DictReader(lzma.open('data/sec_funds/stocks.csv.xz','rt'))}; print('no ticker',sum(not t for k,t in mi),'foreign id letter',sum(k[0].isalpha() for k,t in mi),len(mi)); import random; random.seed(1); print([(nm[k],t) for k,t in random.sample(mi,25)])
