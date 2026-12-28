from base import *
MIN=20
big=[t for t,c in CNT.most_common() if c>=MIN]
order=['Food, drinks and tobacco','Stores','Restaurants','Clothes and shoes','Household, beauty and toy brands','Airlines, hotels, travel and casinos','Online shopping','Homebuilders and building supplies','Real estate','Railroads, trucking and shipping','Phone and cable companies','Business services','Industrial supplies','Games and streaming','Other','Insurance','Investment firms','Stock exchanges and data','Big banks','Payment apps','Crypto and trading apps','Oil producers and refiners','Natural gas','Chemicals and packaging','Steel, copper, aluminum and coal','Gold, silver and platinum','Regular utilities','Uranium','Car parts and tires','Electric cars','Smart farm and heavy machines','Factory automation','Medical devices','Lab tools','Hospitals and health insurers','Big drug makers','Cancer drugs','Immune system drugs','Brain drugs','Heart, kidney and liver drugs','Gene editing']
order+= [t for t in big if t not in order and t!='Regional banks']
out=[];tot=0
for t in order:
    r=[(i,s) for i,s in enumerate(S) if s['trend']==t]
    r.sort(key=lambda z:((P.get(z[1]['id']) or {}).get('i') or 'zz',z[1]['name']))
    out.append(f'## {t} ({len(r)})'); last=None
    for i,s in r:
        p=P.get(s['id']) or {}; ind=p.get('i') or '?'
        if ind!=last: out.append(f'[{ind}]'); last=ind
        out.append(f"{i} {s['ticker'] or '-'} {nm(s)}: "+(core(p,150) if p.get('d') else '(NONE)')); tot+=1
pages=[];cur='';
for l in out:
    if len(cur)+len(l)>28500: pages.append(cur);cur=''
    cur+=l+'\n'
pages.append(cur)
for k,x in enumerate(pages): open(f'p{k:02}.txt','w').write(x)
print(len(order),tot,len(pages)); print([(t,CNT[t]) for t in order if CNT[t]<26])
