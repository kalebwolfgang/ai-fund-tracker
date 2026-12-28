import sys,lzma,pickle,re,collections; from kw import KW; from names import D,O,core,FIN,NEAR
# merge ids that are the same company
par={}
def fd(x):
    while par.setdefault(x,x)!=x: x=par[x]
    return x
for es,_ in D.values():
    for e in es[1:]: par[fd(e)]=fd(es[0])
ids=lambda es:tuple({fd(e) for e in es})
D={k:(ids(v[0])[0],v[1]) for k,v in D.items()}; O={k:ids(v)[0] for k,v in O.items() if len(set(ids(v)))==1}
RX=[(k,re.compile(r'(?<![a-z0-9])(?:'+v+r')(?![a-z0-9])')) for k,v in KW.items()]
ALL=re.compile(r'(?<![a-z0-9])(?:'+'|'.join(v for v in KW.values())+r')(?![a-z0-9])')
MIX=re.compile(r' (?:inc|corp|corporation|ltd|limited|plc|llc|co|company|companies|holdings|group|incorporated|the)$')
BADSEC={'sport','sports','football','music','tv-and-radio','film','lifestyle','food','recipes','obituaries','travel','weather','crossword'}
def run(p):
    H=collections.Counter(); M=collections.Counter(); K=collections.Counter(); N=collections.Counter(); ex=collections.defaultdict(list); cache={}
    for line in lzma.open(p,'rt',encoding='utf-8'):
        x=line.rstrip('\n').split('\t')
        if len(x)<4: continue
        d,o,s,g=x; sec,_,w=s.partition('|')
        if sec in BADSEC: continue
        N[d,o]+=1; t=w.split(); found=set()
        if len(t)>=3:
            ts=None; i=0; n=len(t)
            while i<n:
                for m in(4,3,2,1):
                    if i+m>n: continue
                    v=D.get(' '.join(t[i:i+m]))
                    if v:
                        if v[1]:
                            if v[1]==2:
                                if not(set(t[i+m:i+m+2])&NEAR): continue
                            else:
                                if ts is None: ts=set(t)
                                if not(ts&FIN): continue
                        found.add(v[0]); i+=m-1; break
                i+=1
            for e in found: H[d,e,o]+=1
            if ALL.search(w):
                for k,r in RX:
                    if r.search(w):
                        K[d,k,o]+=1
                        if len(ex[k])<400 and hash(w)%7==0: ex[k].append((d,o,w))
        ment=set(found)
        for q in g.split(';'):
            if not q: continue
            if q in cache: e=cache[q]
            else:
                z=q
                while z not in O:
                    y=MIX.sub('',z)
                    if y==z: break
                    z=y
                e=cache[q]=O.get(z)
            if e: ment.add(e)
        for e in ment: M[d,e,o]+=1
    return H,M,K,N,dict(ex)
if __name__=='__main__':
    p=sys.argv[1]; r=run(p); pickle.dump(r,open('p_'+p.split('/')[-1][:10]+'.pkl','wb')); print(p,len(r[0]),len(r[1]),len(r[2]),sum(r[3].values()))
    pickle.dump({e:fd(e) for e in core},open('canon.pkl','wb'))
