from cmp import *
def core(p,n=105):
    d=(p.get('d') or '').replace('\n',' ')
    d=re.sub(r'\([^)]*\)','',d); d=re.sub(r',? ?together with (its|their) [^,]*,','',d); d=re.sub(r'\bthrough its subsidiaries,?','',d)
    m=re.search(r'\b(engages? in|is engaged in|operates as|operates|provides?|develops?|designs?|manufactures?|offers?|is an?|focuses on|researches|explores|owns|produces|sells|an? [a-z\- ]*(company|corporation|firm|bank),)',d)
    if m: d=d[m.start():]
    d=re.sub(r'^(engages? in the|is engaged in the|engages? in|is engaged in|operates as an?|is an?) ','',d); d=re.sub(r'\b(the|and|a|an|of|for|in|various|worldwide|internationally|primarily|as well as|solutions|products|related)\b ?','',d); d=re.sub(r'\s+',' ',d)
    return d[:n].strip()
def show(trs,n=105):
    for t in trs:
        rows=[(s['ticker'] or short(s['name']),core(P[s['id']],n)+('' if not P[s['id']].get('second') else ' ['+(P[s['id']]['n'] or '')[:22]+']')) for s,h,f,a in R if h==t and s['id'] in P]
        print(f'## {t}'); print(' | '.join(f'{a}: {b}' for a,b in rows))
ALL=[t['topic'] for t in T]+[n for _,n,_ in NEW]+['Other']
if __name__=='__main__': a,b=int(sys.argv[1]),int(sys.argv[2]); show(ALL[a:b])
