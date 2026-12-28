from base import *; import sys
TX=json.load(open('txt.json')); PX=json.load(open('px.json'))
def clean(d):
    d=d.replace('\n',' '); d=re.sub(r'\([^)]*\)','',d); d=re.sub(r',? ?together with (its|their) [^,]*,','',d)
    return d
STOP=r"\b(the|and|a|an|of|for|in|various|worldwide|internationally|primarily|as well as|solutions|products|related|company|company's|its|it|also|offers|provides|engages|engaged|is|to|with|that|other|their|through|subsidiaries|services|which|such as|include|includes|including|under|sale|sales|manufacture|manufactures|manufacturing|development|develops|design|designs|sells|production|research|United States|China|Japan|Taiwan|South Korea|Korea|Europe|Asia|Middle East|Africa|Latin America|North America|Americas|Asia-Pacific|Asia Pacific|Canada|are|on|by|from|at|or|has|used)\b ?"
def core(p,n=170):
    full=clean(p.get('d') or ''); d=full
    m=re.search(r'\b(engages? in|is engaged in|operates as|operates|provides?|develops?|designs?|manufactures?|offers?|is an?|focuses on|researches|explores|owns|produces|sells|an? [a-z\- ]*(company|corporation|firm|bank),)',d)
    if m and m.start()<200: d=d[m.start():]
    sq=lambda x: re.sub(r'\s+',' ',re.sub(r'( ,)+',',',re.sub(STOP,'',x,flags=re.I))).strip(' ,.;')
    seg=re.search(r'(?:operates?|business(?:es)?) (?:in|through|under) ([^.]{8,400}?)(?:segments?|divisions?)\b',full) or re.search(r'segments?[,:;]? ([^.]{8,200})\.',full)
    a=sq(d); s=sq(seg.group(1))[:90] if seg else ''
    return a[:n]+(' {'+s+'}' if s and s[:25] not in a[:n] else '')
def line(s,n=170):
    i=s['id']; p=P.get(i); f=''
    if i in TX:
        t=TX[i]
        if t['svm']!=s['trend'] and t['knn']!=s['trend']: f+=' !T:'+(t['svm'] if t['svm']==t['knn'] else t['svm']+'/'+t['knn'])
    x=PX.get(s['ticker']) if ' ' not in s['ticker'] else None
    if x and x['own'] is not None and x['best'][0][1]-x['own']>.12 and x['rank']>3: f+=f" !P:{x['best'][0][0]} {x['best'][0][1]:.2f} v {x['own']:.2f}"
    nm=re.sub(r'\b(Inc|Corp|Ltd|PLC|Co|Corporation|Limited|Holdings?|Group|Company|SA|AG|NV|Class [A-C]|Technology|Technologies)\b\.?,?','',s['name'],flags=re.I); nm=re.sub(r'\s+',' ',nm)[:20].strip(' ,.')
    return f"{s['ticker']} {nm}: "+(core(p,n) if p else '(NO DESCRIPTION)')+f
def show(trs,n=170):
    for t in trs:
        r=[s for s in S if s['trend']==t]; print(f'## {t} ({len(r)})')
        for s in r: print(line(s,n))
if __name__=='__main__':
    names=[t['trend'] for t in T]
    n=int(sys.argv[3]) if len(sys.argv)>3 else 170
    show(names[int(sys.argv[1]):int(sys.argv[2])],n)
