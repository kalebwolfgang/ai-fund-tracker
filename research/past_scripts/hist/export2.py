from build import *
import json
O,memo=pickle.load(open('waves2.pkl','rb')); old=[l.split('|') for l in open('drivers.txt').read().strip().split('\n')]; O1,_=pickle.load(open('waves.pkl','rb'))
DV={(o['k'],o['peak'][:4]):(l[1],l[2]) for o,l in zip(O1,old)}; DV.update({(a,b):(c,d) for a,b,c,d in [l.split('|') for l in open('new.txt').read().strip().split('\n')]})
miss=[(o['k'],o['peak'][:4]) for o in O if (o['k'],o['peak'][:4]) not in DV]; print('missing',miss); TG={k:t for l in open('tags.txt').read().strip().split('\n') for t,v in [l.split('|')] for k in v.split(',')}; print('untagged',{o['k'] for o in O if o['k'] not in TG})
F={'t':'Internet stocks|Fiber and network gear|China internet|Smartphones|Early cloud|3D printing|Social media|Big Tech|Graphics chips|Cloud software|Stay at home|AI chips|Quantum|Optics|Memory chips|Cybersecurity|Space|Chip machines|Video games|AI software|AI clouds|Drones|Data center builders','e':'Gold miners|Silver miners|Copper and iron|Coal|Steel|Oil and gas|Fertilizer and seeds|Solar|Shale oil|Clean energy|Oil and coal|AI power|Nuclear and uranium|Rare earths|Uranium|Lithium','h':'Gene research biotech|Big biotech|Vaccines|Weight loss drugs|Gene editing'}
fam={k:f for f,v in F.items() for k in v.split('|')}; NM={'Crypto':'Crypto stocks','Vaccines':'Covid vaccines'}; import collections; ct=collections.Counter(o['k'] for o in O); fr=lambda t:round(t.year+(t.dayofyear-1)/365.25,3)
out=[];tl=[];ex=[]
for o in O:
    r,mm,X,cnt,S,fit=memo[o['k']]; d=r.index; P=np.cumprod(1+r.values); Q=np.cumprod(1+mm.values); a,b=o['a'],o['b']; s=max(0,a-126); e=min(b+504,len(P)-1); st=6 if e-s<1500 else 12; ix=sorted(set(range(s,e+1,st))|{a,b,e}); dv=DV[(o['k'],o['peak'][:4])]
    g=dict(n=NM.get(o['k'],o['k'])+(' '+o['start'][:4] if ct[o['k']]>1 else ''),f=fam.get(o['k'],'c'),c=TG[o['k']],s=fr(d[a]),p=fr(d[b]),q=fr(pd.Timestamp(o['dropd'])),sd=o['start'],pd=o['peak'],g=o['gain'],m=o['mkt'],d=o['drop'],now=int(o['now']),sc=o['score'],sm=o['smkt'],nt=len(o['tr']),nb=0 if o['tr'] else 1,st=' '.join(o['names'][:14]),u=dv[0],w=dv[1],bs=[[t,v] for v,t in o['sg'][:2]],ws=[o['sg'][-1][1],o['sg'][-1][0]] if len(o['sg'])>2 else None,last=round((P[b]/P[b-126]-1)*100) if b-a>189 else None,x=[fr(d[i]) for i in ix],y=[round(P[i]/P[a]*100,1) for i in ix],z=[round(Q[i]/Q[a]*100,1) for i in ix],tr=[[fr(pd.Timestamp(x)),fr(pd.Timestamp(y)) if y else None] for x,y in o['tr']],nowp=round((P[-1]/P[b]-1)*100))
    if o['tr']:
        i=d.get_loc(pd.Timestamp(o['tr'][0][0])); tl.append(((i-a)/21,(P[b]/P[i]-1)*100)); z=o['tr'][-1][1]
        if z and pd.Timestamp(z)>d[b]: i=d.get_loc(pd.Timestamp(z)); g['ex']=[int(i-b),round((P[i]/P[b]-1)*100)]; ex.append(g['ex'])
        else: g['ex']=None
    else: g['ex']=None
    out.append(g)
fin=[o for o in O if not o['now']]; M=[]; rec=[]
for o in fin:
    P=np.cumprod(1+memo[o['k']][0].values); b=o['b']; M.append(P[b:b+505]/P[b]*100); w=np.where(P[b:b+127]/P[b]<=.6)[0]
    if len(w): t=b+w[0]; full=len(P)>b+1260; rec.append(((P[t:b+505]>P[b]).any(),(P[t:b+1261]>P[b]).any() if full else None))
