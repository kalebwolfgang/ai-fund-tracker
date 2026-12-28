import sys,glob,lzma,collections,random; sys.path.insert(0,'/home/claude/ai-fund-tracker')
from collector.headlines import *
m=Matcher(); H=collections.defaultdict(list); seen=set()
for f in sorted(glob.glob('t26/*.xz')):
    for l in lzma.open(f,'rt'):
        ts,o,h,u=l.rstrip('\n').split('\t'); o=outlet(u); h=clean_title(h); u=clean_link(u)
        if not o or not wanted(h,u) or (o,h) in seen: continue
        seen.add((o,h)); t=plain(h).split(); have=set(t); i=0
        while i<len(t):
            for n in range(min(m.longest,len(t)-i),0,-1):
                w=' '.join(t[i:i+n]); hit=m.company.get(w)
                if hit and (hit[0]=='alone' or hit[0]=='business' and have&BUSINESS or hit[0]=='bank' and not have&CALLS or hit[0]=='stock' and set(t[i+n:i+n+2])&STOCKISH): H[w].append((hit[0],hit[1],h)); i+=n-1; break
            i+=1
random.seed(2); a,b=int(sys.argv[1]),int(sys.argv[2])
for w,v in sorted(H.items(),key=lambda x:-len(x[1]))[a:b]: print(f'{w} [{v[0][0]}→{v[0][1][:18]}] {len(v)}:',' / '.join(x[2][:55] for x in random.sample(v,min(3,len(v)))))
print(len(H))
