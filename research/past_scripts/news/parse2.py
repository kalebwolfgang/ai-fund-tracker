import sys,lzma,pickle,re,collections; from parse import *; import pandas as pd
A='/home/claude/ai-fund-tracker/data/labels/'
tr=pd.read_csv(A+'trend_stocks.csv'); tr=tr[tr.trend!='Other']; e2t=collections.defaultdict(set)
for r in tr.itertuples():
    e='T:'+str(r.id if isinstance(r.id,str) else r.ticker)
    if e in core: e2t[fd(e)].add(r.trend)
CL={'hype':'soar\w*|surg\w*|rall(?:y|ies|ied)|boom\w*|record high|supercycle|skyrocket\w*|red hot|frenzy|rocket(?:ed|ing)|explod\w*|all time high|monster|unstoppable|best performing|mania',
'doubt':'bubble|overvalued|overheated|overhyped|too (?:late|far|expensive|hot)|crack(?:s|ing)|fray\w*|peak(?:ed|ing)?|froth\w*|run its course|running out|losing steam|time to sell|take profits?|cooling off|dot com',
'bad':'plung\w*|tumbl\w*|crash\w*|slump\w*|sink\w*|sank|slid(?:e|es|ing)|fear\w*|worr\w*|warn\w*|sell ?off|selloff|rout|cut(?:s|ting)? (?:forecast|outlook|guidance)|downgrad\w*|drop(?:s|ped)?|fall(?:s|ing)?|fell',
'shortage':'shortages?|price (?:hikes?|increases?)|higher prices|raises? prices|prices? (?:rise|rising|surge|soar|jump)|sold out|crunch|scarc\w*',
'pitch':'stocks? to buy|better buy|should you buy|buy (?:now|right now|the dip|before)|time to buy|no brainer|top stocks?|best .{0,20}stocks?|could (?:double|soar|triple)|next nvidia|millionaire'}
CR={k:re.compile(r'(?<![a-z0-9])(?:'+v+r')(?![a-z0-9])') for k,v in CL.items()}
GEN={'nytimes.com','washingtonpost.com','theguardian.com','bbc.com','bbc.co.uk','apnews.com','cnn.com','latimes.com','theverge.com','techcrunch.com','qz.com','axios.com'}
p=sys.argv[1]; W=collections.Counter(); X={}
for line in lzma.open(p,'rt',encoding='utf-8'):
    x=line.rstrip('\n').split('\t')
    if len(x)<4: continue
    d,o,s,g=x; sec,_,w=s.partition('|'); t=w.split()
    if sec in BADSEC or len(t)<3: continue
    th=set(); ts=None; i=0; n=len(t); en=set()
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
                en.add(v[0]); th|=e2t.get(v[0],set()); i+=m-1; break
        i+=1
    if ALL.search(w): th|={k for k,r in RX if r.search(w)}
    if not th and not en: continue
    cl=[k for k,r in CR.items() if r.search(w)]
    things=list(th)+['E|'+e for e in en]
    for k in things:
        W[d,k,'n',o]+=1
        for c in cl: W[d,k,c,o]+=1
pickle.dump(W,open('w_'+p.split('/')[-1][:10]+'.pkl','wb')); print(p,len(W))
