src=open('/home/claude/an/bt.py').read().split("S={}")[0]; exec(src)
fr=pd.read_csv('funds.csv').set_index('ticker'); SEC='XLK XLC XLY XLP XLF XLV XLI XLE XLB XLU XLRE'.split()
F=pd.DataFrame(market.total_returns(set(fr.index)|set(SEC)|{'SPY','QQQ','RSP'})).sort_index().reindex(days)
fv=pd.concat([pd.read_csv(f'data/market/etf/{y}.csv') for y in(2024,2025,2026)]); FV=(fv.assign(d=fv.close*fv.volume)).pivot_table(index='date',columns='symbol',values='d',aggfunc='last').reindex(days)
fund=[f for f in fr.index if f in F]; fr1=F[fund].pct_change(fill_method=None); th_=fr.theme.reindex(fund)
cats=[c for c,k in th_.value_counts().items() if k>=3 and c not in('Other',)]
CR=pd.DataFrame({c:fr1[[f for f in fund if th_[f]==c]].mean(axis=1) for c in cats}).fillna(0); CAT=(1+CR).cumprod(); print('categories',cats)
def macd(X): a=X.ewm(span=12,adjust=False).mean()-X.ewm(span=26,adjust=False).mean(); return a/X, (a-a.ewm(span=9,adjust=False).mean())/X
# breadth: share of a category's own stocks
ma50=T.rolling(50,min_periods=40).mean(); hi=T.rolling(63,min_periods=50).max(); ab=(T>ma50).where(ma50.notna()); nh=(T>=hi*.98).where(hi.notna()); r21=T/T.shift(21)-1
def by(X,f='mean'): g=X.T.groupby(th.values); return getattr(g,f)().T.reindex(columns=cats)
B50=by(ab.astype(float)); BH=by(nh.astype(float)); dvj=by(np.log(DV.rolling(5).mean()/DV.rolling(63,min_periods=40).mean()),'median'); med=by(r21,'median')
def sig(X):
    mh,mg=macd(X); r=X.pct_change(fill_method=None)
    return {'1-month gain':X/X.shift(21)-1,'3-month gain':X/X.shift(63)-1,'6-month gain':X/X.shift(126)-1,'3-month gain / swings':(X/X.shift(63)-1)/r.rolling(63).std(),'MACD height':mh,'speeding up (1mo vs 3mo)':(X/X.shift(21)-1)-(X/X.shift(63)-1)/3,'near 1-year high':X/X.rolling(252,min_periods=126).max()-1,'fell most in a month':-(X/X.shift(21)-1)}
SG=sig(CAT); SG.update({'breadth: stocks above 50-day avg':B50,'breadth rising (20 days)':B50-B50.shift(20),'breadth: stocks near 3-month high':BH,'trading heavier than usual':dvj,'many stocks up, not a few (median stock)':med})
SG['trend + breadth']=SG['3-month gain'].rank(axis=1,pct=True)+B50.rank(axis=1,pct=True)
def test(X,sg,H,K,start,cost=.0005):
    x=X.values; s=sg.reindex(columns=X.columns).values; o=[]
    for i in range(start,n-H-1):
        k=np.where(np.isfinite(s[i])&np.isfinite(x[i+1])&np.isfinite(x[i+1+H]))[0]
        if len(k)<8: continue
        f=x[i+1+H]/x[i+1]-1; p=k[np.argsort(-s[i][k],kind='stable')[:K]]; o.append((i,f[p].mean()-cost,f[k].mean(),spy[i+1+H]/spy[i+1]-1,qqq[i+1+H]/qqq[i+1]-1,pd.Series(s[i][k]).rank().corr(pd.Series(f[k]).rank())))
    z=pd.DataFrame(o,columns='i r a s q ic'.split()); d=z.r-z.a; e=z.r-z.s; N=len(z)/H; h=(z.i.min()+z.i.max())/2
    return dict(windows=round(N),picks=z.r.mean()*100,avg=z.a.mean()*100,spy=z.s.mean()*100,edge_avg=d.mean()*100,t=d.mean()/d.std()*N**.5,yr1=d[z.i<h].mean()*100,yr2=d[z.i>=h].mean()*100,edge_spy=e.mean()*100,t_spy=e.mean()/e.std()*N**.5,beat_spy=(e>0).mean()*100,ic=z.ic.mean())
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
if __name__=='__main__':
    for H in(5,21,63): print('CATEGORIES top 3 of',len(cats),'hold',H); print(pd.DataFrame({k:test(CAT,v,H,3,130) for k,v in SG.items()}).T.round(2).to_string())
    X=F[SEC]; 
    for H in(5,21,63): print('11 MARKET SECTORS top 3, hold',H); print(pd.DataFrame({k:test(X,v,H,3,130) for k,v in sig(X).items()}).T.round(2).to_string())
    # his examples: when did each big trend get flagged and what followed
    rk=SG['3-month gain'].rank(axis=1,ascending=False); br=B50
    for c in cats:
        on=False; ev=[]
        for i in range(70,n-1):
            now=rk[c].iloc[i]<=3
            if now and not on: st_=i
            if on and not now: ev.append((st_,i)); 
            on=now
        if on: ev.append((st_,n-1))
        ev=[(a,b) for a,b in ev if b-a>=15]
        for a,b in ev: print(c,days[a],'to',days[b],'after flag %.0f%% SPY %.0f%%'%((CAT[c].iloc[b]/CAT[c].iloc[min(a+1,n-1)]-1)*100,(spy[b]/spy[min(a+1,n-1)]-1)*100),'already up 3mo %.0f%%'%(SG['3-month gain'][c].iloc[a]*100))
    last=pd.DataFrame({'3mo':SG['3-month gain'].iloc[-1]*100,'1mo':SG['1-month gain'].iloc[-1]*100,'breadth':B50.iloc[-1]*100,'breadth 20d chg':(B50.iloc[-1]-B50.iloc[-21])*100}).round(0).sort_values('3mo',ascending=False); print(last.to_string()); print('SPY 3mo',round((spy[-1]/spy[-64]-1)*100,1),'1mo',round((spy[-1]/spy[-22]-1)*100,1))
