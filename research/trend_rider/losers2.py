exec(open('losers.py').read().split("if __name__=='__main__'")[0])
d=pd.read_pickle(B+'stays10.pkl'); g=pickle.load(open('/tmp/lab_wide.pkl','rb'))['cik']; ck={}
for i,u in enumerate(use): ck.setdefault(str(g[u]).lstrip('0'),[]).append(i)
q=pd.read_csv('../../data/outside/results_dates.csv.xz',dtype=str); print(q.columns.tolist()); pc=[c for c in q if c in('public','at','filed','announced')][0]; q['c']=q.cik.str.lstrip('0'); q=q[q.c.isin(ck)]; p=pd.to_datetime(q[pc].str[:19],errors='coerce'); q=q[p.notna()]; p=p[p.notna()]; r=np.searchsorted(DATES,p.dt.strftime('%Y-%m-%d').values)+((p.dt.hour*60+p.dt.minute)>=930).values.astype(int)   # after 3:30pm the next day reacts
RP=np.zeros(L.shape,bool)
for c,t in zip(q.c,r):
    if t<N:
        for j in ck[c]: RP[t,j]=True
RP2=RP.copy(); RP2[1:]|=RP[:-1]    # prices are not fresh every day: the day after counts too
s0=day('2017-03-01'); z=d[(d.a>=s0)&(d.e<=day('2026-12-01'))]; bad=[];worst=[]
for x in z.itertuples():
    l=np.log1p(R[x.a+1:x.e+1,x.j]); 
    if len(l): k=int(l.argmin()); worst.append((x.rel,x.worst_day,bool(RP2[x.a+1+k,x.j]),x.how))
w=pd.DataFrame(worst,columns=['rel','wd','rep','how']); print('worst day was a report day: big losers',w[w.rel<=-25].rep.mean().round(2),'one-bad-day losers',w[(w.rel<=-25)&(w.how=='one bad day')].rep.mean().round(2),'all stays',w.rep.mean().round(2),'share of days that are report days',RP2[s0:][:,TEC].mean().round(3))
# money made on report days and on other days, against SPY, held days only
H=np.zeros(L.shape,np.float32)
for x in d.itertuples(): H[x.a+1:x.e+1,x.j]+=1/70
X=(np.log1p(R)-np.log1p(SPY)[:,None])*100
for nm,a,b in(('2017-21',s0,day('2022-01-01')),('2022-26',day('2022-01-01'),N)):
    h,y,m=H[a:b],X[a:b],RP2[a:b]; print(nm,'per held stock and day: report days %+.2f (n %.0f) other %+.3f'%((h*y)[m].sum()/h[m].sum(),h[m].sum()*10,(h*y)[~m].sum()/h[~m].sum()),'| total points: report',round((h*y)[m].sum()),'other',round((h*y)[~m].sum()),'| report days down 15%+:',round(h[m&(y<-15)].sum()*10,1),'up 15%+:',round(h[m&(y>15)].sum()*10,1))
# after a bad day while held: next 21, 63 days against SPY and against the other held stocks
def after(mask,name):
    for nm,a,b in(('2012-18',a0,day('2019-01-01')),('2019-26',day('2019-01-01'),N-64)):
        o=[]
        for off in range(0,21,3):
            for x in d[d.off==off].itertuples():
                for t in np.where(mask(x))[0]+x.a+1: 
                    if a<=t<b: o.append((x.sym,t,*[(np.exp(L[t+k,x.j]-L[t,x.j]-S[t+k]+S[t])-1)*100 for k in(5,21,63)])); break
        o=pd.DataFrame(o,columns=['s','t','d5','d21','d63']).drop_duplicates(['s','t']); print(f"{name:42} {nm} n {len(o):4} | next 5 {o.d5.mean():+.1f} 21 {o.d21.mean():+.1f} 63 {o.d63.mean():+.1f} median63 {o.d63.median():+.1f} ahead {np.mean(o.d63>0):.2f}")
after(lambda x:np.arange(x.e-x.a)%21==10,'any held stock (10 days in)')
for c in(10,15,20): after(lambda x:R[x.a+1:x.e+1,x.j]<=-c/100,f'first day down {c}%+')
after(lambda x:R[x.a+1:x.e+1,x.j]>=.15,'first day up 15%+')
for c in(15,20,30,40): after(lambda x:(np.exp(L[x.a+1:x.e+1,x.j]-np.maximum.accumulate(L[x.a:x.e+1,x.j])[1:])-1)<=-c/100,f'{c}% below its high since bought')
after(lambda x:L[x.a+1:x.e+1,x.j]<AV[x.a+1:x.e+1,x.j],'falls under its 200-day line')
# age of the climb, finer
print('\nAGE: days above the 200-day line at buying'); d['ageb']=pd.cut(d.days_above_200,[0,21,63,126,252,2000]); d['late']=d.buy>='2019'; print(d.groupby(['ageb','late']).rel.agg(['count','mean','median',lambda x:(x<=-25).mean()*100,lambda x:(x>=25).mean()*100]).round(1).to_string())
d['c3']=pd.cut(d.climb_3y,[-1000,0,50,100,150,1000]); print(d.groupby(['c3','late']).rel.agg(['count','mean','median',lambda x:(x<=-25).mean()*100,lambda x:(x>=25).mean()*100]).round(1).to_string())
print('second time within a year',d.groupby(['again','late']).rel.agg(['count','mean','median']).round(1).to_string())
yr=RP[s0:].sum(0)/((N-s0)/252); z_=[x for x in z.itertuples() if yr[x.j]>=2.5]; o=[]
for x in z_:
    l=np.log1p(R[x.a+1:x.e+1,x.j])
    if len(l): o.append((x.rel,x.how,bool(RP2[x.a+1+int(l.argmin()),x.j])))
o=pd.DataFrame(o,columns=['rel','how','rep']); print('\nONLY stocks whose report days we know: n',len(o),'one-bad-day losers on a report day',o[(o.rel<=-25)&(o.how=='one bad day')].rep.agg(['mean','count']).round(2).tolist(),'all stays',o.rep.mean().round(2))
