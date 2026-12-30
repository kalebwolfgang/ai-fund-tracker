"""ROUND 5: every stay of the trend rider (10 best climbing tech stocks), how it ended and what was known when it was bought."""
import sys
exec(open('r4run.py').read().split("if __name__")[0]); import pandas as pd,warnings; warnings.filterwarnings('ignore')
NUM=np.load('/tmp/lab_wide_numbers.npy',mmap_mode='r'); IT=pickle.load(open('/tmp/lab_wide__table.pkl','rb')); VV=np.load(B+'V.npy',mmap_mode='r')
tb=lambda k,t,j:float(NUM[IT.index(k),t,use[j]]); L=np.cumsum(np.log1p(R),0,dtype=np.float64); S=np.cumsum(np.log1p(SPY)); c=np.cumsum(np.exp(L),0); AV=np.full(L.shape,np.nan); AV[200:]=np.log((c[200:]-c[:-200])/200); UPD=np.zeros(L.shape,np.int32)
for t in range(200,N): UPD[t]=np.where(L[t]>AV[t],UPD[t-1]+1,0)
SD=pd.DataFrame(R).rolling(63).std().values*1587; NW=np.load(B+'nwcum.npy',mmap_mode='r')
KI=lambda z:pickle.load(open('/tmp/lab_wide.pkl','rb'))
def stays(rec,off):
    own={};out=[]
    for t,p in rec:
        for j in list(own):
            if j not in p: out.append((j,own.pop(j),t+1,off))
        for j in p: own.setdefault(j,t+1)
    return out+[(j,a,N-1,off) for j,a in own.items()]
def clues(t,j,ten,js,nbj):     # known at the close of t, the deciding day
    x=lambda k:(L[t,j]-L[t-k,j]-S[t]+S[t-k])*100; q,qa,b,ba,op,opa=[tb(k,t,j) for k in('q_revenue','q_revenue_ago','q_revenue_before','q_revenue_before_ago','q_operating_income','q_operating_income_ago')]; lg=lambda a,b:np.log(a/b)*100 if a>0 and b>0 else np.nan; v=float(VV[t,use[j]]); w=np.log1p(R[t-125:t+1,j]); g=lg(q,qa); rv=tb('revenue',t,j)
    day_=L[t-125:t+1,j]; pk=L[t-251:t+1,j].max(); lo=L[t-251:t+1,j].min()
    return dict(above_200=(L[t,j]-AV[t,j])*100,climb_1m=x(21),climb_3m=x(63),climb_6m=x(126),climb_12m=x(252),climb_3y=x(756) if t>756 else np.nan,days_above_200=UPD[t,j],best_day_share=np.sort(w)[-3:].sum()/max(w.sum(),.05)*100,swings=SD[t,j],size=np.log10(v) if v>0 else np.nan,price_sales=np.log(v/rv) if v>0 and rv>0 else np.nan,sales_growth=g,sales_speed=g-lg(b,ba),price_ahead_of_sales=x(252)-g,profit_margin=op/q*100 if q>0 else np.nan,profit_up=(op/q-opa/qa)*100 if q>0 and qa>0 else np.nan,loses_money=float(op<0) if op==op else np.nan,new_shares=lg(tb('shares',t,j),tb('shares_ago',t,j)),news=np.log1p(NW[t,j]-NW[t-252,j]),news_up=np.log((NW[t,j]-NW[t-63,j]+3)/(NW[t-63,j]-NW[t-315,j]+12)*4) if t>315 else np.nan,neighbors_6m=np.median((L[t,nbj]-L[t-126,nbj]).T)*100-(S[t]-S[t-126])*100,below_high=(pk-L[t,j])*100,ten_hot=np.mean([(L[t,k]-L[t-126,k]-S[t]+S[t-126])*100 for k in ten]),tech_up=np.mean(L[t,js]>AV[t,js])*100,spy_6m=(S[t]-S[t-126])*100)