M=np.array(M); allrec=[(bool((P[b+int(np.argmin(P[b:b+505])):b+1261]>P[b]).any())) for o in fin for P,b in [(np.cumprod(1+memo[o['k']][0].values),o['b'])] if len(P)>b+1260]
print('n',len(O),'yrs',np.percentile([(o['b']-o['a'])/252 for o in O],[25,50,75]).round(1),'gain',np.median([o['gain'] for o in O]),'half',sum(o['drop']<=-50 for o in fin),len(fin),'med drop',np.median([o['drop'] for o in fin]),'beat',sum(o['score']>o['smkt'] for o in O),[(o['k'],o['start'][:4],o['score'],o['smkt']) for o in O if o['score']<=o['smkt']])
print('score med',np.median([o['score'] for o in O]),'mkt',np.median([o['smkt'] for o in O]),'months late',np.median([t[0] for t in tl]).round(1),'exit days/below',np.median(ex,0),len(ex)); print('down 40 in 6m:',len(rec),'back in 2y',sum(r[0] for r in rec),'back in 5y',sum(bool(r[1]) for r in rec),'of',sum(r[1] is not None for r in rec)); print('current down 40%+ at worst',sum(o['drop']<=-40 for o in O if o['now']),'of',sum(o['now'] for o in O),'last6 med',np.median([g['last'] for g in out if g['last'] is not None]))
cs=[]
for t,l in(('tech','New technology'),('china','Demand from China or a shortage'),('habit','A shift in how people spend'),('drug','New medicines'),('gov','Government rules or money'),('money','Cheap money, fear or recovery')):
    q=[o for o in O if TG[o['k']]==t]; f_=[o for o in q if not o['now']]; cs.append([l,len(q),round(float(np.median([(o['b']-o['a'])/252 for o in q])),1),round(float(np.median([o['gain'] for o in q]))),round(float(np.median([o['drop'] for o in f_])))]); print(cs[-1],len(f_))
cur=[dict(n=g['n'],pk=g['pd'],y=[round(float(v),1) for v in (lambda P,b:P[b:b+505:7]/P[b]*100)(np.cumprod(1+memo[o['k']][0].values),o['b'])],e=len(memo[o['k']][0])-1-o['b'],l=round(100+g['nowp'])) for o,g in zip(O,out) if o['now']]
# yearly winners, only while the trend was a real thing
src=open('waves2.py').read(); exec(src[src.index("TH2=dict(TH)"):src.index("W=[(")])
act={'Internet stocks':(1998,2014),'Fiber and network gear':(1998,2020),'Gene research biotech':(1998,2009),'Early cloud':(2004,2012),'Smartphones':(2003,2014),'Stay at home':(2019,2022),'Vaccines':(2020,2023),'Meme stocks':(2020,2022),'Big Tech':(2012,2026),'AI chips':(2016,2026),'AI clouds':(2025,2026),'AI software':(2023,2026),'Quantum':(2024,2026),'Rare earths':(2024,2026),'Space':(2021,2026),'Crypto':(2018,2026),'Drones':(2024,2026),'Data center builders':(2022,2026),'AI power':(2023,2026),'Electric cars':(2019,2026),'Social media':(2012,2026),'Solar':(2006,2026),'Nuclear and uranium':(2006,2026),'Shale oil':(2005,2020),'Payment companies':(2009,2026),'For-profit colleges':(1998,2012),'Cloud software':(2012,2026),'Big biotech':(2010,2026),'Macau casinos':(2004,2026)}
skip={'Energy drinks and coffee','Clean hydrogen','Uranium','Graphics chips','Early electric cars','Oil and coal','Clean energy','Robots','Robots and automation','Weight loss drugs','Used cars','Sports betting','Cruises and airlines'}
yr=[]
for y in range(1998,2027):
    L=[]
    for k,v in TH2.items():
        if k in skip or not(act.get(k,(0,9999))[0]<=y<=act.get(k,(0,9999))[1]): continue
        if (k,'b') not in memo: memo[(k,'b')]=basket(v.split(),3)[0]
        x=memo[(k,'b')]; x=x[x.index.year==y]
        if x.notna().mean()>.97: L.append((round(((1+x.fillna(0)).prod()-1)*100),NM.get(k,k)))
    L.sort(reverse=True); mk1=round(((1+m[m.index.year==y]).prod()-1)*100); yr.append([y,mk1,[[n,v] for v,n in L[:3]],[L[-1][1],L[-1][0]],len(L)]); print(yr[-1])
json.dump(out,open('page/waves.json','w'),separators=(',',':')); json.dump(dict(band=[np.percentile(M[:,::7],q,0).round(1).tolist() for q in(25,50,75)],cur=cur,cs=cs,yr=yr),open('page/more.json','w'),separators=(',',':')); import os; print(os.path.getsize('page/waves.json'),os.path.getsize('page/more.json')); print([(g['n'],g['bs'],g['ws']) for g in out][::6])
