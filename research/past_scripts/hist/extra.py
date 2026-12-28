from build import *
import json
O,memo=pickle.load(open('waves2.pkl','rb')); fin=[o for o in O if not o['now']]; cur=[o for o in O if o['now']]
# paths after the high
def path(o,n=505):
    r=memo[o['k']][0]; P=np.cumprod(1+r.values); b=o['b']; return P[b:b+n]/P[b]*100
M=np.array([path(o) for o in fin if len(path(o))==505]); print('finished with full path',len(M)); t=[21,42,63,126,189,252,378,504]; print('days',t); print('p25',np.percentile(M[:,t],25,0).round()); print('p50',np.percentile(M[:,t],50,0).round()); print('p75',np.percentile(M[:,t],75,0).round())
for o in cur: p=path(o); k=len(p)-1; print(o['k'],o['peak'],'days since',k,'now %.0f'%p[-1],'typical at this age %.0f'%np.median(M[:,k]),'share of past waves lower at this age %.2f'%(M[:,k]<p[-1]).mean())
# recoveries: after being down 40% within ~6 months, back above old high within 2y / 5y?
A=[];
for o in fin:
    P=np.cumprod(1+memo[o['k']][0].values); b=o['b']; w=P[b:b+127]/P[b]
    if w.min()<=.6: A.append((o['k'],o['peak'][:4],(P[b+1:b+505]>P[b]).any(),(P[b+1:b+1261]>P[b]).any() if len(P)>b+1260 else None,next((i/252 for i in range(1,len(P)-b) if P[b+i]>P[b]),None)))
print('fell 40%+ in 6 months:',len(A),'new high in 2y',sum(a[2] for a in A),'5y',sum(bool(a[3]) for a in A),'of',sum(a[3] is not None for a in A),[a for a in A if a[2] or a[3]])
B=[(P:=np.cumprod(1+memo[o['k']][0].values),o['b']) for o in fin]; print('any finished: new high in 2y',sum((P[b+1:b+505]>P[b]).any() for P,b in B),'5y',sum((P[b+1:b+1261]>P[b]).any() for P,b in B if len(P)>b+1260),sum(len(P)>b+1260 for P,b in B))
# exit: when the score got out after the high; and the last 6 months of the climb
ex=[];sp=[]
for o in O:
    r=memo[o['k']][0]; d=r.index; P=np.cumprod(1+r.values); a,b=o['a'],o['b']
    if b-a>189: sp.append(((P[b]/P[b-126]-1)*100,(P[b]/P[a]-1)*100))
    if o['tr'] and o['tr'][-1][1] and pd.Timestamp(o['tr'][-1][1])>d[b]: i=d.get_loc(pd.Timestamp(o['tr'][-1][1])); ex.append(((i-b),(P[i]/P[b]-1)*100,(P[b:b+505].min()/P[b]-1)*100))
ex=np.array(ex); print('score exits after the high',len(ex),'median days',np.median(ex[:,0]),'median below high',np.median(ex[:,1]),'median eventual drop',np.median(ex[:,2])); sp=np.array(sp); print('last 6 months of climb median gain',np.median(sp[:,0]),len(sp))
# best and worst groups each year
TH3={}; exec(open('waves2.py').read().split("OUT=[]")[0].split("import json")[1].split("W=[(")[0].replace("BK,_,m=pickle.load(open('bk.pkl','rb'));",'')); 
skip={'Graphics chips','Early electric cars','Oil and coal','Clean energy','Metaverse','E-cigarettes','GPS'}; YR={}
for k,v in TH2.items():
    if k in skip: continue
    r,X,cnt=basket(v.split(),3)
    for y in range(1998,2027):
        x=r[r.index.year==y]
        if x.notna().mean()>.97: YR.setdefault(y,[]).append((round(((1+x.fillna(0)).prod()-1)*100),k))
mk_={y:round(((1+m[m.index.year==y]).prod()-1)*100) for y in range(1998,2027)}
for y in YR: YR[y].sort(reverse=True); print(y,mk_[y],len(YR[y]),YR[y][:3],YR[y][-2:])
json.dump(dict(M=[np.percentile(M[:,::7],q,0).round(1).tolist() for q in(25,50,75)],cur=[dict(n=o['k'],y=path(o)[::7].round(1).tolist()+[round(float(path(o)[-1]),1)],last=len(path(o))-1,pk=o['peak']) for o in cur],yr={y:[mk_[y],YR[y][:3],YR[y][-1]] for y in YR}),open('extra.json','w'))
