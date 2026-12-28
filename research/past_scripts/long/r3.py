src=open('r2.py').read().split("print('NEIGHBOURS")[0]; exec(src)
# strongest-12-month pick across rule versions
def picks(es,H,key,K=5):
    o=[]
    for d in es:
        if d+1+H>=D or d<300: continue
        a=lambda k:lx[d]-lx[d-k]; v={'12':a(252),'6':a(126)}[key]*np.where(ok[d]&ok[d-251],1,np.nan); t=np.argsort(-np.nan_to_num(v,nan=-9e9))[:K]; r=np.exp(lx[d+1+H][t]-lx[d+1][t]).mean()-1; o.append((idx[d+1],r,r-(np.exp(lm[d+1+H]-lm[d+1])-1)))
    return o
lx=np.log1p(X.fillna(0)).cumsum().values; ok=X.notna().values
print('BUY THE 12-MONTH LEADERS when it fires: versions of the rule x how many industries'); tot=[]
for drop in(.08,.10,.12):
  for n,days in((4,10),(4,15),(3,10)):
    for H in(126,252):
        es=ev(rule(drop,42,.9,n,days,200),H); 
        for K in(3,5,8): q=picks(es,H,'12',K); tot.append((drop,n,days,H,K,f'{sum(x[1]>0 for x in q)}/{len(q)}',f'{sum(x[2]>0 for x in q)}/{len(q)}',round(np.mean([x[1] for x in q])*100),round(np.mean([x[2] for x in q])*100,1),f"{sum(x[2]>0 for x in q if x[0]>19770101)}/{sum(x[0]>19770101 for x in q)}"))
print(pd.DataFrame(tot,columns='drop n in H K up beat avg extra beat77on'.split()).to_string(index=False))
s=rule(.10,42,.9,4,10,200); q=picks(ev(s,252),252,'12'); print('each time, 12mo leaders, 1 year:',[(int(a),round(b*100),round(c_*100)) for a,b,c_ in q])
# any time: 12-month leaders over a year, for comparison
al=picks(range(300,D-260,21),252,'12'); print('any month: leaders beat market over a year %.0f%%, avg extra %.1f'%(np.mean([x[2]>0 for x in al])*100,np.mean([x[2] for x in al])*100))
for y in((20250101,20250901),):
    for n,days in((4,10),(4,15),(3,15),(3,10)): 
        z=rule(.10,42,.9,n,days,200); w=[int(i) for i in idx[z] if y[0]<i<y[1]]; print('2025 fired',n,days,w[:1])
E2=E.SPY; E2.index=[int(str(d)[:10].replace('-','')) for d in E2.index]
for d0,d1 in((20250513,20251112),(20250513,20260512)): print('SPY',d0,d1,round((E2[d1]/E2[d0]-1)*100,1))
# how long it stays armed
import sys; sys.path.insert(0,'/home/claude/ai-fund-tracker'); from collector import common; import datetime as dt
d=dt.date(2026,12,16); k=0
while k<41:
    d+=dt.timedelta(1); k+=common.is_trading_day(d)
print('armed through',d)
# trades only when armed: from "drop + above 200d but not yet broad" how often does it go on to fire
arm=(rec(off<-.10,42)&(M>ma(M,200))).fillna(False).values; st_=[];nx=0
for i in np.where(arm)[0]:
    if i<nx or i<300: continue
    j=i
    while j<D and arm[j]: j+=1
    st_.append((idx[i],s[i:min(i+42,D)].any())); nx=i+42
print('armed periods',len(st_),'went on to fire',sum(x for _,x in st_)); na=[i for i,(a,b) in enumerate(st_)]
E3=[int(np.where(idx==a)[0][0]) for a,b in st_ if not b]; r_=res(E3,126); print('armed but never fired: 6mo up',int((r_>0).sum()),'/',int((~np.isnan(r_)).sum()),'avg',round(np.nanmean(r_)*100,1))
