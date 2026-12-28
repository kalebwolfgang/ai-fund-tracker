import sys,glob,lzma,random; sys.path.insert(0,'/home/claude/ai-fund-tracker'); from collector.headlines import *
m=Matcher(); R=[]; seen=set()
for f in sorted(glob.glob('t26/*.xz')):
    for l in lzma.open(f,'rt'):
        ts,o,h,u=l.rstrip('\n').split('\t'); o=outlet(u); h=clean_title(h)
        if o and wanted(h,clean_link(u)) and (o,h) not in seen: seen.add((o,h)); R.append((o,h))
random.seed(int(sys.argv[1])); random.shuffle(R); a=b=0
for o,h in R:
    w,c,n=m.headline(h)
    if (w or c) and a<int(sys.argv[2]): a+=1; print(f'{o[:8]}|{h[:95]} => W:{sorted(w)[:4]} C:{sorted(c-w)[:3]}')
    elif not(w or c) and b<25: b+=1; sys.stderr.write(f'-- {o[:8]}|{h[:90]}\n')
