from new import *; import math
R=[(s,trend(s)[0]) for s in S]; size=collections.Counter(h['fund'] for s in S for h in s['holders']); hs=[{h['fund'] for h in s['holders']} for s,_ in R]; lab=[t for _,t in R]
area={t['topic']:t['area'] for t in T}
by=collections.defaultdict(lambda:collections.Counter())
for h,l in zip(hs,lab):
    for f in h: by[f][l]+=1
base=collections.Counter(lab)
def guess(h,l):
    sc=collections.Counter()
    for f in h:
        for k,v in by[f].items():
            v=v-(k==l); 
            if v>0: sc[k]+= v/size[f]*math.log(len(S)/size[f]) * (v/ size[f])/( (base[k]-(k==l)+3)/len(S))**.5
    return [k for k,_ in sc.most_common(3)]
for lo,hi in((1,1),(2,3),(4,8),(9,99)):
    ix=[i for i in range(len(S)) if lo<=len(hs[i])<=hi and lab[i]!='Not a stock']; g=[(guess(hs[i],lab[i]),lab[i]) for i in ix]
    print(lo,hi,len(ix),'right %.0f%%'%(100*np.mean([l==x[0] if x else 0 for x,l in g])),'in top 3 %.0f%%'%(100*np.mean([l in x for x,l in g])),'same area %.0f%%'%(100*np.mean([(area.get(l,l)==area.get(x[0],x[0])) if x else 0 for x,l in g])))
print(collections.Counter(lab).most_common(8), collections.Counter(lab)['Other'], len(set(lab)))
