from build import *
import json
O,memo=pickle.load(open('waves.pkl','rb'))
F={'t':'Internet stocks|Fiber and network gear|China internet|Smartphones|Early cloud|3D printing|Social media|Big Tech|Graphics chips|Cloud software|Stay at home|AI chips|Quantum|Optics|Memory chips|Cybersecurity|Space','e':'Gold miners|Copper and iron|Coal|Steel|Oil and gas|Fertilizer and seeds|Solar|Shale oil|Clean energy|Oil and coal|AI power|Nuclear and uranium|Rare earths','h':'Gene research biotech|Big biotech|Vaccines|Weight loss drugs'}
fam={k:f for f,v in F.items() for k in v.split('|')}
D=[l.split('|') for l in open('drivers.txt').read().strip().split('\n')]; assert len(D)==len(O),(len(D),len(O))
NM={'Crypto':'Crypto stocks','Vaccines':'Covid vaccines','Defense':'Defense','For-profit colleges':'For-profit colleges'}
out=[]; tb=[];tl=[];sh=[]
for o,dv in zip(O,D):
    assert dv[0]==o['k'],(dv[0],o['k'])
    r,mm,X,cnt,S,fit=memo[o['k']]; d=r.index; P=np.cumprod(1+r.values); Q=np.cumprod(1+mm.values); a,b=o['a'],o['b']; s=max(0,a-126); e=min(b+504,len(P)-1); st=5 if e-s<1500 else 10; ix=list(range(s,e+1,st)); 
    for z in(a,b,e): 
        if z not in ix: ix.append(z)
    ix=sorted(ix); fr=lambda t:round(t.year+(t.dayofyear-1)/365.25,3)
    g=dict(n=NM.get(o['k'],o['k']),f=fam.get(o['k'],'c'),s=fr(d[a]),p=fr(d[b]),q=fr(pd.Timestamp(o['dropd'])),sd=o['start'],pd=o['peak'],g=o['gain'],m=o['mkt'],d=o['drop'],now=int(o['now']),sc=o['score'],sm=o['smkt'],nt=len(o['tr']),nb=0 if o['tr'] else 1,st=' '.join(o['names'][:14]),u=dv[1],w=dv[2],x=[fr(d[i]) for i in ix],y=[round(P[i]/P[a]*100,1) for i in ix],z=[round(Q[i]/Q[a]*100,1) for i in ix],tr=[[fr(pd.Timestamp(x)),fr(pd.Timestamp(y)) if y else None] for x,y in o['tr']])
    out.append(g)
    if o['tr']: i=d.get_loc(pd.Timestamp(o['tr'][0][0])); tl.append((i-a)/21); sh.append((P[b]/P[i]-1)*100)
json.dump(out,open('page/waves.json','w'),separators=(',',':')); f_=[o for o in O if not o['now']]
print(len(json.dumps(out)),'months low to first buy',np.median(tl),'gain left after first buy',np.median(sh),'full gain',np.median([o['gain'] for o in O]))
print('years',np.percentile([(o['b']-o['a'])/252 for o in O],[25,50,75]).round(1),'finished drop',np.percentile([o['drop'] for o in f_],[25,50,75]),'fell half+',sum(o['drop']<=-50 for o in f_),'of',len(f_),'now',[o['k'] for o in O if o['now']],'fell half+ now',sum(o['drop']<=-50 for o in O if o['now']))
print('score beat',sum(o['score']>o['smkt'] for o in O),'lost',[(o['k'],o['score'],o['smkt']) for o in O if o['score']<=o['smkt']],'median score',np.median([o['score'] for o in O]),np.median([o['smkt'] for o in O]))
print('longest',sorted([((o['b']-o['a'])/252,o['k']) for o in O])[-4:],'shortest',sorted([((o['b']-o['a'])/252,o['k']) for o in O])[:4])
