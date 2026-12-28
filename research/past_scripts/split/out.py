from moves3 import *; import pickle,numpy as np,csv as c
K,M,R,sc,fits,lead,l1,l3,l6=pickle.load(open('/tmp/new.pkl','rb')); F=final3(); T=groups(F); ix={x['topic']:j for j,x in enumerate(K)}
cap=lambda i: float((P.get(S[i]['id']) or {}).get('cap') or 0)
FIXN={280:'Materion',683:'Hunan Talkweb Information System',3422:'Visual China (was Far East Industrial Stock)',1258:'Evolv Technologies',2327:'Civista Bancshares',1914:'Happen (was LendingClub?)'}
import html
def name(i):
    if i==280: return 'Materion'
    if i==3422: return 'Visual China (once Far East Industrial Stock)'
    if i==1258: return 'Evolv Technologies'
    n=re.sub(r'\b(USD?|EUR|GBP|NOK|ZAR|SEK|CAD)\s?[\d.]+\S*','',S[i]['name']); n=re.sub(r'\b(COMMON|STOCK|CLASS [A-C]|ORDINARY|SHS|NPV)\b','',n,flags=re.I); n=re.sub(r'\s+',' ',n).strip(' ,.-')
    return n if not n.isupper() or len(n)<5 else n.title()
tr=[]
for (a,t),v in sorted(T.items(),key=lambda z:(z[0][0]=='Other',z[0])):
    us=[i for i in v if ussym(i)]; j=ix.get(t); old=collections.Counter(S[i]['trend'] for i in v)
    from_=', '.join(o for o,k in old.most_common(3)) if set(old)!={t} else 'Same as before'
    ex=[]; 
    for i in sorted(us or v,key=lambda i:-cap(i)):
        x=ussym(i) or name(i); 
        if x not in ex and not re.match(r'\d',x): ex.append(x)
        if len(ex)==6: break
    tr.append([a,t,len(v),len(us),from_,round(float(sc[-1,j])*100) if j is not None else None,round(float(sc[-43,j])*100) if j is not None else None]+[round(float(l[j])*100,1) if j is not None else None for l in(l1,l3,l6)]+[', '.join(ex)])
st=[]
for i in sorted(range(len(S)),key=lambda i:(F[i][0]=='Other',F[i],-cap(i))):
    st.append([ussym(i) or S[i]['ticker'].replace(' (Taiwan Stock Exchange)','').replace(' (Taipei Stock Exchange)',''),name(i),F[i][0],F[i][1],S[i]['trend'],'Yes' if ussym(i) else 'No'])
json.dump({'tr':tr,'st':st},open('/tmp/sheet.json','w')); print(len(tr),len(st)); print(tr[0],tr[60],st[:3],sep='\n')
