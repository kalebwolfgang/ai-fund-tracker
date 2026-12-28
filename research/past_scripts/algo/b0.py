from sim8 import *
import time
S=f('score'); OK=f('fits')>0; X=~(S>=.4); D0,D1,E0,E1=d2('2020-01-02'),d2('2023-12-29'),d2('2023-12-29'),n-1
def rep(lab,S,OK,X,**k):
    o=[]
    for a,b in((D0,D1),(E0,E1),(D0,E1)):
        r=[]
        for s in(0,7,14,21):
            for sp in(8,12,16): p,tr=run(S,OK,X,a+s,b,spots=sp,**k); m=SP[a+s:b+1]; r.append((ann(p),ann(m),dd(p),len(tr)))
        r=np.array(r).mean(0); o.append('%5.1f%%/yr (SPY %.1f) drop %.0f n%d'%tuple(r))
    print(f'{lab:26s}',' | '.join(o))
print('avg stock group per yr'); t=time.time()
rep('BENCHMARK cap30',S,OK,X,cap=.3); rep('no cap',S,OK,X); rep('trail 20',S,OK,X,trail=.2); rep('random picks',np.random.default_rng(0).random(S.shape),OK|True,X,cap=.3); rep('cap30 no cost',S,OK,X,cap=.3,cost=0.); print(time.time()-t)
p,tr=run(S,OK,X,D0,E1,cap=.3); y=pd.Series(p/p[0],index=[c[:4] for c in cal[D0:E1+1]]).groupby(level=0).last(); m=pd.Series(SP[D0:E1+1]/SP[D0],index=y.index.repeat([sum(c[:4]==z for c in cal[D0:E1+1]) for z in y.index])).groupby(level=0).last(); print((y/y.shift(1).fillna(1)-1).round(3).to_dict()); print((m/m.shift(1).fillna(1)-1).round(3).to_dict()); print('trades',len(tr),'win',(tr[:,3]>0).mean(),'beat',(tr[:,3]>tr[:,4]).mean())
