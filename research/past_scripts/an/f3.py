from f1 import *
# category-neutral + variations, whole available period
pr=P.values; dates=list(C.index); spy=C.SPY.values; qqq=C.QQQ.values; rng=np.random.default_rng(1)
def port(X,K=10,H=5,cost=.001,neutral=False,start=126,end=None,cap=None):
    S=X.copy(); 
    if neutral: S=S-S.T.groupby(th).transform('mean').T; S=S.loc[:,th.groupby(th).transform('count')>=4]
    cols=[funds.index(c) for c in S.columns]; S=S.values; q=pr[:,cols]; tv=th.iloc[cols].values; wk=[];tot=[]
    for off in range(H):
        v=sv=qv=av=1.0;prev=set()
        for t in range(start+off,(end or len(dates))-H-1,H):
            g=np.where(np.isfinite(S[t])&np.isfinite(q[t+1])&np.isfinite(q[t+1+H]))[0]; 
            if len(g)<30: continue
            o=g[np.argsort(-S[t][g])]
            if cap:
                pk=[];cn={}
                for k in o:
                    if cn.get(tv[k],0)<cap: pk.append(k); cn[tv[k]]=cn.get(tv[k],0)+1
                    if len(pk)==K: break
            else: pk=list(o[:K])
            x=q[t+1+H,pk]/q[t+1,pk]-1; f=q[t+1+H,g]/q[t+1,g]-1; cm=pd.Series(f).groupby(tv[g]).mean(); catx=np.mean([a-cm[tv[k]] for a,k in zip(x,pk)]); x=x.mean()-cost*len(set(pk)-prev)/K; prev=set(pk); a=spy[t+1+H]/spy[t+1]-1;b=qqq[t+1+H]/qqq[t+1]-1; v*=1+x;sv*=1+a;qv*=1+b;av*=1+f.mean(); wk.append((x,a,b,f.mean(),catx,t))
        tot.append((v,sv,qv,av))
    w=np.array(wk);T=(np.array(tot).mean(0)-1)*100; d=w[:,0]-w[:,3]; m=np.median(w[:,5]); e_=(len(w)/H)**.5
    return dict(total=T[0],SPY=T[1],QQQ=T[2],all_funds=T[3],beat_both=((w[:,0]>w[:,1])&(w[:,0]>w[:,2])).mean()*100,vs_all_wk=d.mean()*100,t=d.mean()/d.std()*e_,vs_own_category=w[:,4].mean()*100,t_cat=w[:,4].mean()/w[:,4].std()*e_,yr1=d[w[:,5]<m].mean()*100,yr2=d[w[:,5]>=m].mean()*100)
rk=lambda n:F[n].rank(axis=1,pct=True)
vote=(rk('daytime 21d')+rk('MACD line')+rk('gain 63d')+rk('RSI'))
Z={'daytime strength':F['daytime 21d'],'MACD line height':F['MACD line'],'3-month gain':F['gain 63d'],'overnight strength':F['overnight 21d'],'closes near day high (5d)':F['close in range 5d'],'vote of 4 (daytime, MACD, 3mo, RSI)':vote,'daytime minus overnight':F['daytime 21d']-F['overnight 21d'],'smooth climbers':F['smoothness 63d']*np.sign(F['gain 63d']),'3mo gain / swing size':F['gain 63d']/F['swing size']}
R1={}
for n,X in Z.items(): R1[n]=port(X); R1[n+' | within category only']=port(X,neutral=True); R1[n+' | max 2 per category']=port(X,cap=2)
print(pd.DataFrame(R1).T.round(2).to_string()); print('from',dates[126])
# hold length for best
for H in(1,3,5,10,21): z=port(F['daytime 21d'],H=H); y=port(vote,H=H); print('hold',H,'daytime total %.0f vs-all/wk-equivalent %.2f | vote %.0f'%(z['total'],z['vs_all_wk']*5/H,y['total']),'SPY %.0f'%z['SPY'])
now=vote.iloc[-1].sort_values(ascending=False).head(12); print('vote now',[(k,th[k]) for k in now.index]); now=F['daytime 21d'].iloc[-1].sort_values(ascending=False).head(10); print('daytime now',[(k,th[k],round(v*100)) for k,v in now.items()])
# 20-year NAV
s=pd.read_csv(R+'data/fund_stats.csv'); s=s[s.fund.map(fr.company).isin(['State Street','VanEck'])]; s['nav']=pd.to_numeric(s.nav,errors='coerce'); N=s[s.nav>0].pivot_table(index='as_of',columns='fund',values='nav',aggfunc='last').sort_index(); N=N[N['XLK'].notna()]; g=N.pct_change(fill_method=None); g=g.where(g.abs()<.3); NN=(1+g.fillna(0)).cumprod().where(N.notna()); J=ind(NN)
L={'3-month gain':NN/NN.shift(63)-1,'6-month gain':NN/NN.shift(126)-1,'MACD line height':J['m'],'RSI':J['rsi'],'from 1y high':NN/J['hi']-1,'3mo gain / swing size':(NN/NN.shift(63)-1)/g.rolling(21).std()}; L['vote']=sum(L[k].rank(axis=1,pct=True) for k in('3-month gain','MACD line height','RSI'))
for n,X in L.items():
    for H in(5,21):
        o=[]
        for t in range(1500,len(NN)-H-1,H):
            q=NN.values; k=np.where(np.isfinite(X.values[t])&np.isfinite(q[t+1])&np.isfinite(q[t+1+H]))[0]
            if len(k)<8: continue
            pk=k[np.argsort(-X.values[t][k])][:4]; f=q[t+1+H]/q[t+1]-1; o.append((f[pk].mean(),f[k].mean(),f[list(NN.columns).index('XLK')],t))
        o=np.array(o); d=o[:,0]-o[:,1]; h_=len(d)//2; yrs=len(o)*H/252; print('20y %-22s H%2d yearly: picks %.1f%% all %.1f%% XLK %.1f%% | edge t %.1f, halves %.2f %.2f'%(n,H,*[(np.prod(1+o[:,c])**(1/yrs)-1)*100 for c in(0,1,2)],d.mean()/d.std()*len(d)**.5,d[:h_].mean()*100,d[h_:].mean()*100))