if __name__=='__main__':
    n_=int(sys.argv[1]) if len(sys.argv)>1 else 10; rows=[]
    for off in range(0,21,3):
        rec=[]; acct(PR,'none',True,n_,off,None,rec=rec); P=dict(rec); ds=[t for t,_ in rec]; ever={}
        for j,a,e,o in stays(rec,off):
            t=a-1; js,_,_,_,nb=PR[t]; i=int(np.where(js==j)[0][0]); nbj=js[nb[i]]; tj=js[TEC[js]]; l=np.log1p(R[a+1:e+1,j]); rel=np.r_[0,(L[a+1:e+1,j]-L[a,j])-(S[a+1:e+1]-S[a])]; nr=np.median(L[e,nbj]-L[a,nbj])-(S[e]-S[a]); k=clues(t,j,P[t],tj,nbj)
            r=rel[-1]; how='one bad day' if len(l) and l.min()<=np.log(.85) and l.min()<=.5*min(r,-1e-9) else 'neighbors fell too' if nr<=.5*r else 'gave back a gain' if rel.max()>=np.log(1.25) else 'never worked'
            rows.append(dict(sym=SYM[j],j=j,a=a,e=e,off=off,buy=DATES[a],sell=DATES[min(e,N-1)],days=e-a,rel=np.expm1(r)*100,best=np.expm1(rel.max())*100,worst_day=np.expm1(l.min())*100 if len(l) else 0,nb=np.expm1(nr)*100,how=how,again=float(j in ever and a-ever[j]<252),**k)); ever[j]=e
    d=pd.DataFrame(rows); d.to_pickle(B+f'stays{n_}.pkl'); d['late']=d.buy>='2019'; Lo,Wi=d.rel<=-25,d.rel>=25
    print('stays',len(d),'(7 start days), distinct about',len(d)//7,'| losers 25+',Lo.sum(),'winners 25+',Wi.sum(),'| mean',d.rel.mean().round(1),'median',d.rel.median().round(1),'| sum of winners',d.rel[Wi].sum().round()/7,'of losers',d.rel[Lo].sum().round()/7,'of the rest',d.rel[~Lo&~Wi].sum().round()/7)
    print('days held: losers',d.days[Lo].median(),'winners',d.days[Wi].median()); print(pd.DataFrame({'losers':d[Lo].how.value_counts(normalize=True),'loss':d[Lo].groupby('how').rel.mean(),'old':d[Lo&~d.late].how.value_counts(normalize=True),'new':d[Lo&d.late].how.value_counts(normalize=True)}).round(2))
    print('losers bought by year',d[Lo].groupby(d.buy.str[:4]).size().div(7).round(1).to_dict()); print('all bought by year',d.groupby(d.buy.str[:4]).size().div(7).round(1).to_dict())
    g=d[Lo].groupby(['sym',d.buy.str[:7]]).rel.agg(['count','mean']).sort_values('mean').head(25); print(g.round(0).T.to_string())
    C=[k for k in d.columns if k in clues(PR and list(PR)[60],int(PR[list(PR)[60]][0][0]),[0],PR[list(PR)[60]][0],PR[list(PR)[60]][0][:5])]+['again']; o=[]
    for k in C:
        r=[k]
        for z in(d[~d.late],d[d.late]):
            q=z[k].rank(pct=True); hi,lw=z[q>2/3],z[q<=1/3]
            if k in('again','loses_money'): hi,lw=z[z[k]==1],z[z[k]==0]
            r+=[hi.rel.mean(),lw.rel.mean(),(hi.rel<=-25).mean()*100,(lw.rel<=-25).mean()*100,(hi.rel>=25).mean()*100,(lw.rel>=25).mean()*100]
        r+=[ '<<' if (r[1]-r[2])*(r[7]-r[8])>0 and min(abs(r[1]-r[2]),abs(r[7]-r[8]))>=3 else '']; o.append(r)
    print(pd.DataFrame(o,columns=['clue','old top','old low','lose top','lose low','win top','win low','NEW top','NEW low','Lose top','Lose low','Win top','Win low','same']).round(1).to_string(index=False))
