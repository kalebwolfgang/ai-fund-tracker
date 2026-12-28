from z1 import *
nc=lambda p:p['CALM']==0; sw=lambda p:p['base']+.25*p['SW15']; wl=lambda p:p['WILD']>0
sx=lambda p:p['base']*1.5**(p['SW15']+p['WILD']); sp3=lambda p:p['base']+.1*(p['SW15']+p['WILD'])+.4*p['SW15']*p['WILD']
b=pickle.load(open('z1.pkl','rb'))['BENCHMARK']
def show(k,**v):
    r=go(**v); z=r[:,0]-b[:,0]; print(f'{k:44s}',z.round(1),'better',(z>0).sum(),'avg %+.1f'%z.mean(),'IR %.2f'%r[:,1].mean(),'| recent extra vs SPY',r[6:,0].round(1),'drop',r[6:,2].round(0)); return r
R={}
for sp in(12,16): 
  for h in(252,9999):
    for on,o in(('none',None),('swing first',sw)):
      for an,a in(('all',None),('not calm',nc),('wild only',wl)): R[(sp,h,on,an)]=show(f'{sp} spots, hold {h}, {on}, {an}',spots=sp,hold=h,order=o,allow=a)
F=dict(spots=16,hold=252,order=sw,allow=nc); print('-- challenger, changes')
for k,v in {'exponential swing/wild':dict(order=sx),'pair swing+wild 3x':dict(order=sp3),'20 spots':dict(spots=20),'14 spots':dict(spots=14),'10 spots':dict(spots=10),'cap 20':dict(cap=.2),'cap 40':dict(cap=.4),'cap 50':dict(cap=.5),'cap off':dict(cap=9.),'hold 189':dict(hold=189),'hold 315':dict(hold=315),'double cost':dict(cost=.003)}.items(): show(k,**{**F,**v})
r=go(cost=.003); print('benchmark at double cost',(r[:,0]).round(1))
# luck: order by pure random number per group, 40 times
rng=np.random.default_rng(1); L=[]
for i in range(30):
    x=[rng.random((P[q]['base'].shape[0],1)).astype(np.float32) for q in 'ISN']; m={id(P[q]):y for q,y in zip('ISN',x)}
    r=go(order=lambda p:p['base']+.25*(m[id(p)]>.7),allow=lambda p:np.broadcast_to(m[id(p)]>.15,p['base'].shape),spots=16,hold=252); L.append(r[:,0]-b[:,0])
L=np.array(L); print('random stand-in: avg gain %.2f sd %.2f max %.2f | recent avg'%(L.mean(),L.mean(1).std(),L.mean(1).max()),L[:,6:].mean(0).round(1),'sd',L[:,6:].std(0).round(1))
