import json,re,collections
L=json.load(open('L.json')); S=[s for s in json.load(open('/home/claude/ai-fund-tracker/docs/data/stocks.json')) if s['ticker']]
SU={s['ticker']:s for s in S}; SF={}
for s in S:
    k=re.sub(r' \(.*','',s['ticker']); SF.setdefault(k,s)
F={}; bad=collections.defaultdict(list)
old={r[1]:r for r in json.load(open('rows.json'))}
for l in open('final.txt'):
    n,b=l.strip().split(': ',1); m,r,f=[x.strip() for x in b.split('|')]
    seen=[]; M=[t for t in dict.fromkeys(m.split())]; R=[t for t in dict.fromkeys(r.split()) if t not in M]; X=[] if f=='-' else [x.strip() for x in f.split(';')]
    ok=lambda t:t in L or t in SU
    for t in M+R:
        if not ok(t): bad[t].append(n)
    for t in X:
        if t not in SF: bad['*'+t].append(n)
    F[n]=dict(main=[t for t in M if ok(t)],rel=[t for t in R if ok(t)],foreign=[t for t in dict.fromkeys(X) if t in SF])
if __name__=='__main__':
    print('missing topics',set(old)-set(F),set(F)-set(old)); print('not found',dict(bad)); print({n:(len(v['main']),len(v['rel']),len(v['foreign'])) for n,v in F.items()})
    al={t for v in F.values() for t in v['main']+v['rel']}; fo={t for v in F.values() for t in v['foreign']}; print(len(al),'US',len(fo),'foreign','not held',len([t for t in al if t not in SU]),'pairs',sum(len(v['main'])+len(v['rel'])+len(v['foreign']) for v in F.values()))
    dropped={n:[t for t in old[n][3].split() if t not in F[n]['main']] for n in old}; print('old core not main',{k:v for k,v in dropped.items() if v})
    print('names of new/odd:',{t:(L[t]['name'][:28] if t in L else SU[t]['name'][:28]) for t in 'HZN ECHO YSS HAWK LIME LFTO CCC HONA AADX XTND ELRY AVEX SWMR NANO FAC EROC FPS MAIR LGN MWH SHAZ KLRA GENB TRLN ADRX BLLN CAI FRNM MMED PAYP WSE SECZ SKYD PTRN BSP VGNT IOND BGIN CD QNC PSQL IQMX STDN GFUZ NUCL MGRT NN MPTI TIC XZO VIA ECX RNA IRDM ROKU CBOE ET NOVT STEM'.split() if t in L or t in SU})
