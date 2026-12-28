import numpy as np,pandas as pd,pickle
D='/home/claude/a91quaini/sparseportfolioselection/data-raw/managed_portfolios_daily/'
X=pd.read_csv(D+'49_Industry_Portfolios_Daily.csv',skipinitialspace=True); X=X.set_index('DATE'); X.columns=[c.strip() for c in X]; X=X.apply(pd.to_numeric,errors='coerce'); X=X.where(X>-99)/100
f=pd.read_csv(D+'F-F_Research_Data_5_Factors_2x3_daily.csv',skipinitialspace=True).set_index('DATE'); m=((f['Mkt-RF']+f['RF'])/100).reindex(X.index); ew=X.mean(axis=1); m=m.where(m.notna(),ew)
print(X.shape,X.index[0],X.index[-1],'market yearly',(np.prod(1+m[m.index>19630700])**(252/(m.index>19630700).sum())-1)*100)
def feats(X,m):
    """bool conditions + exit lines, from daily returns only; nothing looks ahead"""
    lx=np.log1p(X); lm=np.log1p(m); e=lx.sub(lm,axis=0); ok=X.notna()
    R=np.exp(e.fillna(0).cumsum()).where(ok); P=np.exp(lx.fillna(0).cumsum()).where(ok); M=np.exp(lm.cumsum()); sm=lambda Z,k:Z.rolling(k,min_periods=k).mean(); A=lambda k:np.log(R/R.shift(k)); sd=e.rolling(126,min_periods=100).std()
    S50,S100,S200=sm(R,50),sm(R,100),sm(R,200); ema=lambda Z,k:Z.ewm(span=k,adjust=False,min_periods=k).mean(); sl=ema(R,60)-ema(R,130)
    c={}
    c['ahead: line>50d']=R>S50; c['ahead: line>100d']=R>S100; c['ahead: line>200d']=R>S200; c['ahead 5+ in 3mo']=A(63)>.05; c['ahead 10+ in 3mo']=A(63)>.10; c['ahead 10+ in 6mo']=A(126)>.10; c['ahead 15+ in 6mo']=A(126)>.15; c['ahead 15+ in 12mo']=A(252)>.15
    z6=A(126)/(sd*126**.5); c['ahead 6mo, 1 swing']=z6>1; c['ahead 6mo, 1.5 swings']=z6>1.5; z12=A(252)/(e.rolling(252,min_periods=200).std()*252**.5); c['ahead 12mo, 1 swing']=z12>1
    hi=lambda k:(R>=R.rolling(k,min_periods=k).max()).rolling(5).max()>0
    c['line at 6mo high']=hi(126); c['line at 12mo high']=hi(252); c['line at 3yr high']=hi(756); c['slow MACD of line>0']=sl>0; c['top 10 in 6mo']=A(126).rank(axis=1,ascending=False)<=10; c['top 10 in 12mo']=A(252).rank(axis=1,ascending=False)<=10; c['top 10 in 1mo']=A(21).rank(axis=1,ascending=False)<=10
    nt=len(c)
    w=(e>0).where(ok).astype(float); c['steady: wins 52%+ of days']=sm(w,126)>.52; c['steady: wins 54%+ of days']=sm(w,126)>.54
    dn=pd.Series(m<0,X.index); ed=e.where(dn,0.).where(ok); eu=e.where(~dn,0.).where(ok); D_=ed.rolling(126,min_periods=126).sum(); U_=eu.rolling(126,min_periods=126).sum()
    c['tough: ahead on down days']=D_>0; c['ahead on up days']=U_>0; c['ahead on both']=(D_>0)&(U_>0); c['tougher on down than up']=D_>U_
    vm=lm.rolling(63).var(); cv=lambda k:lx.rolling(k,min_periods=k).corr(lm); k63=cv(63); c['breaking away from market']=k63<k63.rolling(504,min_periods=252).mean()-.10; c['loner: low tie to market']=k63.rank(axis=1,pct=True)<.4; c['tied to market']=k63.rank(axis=1,pct=True)>.6
    s21=e.rolling(21).std(); c['calm: swings shrinking']=s21<.9*sd; c['waking up: swings growing']=s21>1.2*sd
    jz=(e/sd.shift(1)); c['jolt: a 3.5x up day in 3mo']=jz.rolling(63).max()>3.5; c['no jolt']=jz.rolling(63).max()<3; big=e.rolling(63).max(); c['gain survives losing best day']=(A(63)-big)>.03
    old=np.log(R.shift(63)/R.shift(63+756)); c['comeback: lagged for 3yrs before']=old<-.10; c['already led for 3yrs']=old>.10; o1=np.log(R.shift(126)/R.shift(126+252)); c['lagged the year before']=o1<0
    c['speeding up']=A(21)*3>A(63); c['cooling off this month']=A(21)<A(63)/3; c['dip this week']=A(5)<-.01; c['pop this week']=A(5)>.01; c['not stretched (<15% over line)']=R<1.15*S200; c['near its high (<4%)']=R>.96*R.rolling(252,min_periods=126).max()
    ab=(R>S100); age=ab.astype(int).apply(lambda s:s.groupby((s==0).cumsum()).cumsum()); c['young trend (<40 days)']=age<40; c['older trend (40+ days)']=age>=40
    c['price itself >200d']=P>sm(P,200); mk=pd.DataFrame(np.repeat((M>sm(M,200)).values[:,None],X.shape[1],1),X.index,X.columns); c['market >200d']=mk; c['market <200d']=~mk
    dis=A(63).std(axis=1); dd=dis>dis.rolling(1260,min_periods=500).median(); c['industries spread apart']=pd.DataFrame(np.repeat(dd.values[:,None],X.shape[1],1),X.index,X.columns)
    # friends: five most tied industries over the past two years, refreshed every quarter
    a3=A(63).values; a1=A(21).values; ev=e.values; F3=np.full(a3.shape,np.nan); F1=F3.copy(); N=len(X); g=None
    for i in range(504,N):
        if (i-504)%63==0:
            Z=ev[i-504:i]; q=np.isfinite(Z).mean(0)>.95; C=np.full((Z.shape[1],)*2,-9.); j=np.where(q)[0]; C[np.ix_(j,j)]=np.corrcoef(np.nan_to_num(Z[:,j]).T); np.fill_diagonal(C,-9); g=np.argsort(-C,axis=1)[:,:5]
        F3[i]=np.nanmean(a3[i][g],axis=1); F1[i]=np.nanmean(a1[i][g],axis=1)
    F3=pd.DataFrame(F3,X.index,X.columns); F1=pd.DataFrame(F1,X.index,X.columns); c['friends running too']=F3>.03; c['friends asleep']=F3<.01; c['ahead of its friends']=A(63)>F3+.05; c['friends just woke up']=(F1>.02)
    # same month in the past 5 years
    ym=pd.Series(X.index//100,X.index); mo=e.groupby(ym.values).sum(min_count=10); sea=sum(mo.shift(12*k-1) for k in range(1,6))/5; sea.index=mo.index; c['its season (5yr)']=pd.DataFrame(sea.reindex(ym.values).values>.005,X.index,X.columns)
    be=lx.rolling(252,min_periods=200).cov(lm).div(lm.rolling(252,min_periods=200).var(),axis=0).shift(1); rs=lx.sub(be.mul(lm,axis=0)).where(be.notna()); rsd=rs.rolling(126,min_periods=100).std()
    q6=rs.rolling(126,min_periods=126).sum()/(rsd*126**.5); q12=rs.rolling(252,min_periods=252).sum()/(rs.rolling(252,min_periods=200).std()*252**.5); Q=np.exp(rs.fillna(0).cumsum()).where(be.notna())
    c['risk-adjusted lead 6mo']=q6>1; c['risk-adjusted lead 12mo']=q12>1; c['risk-adjusted line>200d']=Q>sm(Q,200); c['bouncy (risk above market)']=be>1.1; c['steady type (risk below market)']=be<.9
    c['offense: ahead on up days, behind on down']=(U_>0)&(D_<=0); c['wins more on up days than it gives back']=(U_>0)&(U_>-1.5*D_); bu=pd.Series(m>m.rolling(252).std(),X.index); bd=pd.Series(m<-m.rolling(252).std(),X.index); BU=e.where(bu,0.).where(ok).rolling(126,min_periods=126).sum(); BD=e.where(bd,0.).where(ok).rolling(126,min_periods=126).sum(); c['jumps ahead on big market up days']=BU>.01; c['holds on big market down days']=BD>0
    qd=e.where((m.abs()<m.rolling(252).std()/3),0.).where(ok).rolling(126,min_periods=126).sum(); c['climbs on quiet market days']=qd>.02
    bc=lambda b:pd.DataFrame(np.repeat(np.asarray(b)[:,None],X.shape[1],1),X.index,X.columns); off=M/M.rolling(252,min_periods=126).max()-1; blo=M<sm(M,200)
    c['market 5%+ off its high']=bc(off<-.05); c['market 10%+ off its high']=bc(off<-.10); c['market fell over 3mo']=bc(M<M.shift(63)); c['market just recovered (<3mo)']=bc((~blo)&(blo.rolling(63).max()>0)); c['slump now or in past 3mo']=bc(blo.rolling(63).max()>0)
    for k in c: c[k]=(c[k]&ok).fillna(False).astype(bool)
    x={'risk-adjusted lead gone (12mo)':q12<0,'risk-adjusted line<200d':Q<sm(Q,200),'line<50d':R<S50,'line<100d':R<S100,'line<200d':R<S200,'slow MACD<0':sl<0,'6mo lead gone':A(126)<0,'12mo lead gone':A(252)<0,'left top 20 in 6mo':A(126).rank(axis=1,ascending=False)>20}
    return c,nt,x,R,P,z6
if __name__=='__main__':
    c,nt,x,R,P,z6=feats(X,m); pickle.dump((X,m,c,nt,x,R,P,z6),open('A.pkl','wb')); print(len(c),'conditions',nt,'trend; on share since 1963'); s=X.index>19630701; print({k:round(float(v[s].values.mean()),2) for k,v in c.items()})
