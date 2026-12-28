# keep the 60 / 40 rules, change one thing at a time: who goes first, who is allowed, how much each gets. 8 separate stretches
from n1 import *
import itertools; from sim8 import _run
ind,spb,nw=bed('old_IND.pkl'),bed('old_SP.pkl'),newbed(); P={'I':parts(ind),'S':parts(spb),'N':parts(nw)}; at=lambda d,x:min(int(np.searchsorted(d['cal'],x)),len(d['cal'])-1)
E=[('I',ind,at(ind,a),at(ind,b)-1) for a,b in((19310101,19500101),(19500101,19700101),(19700101,19900101),(19900101,20160101))]+[('S',spb,at(spb,19850401),at(spb,19950101)-1),('S',spb,at(spb,19950101),at(spb,20160101)-2)]+[('N',nw,at(nw,20200102),at(nw,20231229)),('N',nw,at(nw,20231229),at(nw,20991231))]
def rn(d,S,ok,X,a,b,cap=.3,trail=1.,hold=9999,spots=12,szp=0.,cost=.0015,starts=(0,4,8,12,16,20)):
    if d['live'] is not None: ok=ok&d['live']
    r=[]
    for s in starts: p,tr=_run(S.astype(np.float64),ok,X,d['q0'],d['first'],d['gvi'],d['MEM'],d['ML'],d['OV'],d['LV'],d['SP'],a+s,b,spots,-1e9,cap,trail,0.,cost,szp,5,.4,hold); m=d['SP'][a+s:b+1]; e=np.diff(np.log(p))-np.diff(np.log(m)); r.append((e.mean()*25200,e.mean()/e.std()*252**.5,dd(p),len(tr)))
    return np.array(r).mean(0)
def go(order=None,allow=None,sell=None,**k):
    o=[]
    for q,d,a,b in E:
        p=P[q]; B=p['base']; S=B if order is None else order(p); ok=(np.nan_to_num(d['F']['fits'])>0)&(B>=.6)
        if allow: ok=ok&allow(p)
        X=~(B>=.4) if sell is None else sell(p); o.append(rn(d,S.astype(np.float32),ok,X,a,b,**k))
    return np.array(o)
V={'BENCHMARK':{},'cap off':dict(cap=9.),'cap 20%':dict(cap=.2),'cap 50%':dict(cap=.5),'cap 100%':dict(cap=1.),'trail 15%':dict(trail=.15),'trail 25%':dict(trail=.25),'hold 6mo max':dict(hold=126),'hold 1yr max':dict(hold=252),'8 spots':dict(spots=8),'6 spots':dict(spots=6),'16 spots':dict(spots=16)}
for k in('L12','L6','T12','T6','SW15','G200','PULL','WILD','CALM','STEADY','QUIETER','MACD','M1UP','M1DN','NEAR'):
    V['only if '+k]=dict(allow=lambda p,k=k:p[k]>0); V['first if '+k]=dict(order=lambda p,k=k:p['base']+.25*p[k])
V['only if not CALM']=dict(allow=lambda p:p['CALM']==0); V['only if not NEAR']=dict(allow=lambda p:p['NEAR']==0)
top5=['L12','T12','SW15','WILD','PULL']
V['equal points x5']=dict(order=lambda p:p['base']+.1*sum(p[k] for k in top5)); V['doubling x5 (x1.5 each)']=dict(order=lambda p:p['base']*1.5**sum(p[k] for k in top5)); V['bigger bets, doubling']=dict(order=lambda p:p['base']+.1*sum(p[k] for k in top5),szp=5.); V['bigger bets on score']=dict(szp=5.)
for a,b in itertools.combinations(top5+['STEADY','L6'],2): V[f'pair {a}+{b} worth 3x']=dict(order=lambda p,a=a,b=b:p['base']+.1*(p[a]+p[b])+.4*p[a]*p[b])
if __name__=='__main__':
    R={k:go(**v) for k,v in V.items()}; pickle.dump(R,open('z1.pkl','wb')); b=R['BENCHMARK']; print('BENCHMARK extra/yr',b[:,0].round(1),'drop',b[:,2].round(0),'n',b[:,3].round(0))
    for k in sorted(R,key=lambda k:-(R[k][:,0]-b[:,0]).mean()): z=R[k][:,0]-b[:,0]; print(f'{k:28s} vs bench',z.round(1),'better in',(z>0).sum(),'avg %+.1f'%z.mean(),'IR %.2f'%R[k][:,1].mean(),'minIR %.2f'%R[k][:,1].min(),'n6 %.0f'%R[k][6,3])
