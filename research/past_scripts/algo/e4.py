import e3; from e3 import *
L3=[O,Qn,Qm]
print('- luck check: random teams'); rg=np.random.default_rng(9); L=[]
for i in range(10):
    zq=[q(np.repeat(rg.normal(size=(n//63+2,m)),63,0)[:n]) for _ in range(3)]; p=account(zq,vs=(0,9,18)); L.append(ann(p,T))
print('10 random: avg %+.1f best %+.1f'%(np.mean(L),max(L)),flush=True)
for s0 in(10,30,50): p=account(L3,a=A+s0); print(f'start {s0} later {ann(p,(A+s0,Z)):+.1f}',end=' | ')
for d in('2021-01-04','2022-01-03','2023-01-03','2024-01-02','2025-01-02','2026-01-02'): a=d2(d); p=account(L3,a=a); print(f'fresh start {d}: {ann(p,(a,Z)):+.1f}/yr',flush=True)
for i in range(3): kp=rg.random(m)<.7; show('random 70% of stocks',account([rk(np.where(kp&many,Q_,np.where(kp,-9,np.nan))) for Q_ in L3]))
show('strength team = prices only',account([q(Ra(SIG)),Qn,Qm])); show('news over 42 days',account([O,q(Ra(news(42))),Qm])); show('news over 63 days',account([O,q(Ra(news(63))),Qm])); show('fame above 200 day',account([O,TRY['fame, only above 200 day'],Qm]))
show('4th: overnight climbers',account(L3+[ST['overnight climbers']])); show('4th: fame + strength',account(L3+[TRY['fame + strength']])); show('4th: managers + strength',account(L3+[TRY['managers + strength']])); show('4th: more buyers than usual only',account(L3+[ST['more buyers than usual']]))
p=pd.read_pickle('e3.pkl'); l=np.diff(np.log(p)); qq=np.log1p(AS['QQQ'][A+1:Z+1]); s_=np.log1p(spr[A+1:Z+1]); av=np.array([np.log1p(np.nanmean(np.where((U&many)[t],r[t+1],np.nan))) for t in range(A,Z)]); XX=np.column_stack([np.ones(Z-A),s_,qq-s_,av-s_]); c,*_=np.linalg.lstsq(XX,l,rcond=None); er=l-XX@c; se=np.sqrt(er.var()*np.linalg.inv(XX.T@XX)[0,0]); print('after market, tech, average stock: %+.1f/yr t %.1f'%(c[0]*25200,c[0]/se),np.round(c[1:],2))
y=(Z-A)/252; e=p/base; dd_=e/np.maximum.accumulate(e)-1; qk=pd.PeriodIndex([c[:7] for c in cal[A:Z+1]],freq='M').asfreq('Q'); s=pd.Series(e,index=qk).groupby(level=0).last(); g=s/s.shift(1).fillna(1)-1; print('%.1f%%/yr, furthest behind SPY %.0f%%, quarters %d of %d, 2021 on %+.1f; QQQ %.1f%%/yr'%((p[-1]**(1/y)-1)*100,dd_.min()*100,(g>0).sum(),len(g),ann(p[d2('2021-01-04')-A:]/p[d2('2021-01-04')-A],(d2('2021-01-04'),Z)),(np.prod(1+AS['QQQ'][A+1:Z+1])**(1/y)-1)*100))
