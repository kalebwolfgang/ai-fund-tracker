from z1 import *
from z1 import _run
b=pickle.load(open('z1.pkl','rb'))['BENCHMARK']; vr={q:np.nan_to_num(rkv(d,'vol'),nan=.5) for q,d in(('I',ind),('S',spb),('N',nw))}; sw={q:np.nan_to_num(d['F']['swing']) for q,d in(('I',ind),('S',spb),('N',nw))}
for q in P: P[q]['vr']=vr[q]; P[q]['sw']=sw[q]
def ch(a=1.5,c=.3,w=.25): return dict(order=lambda p:p['base']+w*(p['sw']>a),allow=lambda p:p['vr']>=c)
def show(k,ref=b,**v):
    r=go(**v); z=r[:,0]-ref[:,0]; print(f'{k:34s}',z.round(1),'better',(z>0).sum(),'avg %+.1f'%z.mean(),'IR %.2f'%r[:,1].mean(),'| vs SPY recent',r[6:,0].round(1)); return r
F=ch(); show('CHALLENGER',**F)
for a in(1,1.25,1.75,2): show(f'swing over {a}',**ch(a=a))
for c in(.1,.2,.4,.5): show(f'skip calmest {c:.0%}',**ch(c=c))
for w in(.05,.1,.5): show(f'swing worth {w*100:.0f} pts',**ch(w=w))
for s in(9,10,11,13,14,15): show(f'{s} spots',ref=go(spots=s),spots=s,**F)
for c in(.2,.25,.35,.4,.5): show(f'take profit {c:.0%} (vs score same)',ref=go(cap=c),cap=c,**F)
show('double cost (vs same)',ref=go(cost=.003),cost=.003,**F); show('every start day 0-39',ref=go(starts=range(0,40,2)),starts=range(0,40,2),**F)
# random stand-ins at 12 spots, same share picked
rng=np.random.default_rng(2); L=[]
for i in range(60):
    x={id(P[q]):(rng.random((P[q]['base'].shape[0],1)),rng.random((P[q]['base'].shape[0],1))) for q in 'ISN'}
    r=go(order=lambda p:(p['base']+.25*(x[id(p)][0]>.7)).astype(np.float32),allow=lambda p:np.broadcast_to(x[id(p)][1]>=.3,p['base'].shape)); L.append(r[:,0]-b[:,0])
L=np.array(L); c0=go(**F)[:,0]-b[:,0]; print('random: avg %.2f sd %.2f best %.2f; share of random at or above challenger %.2f'%(L.mean(),L.mean(1).std(),L.mean(1).max(),(L.mean(1)>=c0.mean()).mean()),'recent',L[:,6:].mean(0).round(1),L[:,6:].std(0).round(1))
# by year, and with biggest winners removed, 2020-26
d=nw; B=P['N']['base']; ok0=(np.nan_to_num(d['F']['fits'])>0)&(B>=.6); X=~(B>=.4); cal=np.array(d['cal'])
def path(S,ok,a,e,s): return _run(S.astype(np.float64),ok,X,d['q0'],d['first'],d['gvi'],d['MEM'],d['ML'],d['OV'],d['LV'],d['SP'],a+s,e,12,-1e9,.3,1.,0.,.0015,0.,5,.4,9999)
a,e=E[6][2],E[7][3]; res={}
for k,S,ok in(('score',B,ok0),('challenger',F['order'](P['N']),ok0&F['allow'](P['N']))):
    Y=[];D=[];T=[]
    for s in range(0,24,2):
        p,tr=path(S,ok,a,e,s); full=np.concatenate([d['SP'][a:a+s]/d['SP'][a],p*d['SP'][a+s]/d['SP'][a]]); y=cal[a:e+1]//10000; Y.append([full[np.where(y==q)[0][-1]]/full[max(np.where(y==q)[0][0]-1,0)]-1 for q in range(2020,2027)]); D.append(dd(full)); T.append((full[-1],len(tr),(tr[:,3]>0).mean(),np.median(tr[:,2]-tr[:,1]),tr[:,3].mean(),tr[:,4].mean()))
    res[k]=np.array(Y); print(k,'by year',(np.mean(Y,0)*100).round(0),'worst drop %.0f'%np.mean(D),'end x%.2f trades %.0f win %.2f days %.0f avg %.3f spy %.3f'%tuple(np.mean(T,0)),'range of end',np.min([t[0] for t in T]).round(2),np.max([t[0] for t in T]).round(2))
y=cal[a:e+1]//10000; m=d['SP'][a:e+1]; print('SPY',[round((m[np.where(y==q)[0][-1]]/m[max(np.where(y==q)[0][0]-1,0)]-1)*100) for q in range(2020,2027)],'x%.2f'%(m[-1]/m[0]))
# remove the 10 stocks that rose most
tot=d['LV'][e]/d['LV'][a]; own=np.unique(d['MEM'][d['MEM']>=0]); worst=own[np.argsort(-tot[own])[:20]]; sv=d['LV']; L2=sv.copy(); L2[:,worst]=d['SP'][:,None]; d['LV']=L2
print('20 biggest winners made into SPY: score',go()[6:,0].round(1),'challenger',go(**F)[6:,0].round(1)); d['LV']=sv
