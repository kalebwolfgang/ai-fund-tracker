# three separate counts per trend, a story counted once per trend: T = trend words in the headline and no member company; C = member company in the headline; M = member company only named inside
import sys,lzma,pickle,re,collections; from parse import *; import pandas as pd
A='/home/claude/ai-fund-tracker/data/labels/'; tr=pd.read_csv(A+'trend_stocks.csv'); tr=tr[tr.trend!='Other']; e2t=collections.defaultdict(set)
for r in tr.itertuples():
    e='T:'+str(r.id if isinstance(r.id,str) else r.ticker)
    if e in core: e2t[fd(e)].add(r.trend)
NOISE={fd(e) for e,n in core.items() if n.split()[0] in('alphabet','meta','twitter','nasdaq','new','netflix','facebook') and n in('alphabet','meta platforms','twitter','nasdaq','new york times','news','netflix')}  # share buttons and tickers in page footers
p=sys.argv[1]; W=collections.Counter(); cache={}
for line in lzma.open(p,'rt',encoding='utf-8'):
    x=line.rstrip('\n').split('\t')
    if len(x)<4: continue
    d,o,s,g=x; sec,_,w=s.partition('|'); t=w.split()
    if sec in BADSEC: continue
    en=set(); th=set()
    if len(t)>=3:
        ts=None; i=0; n=len(t)
        while i<n:
            for m in(4,3,2,1):
                if i+m>n: continue
                v=D.get(' '.join(t[i:i+m]))
                if v:
                    if v[1]==2:
                        if not(set(t[i+m:i+m+2])&NEAR): continue
                    elif v[1]:
                        if ts is None: ts=set(t)
                        if not(ts&FIN): continue
                    en.add(v[0]); i+=m-1; break
            i+=1
        if ALL.search(w): th={k for k,r in RX if r.search(w)}
    ct=set().union(*[e2t.get(e,set()) for e in en]) if en else set()
    me=set()
    for q in g.split(';'):
        if not q: continue
        if q not in cache:
            z=q
            while z not in O:
                y=MIX.sub('',z)
                if y==z: break
                z=y
            cache[q]=O.get(z)
        e=cache[q]
        if e and e not in NOISE: me|=e2t.get(e,set())
    for k in th-ct: W[d,k,'T',o]+=1
    for k in ct: W[d,k,'C',o]+=1
    for k in me-ct-th: W[d,k,'M',o]+=1
pickle.dump(W,open('k3_'+p.split('/')[-1][:10]+'.pkl','wb')); print(p,len(W))
