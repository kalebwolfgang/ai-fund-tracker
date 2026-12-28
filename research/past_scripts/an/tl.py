src=open('/home/claude/an/sec.py').read().split("if __name__")[0]; exec(src)
ALL=F; Y=[d for d in days if d<'2026-01-01'][-1]
for f in('CIBR','HACK','BUG','SMH','DRAM','SPY','QQQ','XLK','LYTE'): 
    x=F[f].dropna(); print(f,'2026 so far %.0f%%'%((x.iloc[-1]/x[x.index<='2025-12-31'].iloc[-1]-1)*100 if x.index[0]<'2026' else np.nan), 'from',x.index[0])
c=F.CIBR; print('CIBR months 2026', (c.groupby([d[:7] for d in c.index]).last().pct_change()*100).round(1).tail(13).to_dict()); print('CIBR low 2026',c[c.index>'2026'].idxmin(),'high',c[c.index>'2026'].idxmax())
def sma(X,k): return X.rolling(k,min_periods=k).mean()
def rules(X,B):
    """rule -> True where we want to own it at the next close"""
    R=X.div(B,axis=0); m=lambda Z:(Z.ewm(span=12,adjust=False).mean()-Z.ewm(span=26,adjust=False).mean()); mac=lambda Z:m(Z)>m(Z).ewm(span=9,adjust=False).mean(); wk=lambda Z:(Z.ewm(span=60,adjust=False).mean()-Z.ewm(span=130,adjust=False).mean())
    def hold(on,off):
        a,b=on.values,off.values; o=np.zeros(a.shape,bool); s=np.zeros(a.shape[1],bool)
        for i in range(len(a)): s=(s|a[i])&~b[i]; o[i]=s
        return pd.DataFrame(o,X.index,X.columns)
    ex=lambda k:X/X.shift(k)-1; bx=lambda k:(B/B.shift(k)-1); ah=lambda k:ex(k).sub(bx(k),axis=0); S50,S100,S200,S20=[sma(X,k) for k in(50,100,200,20)]; R50,R100=sma(R,50),sma(R,100)
    return {'Price above 50-day average':X>S50,'Price above 100-day average':X>S100,'Price above 200-day average':X>S200,'20-day above 50-day':S20>S50,'50-day above 200-day (golden cross)':S50>S200,
     'MACD (daily)':mac(X),'MACD (weekly speed)':wk(X)>wk(X).ewm(span=45,adjust=False).mean(),'MACD weekly above zero':wk(X)>0,
     'Beating SPY: ratio above its 50-day':R>R50,'Beating SPY: ratio above its 100-day':R>R100,'MACD of the SPY ratio':mac(R),
     'New 3-month high, out below 50-day':hold(X>=X.rolling(63,min_periods=63).max(),X<S50),'New 6-month high, out below 100-day':hold(X>=X.rolling(126,min_periods=126).max(),X<S100),
     'Ratio at 3-month high, out below its 50-day':hold(R>=R.rolling(63,min_periods=63).max(),R<R50),'Ratio at 6-month high, out below its 100-day':hold(R>=R.rolling(126,min_periods=126).max(),R<R100),
     '10 points ahead of SPY in 3 months, out below 50-day':hold((ah(63)>.10)&(X>S50),X<S50),'10 points ahead in 3 months, out when ratio breaks 50-day':hold((ah(63)>.10)&(R>R50),R<R50),'10 points ahead in 3 months, out when ratio breaks 100-day':hold((ah(63)>.10)&(R>R100),R<R100),
     '15 points ahead in 3 months, out below 50-day':hold((ah(63)>.15)&(X>S50),X<S50),'5 points ahead in 1 month, out below 50-day':hold((ah(21)>.05)&(X>S50),X<S50),
     'All three: price>50>100-day and beating SPY':(X>S50)&(S50>S100)&(R>R50)}
def port(on,X,B,start,cap=5,cost=.001,rank=None):
    """each day: money split over flagged ones (at most 1/cap each), the rest sits in SPY; trade at the next close"""
    r=X.pct_change(fill_method=None).fillna(0).values; b=B.pct_change().fillna(0).values; o=(on&X.notna()).values; sc=(X/X.shift(63)-1).fillna(-9).values; w=np.zeros(X.shape[1]); v=1.;path=[];turn=0
    want=w
    for i in range(start,len(X)):
        day=w@r[i]+(1-w.sum())*b[i]; v*=1+day; path.append(v)
        k=np.where(o[i])[0]; k=k[np.argsort(-sc[i][k])[:cap]]; new=np.zeros_like(w); new[k]=1/cap
        # keep what is held while still flagged
        held=np.where((w>0)&o[i])[0]; 
        if len(held): k2=list(held)+[j for j in k if j not in held]; k2=k2[:cap]; new=np.zeros_like(w); new[k2]=1/cap
        t=np.abs(new-w).sum(); v*=1-t*cost; turn+=t; w=new
    p=np.array(path); dd=(p/np.maximum.accumulate(p)-1).min(); return p,dd,turn
def trades(on,X,B,start):
    o=[]; a=(on&X.notna()).values; x=X.values; b=B.values
    for j in range(X.shape[1]):
        i=start
        while i<len(X)-1:
            if a[i,j] and np.isfinite(x[i+1,j]) :
                e=next((k for k in range(i+1,len(X)-1) if not a[k,j]),len(X)-2); o.append((X.columns[j],X.index[i+1],X.index[e+1],x[e+1,j]/x[i+1,j]-1,b[e+1]/b[i+1]-1)); i=e+1
            else: i+=1
    return pd.DataFrame(o,columns='c buy sell r s'.split())
if __name__=='__main__':
    for nm,X in(('16 CATEGORIES',CAT),('11 REGULAR SECTORS',F[SEC])):
        B=E.SPY; st=126; h=(st+n)//2; b=(B/B.iloc[st-1]).values[st:]; print(nm,'from',days[st],'SPY total %.0f%%'%((b[-1]-1)*100),'SPY worst drop %.0f%%'%((b/np.maximum.accumulate(b)-1).min()*100)); out={}
        for k,on in rules(X,B).items():
            s_=st if '200' not in k else 200
            p,dd,t=port(on,X,B,s_); bb=(B/B.iloc[s_-1]).values[s_:]; T=trades(on,X,B,s_); hh=max(h-s_,1); q=(p[-1]/p[hh]-1)-(bb[-1]/bb[hh]-1); q1=(p[hh]-1)-(bb[hh]-1); cy=T[T.c.isin(['Cybersecurity'])&(T.sell>'2026-04-15')]
            out[k]=dict(total=(p[-1]-1)*100,vsSPY=(p[-1]-bb[-1])*100,h1=q1*100,h2=q*100,drop=dd*100,trades=len(T),win=(T.r>T.s).mean()*100,edge=(T.r-T.s).mean()*100,turn=t,cyber=(np.prod(1+cy.r)-1)*100 if len(cy) else np.nan,cy_n=len(cy),cy_first=cy.buy.min() if len(cy) else '')
        print(pd.DataFrame(out).T.sort_values('vsSPY',ascending=False).to_string(float_format=lambda v:f'{v:.1f}'))
