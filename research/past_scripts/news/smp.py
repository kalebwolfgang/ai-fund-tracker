import lzma,re,random; from kw import KW
r=re.compile(r'(?<![a-z0-9])(?:'+KW['Firewalls']+r'|fortinet|palo alto networks|check point|zscaler|crowdstrike)(?![a-z0-9])'); q=[]
for f in('raw/2026-03-23.tsv.xz','raw/2026-12-21.tsv.xz'):
    for l in lzma.open(f,'rt'):
        x=l.split('\t')
        if x[0]>='20261127' and r.search(x[2]): q.append((x[0],x[1],x[2].split('|')[-1][:95]))
random.seed(3); print(len(q)); [print(*z) for z in sorted(random.sample(q,min(35,len(q))))]
