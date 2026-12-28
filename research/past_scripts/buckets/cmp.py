from new import *
P=json.load(open('/tmp/all.json')); R=[(s,)+trend(s) for s in S]
if __name__=='__main__':
    print(len(P),'of',len(R),'with text',sum(1 for p in P.values() if p.get('d')),'missing by value',[(s['ticker'],short(s['name'])) for s,h,f,a in R if s['id'] not in P and h!='Other'][:80])
    ind=collections.defaultdict(collections.Counter)
    for s,h,f,a in R:
        p=P.get(s['id']); 
        if p: ind[h][p['i']]+=1
    for h,c in ind.items(): print(h,'|',dict(c.most_common(9)))
