import w3; from w3 import *
from k13 import port3,rk,no,many,T1,T2,T3
import k6
def rob(e,x=None,**k):   # average over neighbours: slots and start days
    L=[stS(e,x,K=K,**k) for K in(25,40,60)]; return {a:np.mean([l[a] for l in L]) for a in L[0]}
rows=[]; dipv=[('any time',np.ones_like(q,bool)),('down 3%+ this week',s5<-.03),('down 6%+ this week',s5<-.06),('down 3%+ but above 200 day',(s5<-.03)&(LVs>sma(200))),('up 3%+ this week',s5>.03),('new 3mo high',LVs>=pd.DataFrame(LVs.T).rolling(63,min_periods=63).max().values.T*.9999)]
EXS={'+10, else 3mo':dict(tgt=.1,maxd=63),'+10, else 6mo':dict(tgt=.1,maxd=126),'+15, else 3mo':dict(tgt=.15,maxd=63),'+20, else 3mo':dict(tgt=.2,maxd=63),'+30, else 6mo':dict(tgt=.3,maxd=126),'hold 3mo':dict(maxd=63),'hold 6mo':dict(maxd=126),'trail 25':dict(trail=.25)}
for qn,mk in(('score top 5%',ok&(q>.95)),('score top 10%',ok&(q>.9)),('score top 20%',ok&(q>.8))):
    for dn,dm in dipv:
        w=np.where(mk&dm,q,0)
        for b,x in EXS.items(): rows.append(dict(stock=qn,when=dn,exit=b,**rob(w,**x)))
d=pd.DataFrame(rows); d['x']=(d.x1*3.9+d.x2*3)/6.9; d.to_pickle('w4.pkl'); c=['x1','x2','x','dd','yr','win','p10','avg','vs','days']
for k in('stock','when','exit'): print(d.groupby(k)[c].mean().round(1).sort_values('x').to_string())
print(d.sort_values('x',ascending=False).head(14).round(1).to_string())
print('- faster versions of the 24-vote score: ahead of SPY a year 20-23 / 24-25 / 2026, trades a year')
SH={'as is':SIG,'1, 3 months and 50 day':(f_('l21')+f_('l63')+f_('g50'))/3,'3, 6 months and 50 day':(f_('l63')+f_('l126')+f_('g50'))/3,'all speeds':(f_('l21')+f_('l63')+f_('l126')+f_('l12_1')+f_('g50')+f_('g200'))/6}
for nm,s_ in SH.items():
    QQQ_['f']=rk(no(s_+NEW/2,~many)); k6.clus.cache_clear()
    for step in(5,10,21):
        L=[]
        for T in(T1,T2,T3):
            P_=[port3('f',*T,N=N,cap=c_,step=step,off=of,keep=kp) for N in(20,30) for c_ in(3,) for kp in(.7,.85) for of in(0,step//2)]; p=np.mean([z[0] for z in P_],0); s=SP[T[0]:T[1]+1]/SP[T[0]]; L.append(ann(p)-ann(s)); to=np.mean([z[1] for z in P_])
        print(f"{nm:26} check every {step:2} days: {L[0]:+5.1f} {L[1]:+5.1f} {L[2]:+5.1f}  money turned over {to:.0f}x a year",flush=True)
