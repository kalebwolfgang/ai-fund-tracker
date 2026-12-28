import sys,json,collections,glob,lzma; sys.path.insert(0,'/home/claude/ai-fund-tracker'); from collector.headlines import *
m=Matcher(); A=collections.defaultdict(list); seen=set()
for f in sorted(glob.glob('t26/*.xz')):
    for l in lzma.open(f,'rt'):
        ts,o,h,u=l.rstrip('\n').split('\t'); o=outlet(u); h=clean_title(h)
        if not o or not wanted(h,clean_link(u)) or (o,h) in seen: continue
        seen.add((o,h)); t=plain(h).split(); have=set(t); i=0; bz=bool(have&(BUSINESS|STOCKISH|{'ai','chip','chips','tech'})) or o in("CNBC","Morningstar","Investor's Business Daily","Nikkei Asia") or bool(m.headline(h)[0])
        while i<len(t):
            for n in range(min(m.longest,len(t)-i),0,-1):
                w=' '.join(t[i:i+n]); hit=m.company.get(w)
                if hit:
                    if hit[0]=='alone': A[w].append((bz,h))
                    i+=n-1; break
            i+=1
bad={w:v for w,v in A.items() if (len(v)>=3 and sum(b for b,_ in v)/len(v)<.5) or (len(v)<3 and not any(b for b,_ in v))}
print(len(A),len(bad)); print([(w,len(v),round(sum(b for b,_ in v)/len(v),2),v[0][1][:45]) for w,v in sorted(bad.items(),key=lambda x:-len(x[1]))[:160]]); json.dump(sorted(bad),open('demote_new.json','w'))
