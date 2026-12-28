import sys,glob,lzma,collections,random,pickle,time; sys.path.insert(0,'/home/claude/ai-fund-tracker')
from collector.headlines import *
m=Matcher(); t0=time.time(); seen=set(); T=collections.defaultdict(list); C=collections.defaultdict(list); CN=collections.defaultdict(collections.Counter); n=0; kept=0; O=collections.Counter(); PH=collections.defaultdict(collections.Counter); pat=dict(m.words)
for f in sorted(glob.glob('t26/*.xz')):
    for l in lzma.open(f,'rt'):
        ts,o,h,u=l.rstrip('\n').split('\t'); o=outlet(u); h=clean_title(h); u=clean_link(u)
        if not o or not wanted(h,u): continue
        if (o,u) in seen or (o,h) in seen: continue
        seen|={(o,u),(o,h)}; n+=1; w,c,nm=m.headline(h)
        if w or c: kept+=1; O[o]+=1
        for t in w:
            T[t].append((ts[:8],o,h)); x=pat[t].search(plain(h)) if t in pat else None; PH[t][x[0] if x else 'need']+=1
        for t in c-w: C[t].append((ts[:8],o,h))
        for q in nm: CN[q][0]+=1
pickle.dump((dict(T),dict(C),n,kept,O,{k:v[0] for k,v in CN.items()},dict(PH)),open('bench.pkl','wb')); print(n,kept,O.most_common(),round(time.time()-t0))
