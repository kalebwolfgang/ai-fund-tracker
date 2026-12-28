from load import *
import warnings; warnings.filterwarnings('ignore')
def ind(p):
    e=lambda s,n:s.ewm(span=n,adjust=False,min_periods=n).mean()
    m=e(p,12)-e(p,26); s=m.ewm(span=9,adjust=False).mean(); s=s.where(m.notna()); h=m-s
    up=(h>0)&(h.shift(1)<=0)&m.shift(8).notna(); dn=(h<0)&(h.shift(1)>=0)&m.shift(8).notna()
    d=p.diff(); g=d.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean(); l=(-d.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean(); rsi=100-100/(1+g/l)
    ma20=p.rolling(20).mean(); sd=p.rolling(20).std()
    return dict(m=m/p,h=h/p,up=up,dn=dn,rsi=rsi,ma50=p.rolling(50).mean(),ma200=p.rolling(200).mean(),low=ma20-2*sd,hi=p.rolling(252,min_periods=120).max(),lo=p.rolling(252,min_periods=120).min(),ma20=ma20)
def test(P,sigs,bench,holds=(5,10,21,42),start=None,label=''):
    r={}
    for H in holds:
        f=P.shift(-H-1)/P.shift(-1)-1; b=(bench.shift(-H-1)/bench.shift(-1)-1); allm=f.mean(axis=1); base=0
        for n,m in sigs.items():
            m=m&f.notna(); 
            if start is not None: m=m[m.index>=start].reindex(f.index,fill_value=False)
            x=f.where(m).stack().dropna(); 
            if len(x)<15 or x.index.get_level_values(0).nunique()<8: continue
            dts=x.index.get_level_values(0); ex=x.values-allm.reindex(dts).values; bx=x.values-b.reindex(dts).values
            wk=pd.Series(ex,index=pd.to_datetime(dts)).groupby(pd.Grouper(freq='ME')).mean().dropna(); t=wk.mean()/wk.std()*len(wk)**.5
            r.setdefault(n,{})[f'{H}d']='%+.1f (peers %+.1f, idx %+.1f) win%.0f t%.1f'%(x.mean()*100,ex.mean()*100,bx.mean()*100,(x>0).mean()*100,t); r[n]['n']=len(x); 
    print(label); print(pd.DataFrame(r).T.to_string())
if __name__=='__main__':
    P=C[funds]; I=ind(P)
    S={'MACD cross up BELOW zero':I['up']&(I['m']<0),'MACD cross up ABOVE zero':I['up']&(I['m']>=0),'cross up, DEEP below zero (<-2%)':I['up']&(I['m']<-.02),'MACD cross DOWN above zero':I['dn']&(I['m']>0),'MACD cross DOWN below zero':I['dn']&(I['m']<=0),'any day':P.notna()&I['m'].notna()}
    S.update({'below-zero cross + above 200d avg':S['MACD cross up BELOW zero']&(P>I['ma200']),'below-zero cross + under 200d avg':S['MACD cross up BELOW zero']&(P<I['ma200']),'below-zero cross + RSI<45':S['MACD cross up BELOW zero']&(I['rsi']<45),'below-zero cross + RSI 50+':S['MACD cross up BELOW zero']&(I['rsi']>=50),'RSI crosses back over 30':(I['rsi']>30)&(I['rsi'].shift(1)<=30),'closes under lower Bollinger band':(P<I['low'])&(P.shift(1)>=I['low'].shift(1)),'new 1-year high':(P>=I['hi'])&(P.shift(1)<I['hi'].shift(1)),'50d crosses over 200d':(I['ma50']>I['ma200'])&(I['ma50'].shift(1)<=I['ma200'].shift(1))})
    vx=C['^VIX'].ffill(); hot=vx>vx.rolling(20).mean(); S['below-zero cross + VIX above avg']=S['MACD cross up BELOW zero'].mul(hot,axis=0).astype(bool); S['below-zero cross + VIX below avg']=S['MACD cross up BELOW zero'].mul(~hot,axis=0).astype(bool)
    vr=V[funds]/V[funds].rolling(20).mean(); S['below-zero cross + volume 1.5x']=S['MACD cross up BELOW zero']&(vr>1.5)
    test(P,S,C['SPY'],label='2 YEARS, 159 funds')
    # trade: buy at below-zero cross, sell at next cross down
    def rt(sig,exit_):
        o=[]
        for f in funds:
            p=P[f].values; a=sig[f].values; z=exit_[f].values; i=0
            while i<len(p)-2:
                if a[i] and p[i+1]==p[i+1]:
                    b=i+1; k=next((j for j in range(b,len(p)-1) if z[j]),None)
                    if k is None: break
                    o.append((p[k+1]/p[b]-1,C['SPY'].iloc[k+1]/C['SPY'].iloc[b]-1,k+1-b)); i=k
                i+=1
        o=np.array(o); w=o[:,0]; print('   n=%d avg %+.2f%% vs SPY %+.2f win %.0f%% avg win %+.1f avg loss %+.1f days %.0f'%(len(o),w.mean()*100,(w-o[:,1]).mean()*100,(w>0).mean()*100,w[w>0].mean()*100,w[w<=0].mean()*100,o[:,2].mean()))
    print('buy below-zero cross, sell when lines cross down'); rt(S['MACD cross up BELOW zero'],I['dn']); print('buy above-zero cross, sell on cross down'); rt(S['MACD cross up ABOVE zero'],I['dn'])
    # long history
    s=pd.read_csv(R+'data/fund_stats.csv'); s=s[s.fund.map(fr.company).isin(['State Street','VanEck'])]; s['nav']=pd.to_numeric(s.nav,errors='coerce'); N=s[s.nav>0].pivot_table(index='as_of',columns='fund',values='nav',aggfunc='last').sort_index(); N=N[N['XLK'].notna()]; r=N.pct_change(fill_method=None); r=r.where(r.abs()<.3); r2=r.copy(); NN=(1+r2.fillna(0)).cumprod().where(N.notna()); J=ind(NN)
    S2={'MACD cross up BELOW zero':J['up']&(J['m']<0),'MACD cross up ABOVE zero':J['up']&(J['m']>=0),'cross up, DEEP below zero (<-2%)':J['up']&(J['m']<-.02),'MACD cross DOWN above zero':J['dn']&(J['m']>0),'below-zero cross + above 200d avg':J['up']&(J['m']<0)&(NN>J['ma200']),'below-zero cross + under 200d avg':J['up']&(J['m']<0)&(NN<J['ma200']),'below-zero cross + RSI<45':J['up']&(J['m']<0)&(J['rsi']<45),'RSI crosses back over 30':(J['rsi']>30)&(J['rsi'].shift(1)<=30),'closes under lower Bollinger band':(NN<J['low'])&(NN.shift(1)>=J['low'].shift(1)),'new 1-year high':(NN>=J['hi'])&(NN.shift(1)<J['hi'].shift(1)),'any day':NN.notna()&J['m'].notna()}
    test(NN,S2,NN['XLK'],label='2006 to 2026, 23 State Street and VanEck funds (idx = XLK)'); test(NN,{k:S2[k] for k in list(S2)[:3]+['any day']},NN['XLK'],start='2016',label='since 2016')
    # now
    now=pd.DataFrame({'macd%':I['m'].iloc[-1]*100,'hist%':I['h'].iloc[-1]*100,'rsi':I['rsi'].iloc[-1],'vs200':(P.iloc[-1]/I['ma200'].iloc[-1]-1)*100,'from1yhigh':(P.iloc[-1]/I['hi'].iloc[-1]-1)*100,'m3':(P.iloc[-1]/P.iloc[-64]-1)*100,'m1':(P.iloc[-1]/P.iloc[-22]-1)*100}); lu={f:(I['up'][f][I['up'][f]].index[-1] if I['up'][f].any() else None) for f in funds}; now['last_up']=pd.Series(lu); now['up_below0']=[bool(lu[f] and I['m'][f][lu[f]]<0) for f in funds]; now['theme']=fr.theme
    print(P.index[-1]); print(now.loc[['CIBR','LYTE','CCML','LUMA','SMH','SOXX','CHAT','IGV','BUG','XTL']].round(1).to_string()); rec=now[(now.last_up>='2026-12-10')&now.up_below0]; print('below-zero cross since Dec 10:',len(rec),rec.groupby('theme').size().sort_values().to_dict())
