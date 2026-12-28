from z1 import *
from z1 import _run
b=pickle.load(open('z1.pkl','rb'))['BENCHMARK']; vr={q:np.nan_to_num(rkv(d,'vol'),nan=.5) for q,d in(('I',ind),('S',spb),('N',nw))}; sw={q:np.nan_to_num(d['F']['swing']) for q,d in(('I',ind),('S',spb),('N',nw))}
for q in P: P[q]['vr']=vr[q]; P[q]['sw']=sw[q]
def ch(a=1.5,c=.3,w=.25): return dict(order=lambda p:p['base']+w*(p['sw']>a),allow=lambda p:p['vr']>=c)
def show(k,ref=b,**v):
    r=go(**v); z=r[:,0]-ref[:,0]; print(f'{k:34s}',z.round(1),'better',(z>0).sum(),'avg %+.1f'%z.mean(),'IR %.2f'%r[:,1].mean(),'| vs SPY recent',r[6:,0].round(1)); return r
