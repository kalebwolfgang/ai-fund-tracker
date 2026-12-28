import pickle,collections,sys; from names import core
H,M,K,N,ex=pickle.load(open(sys.argv[1],'rb')); c=collections.Counter()
for (d,e,o),v in H.items(): c[e]+=v
print([(core[e],v) for e,v in c.most_common(110)],len(c)); k=collections.Counter()
for (d,e,o),v in K.items(): k[e]+=v
print(k.most_common(130)); n=collections.Counter()
for (d,o),v in N.items(): n[o]+=v
print(n)
