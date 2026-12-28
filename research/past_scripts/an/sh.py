src=open('/home/claude/an/bt2.py').read().split("if __name__=='__main__':")[0].replace("S['Look-alikes']=look()",''); exec(src)
liq=((C>=5)&(dv20>=1e7)); print('shortable stocks a day (price $5+, $10M+ traded)',int(liq.sum(axis=1).median()))
def R_(X,mask=None): X=X.where(liq); X=X.where(pd.DataFrame(np.broadcast_to(mask,X.shape),X.index,X.columns)) if mask is not None else X; return X.rank(axis=1,pct=True)
vol20=r1.rolling(21,min_periods=15).std(); mx=r1.rolling(21,min_periods=15).max(); up14=r1.clip(lower=0).rolling(14).mean(); dn14=(-r1.clip(upper=0)).rolling(14).mean(); rsi=100*up14/(up14+dn14); ma50=C.rolling(50,min_periods=50).mean(); hi1=C.rolling(252,min_periods=150).max(); lo1=C.rolling(252,min_periods=150).min(); vs=DV/dv20
m3=C/C.shift(63)-1; m6=C/C.shift(126)-1; m1=C/C.shift(21)-1; no=(own==0).values; one=(own==1).values
U={}
U['Sprinter: jumpy, up most vs category today']=(R_(A1)>=.75)&(R_(vol20)>=.6)
U['Huge week: up most over 5 days (top 5%)']=R_(A5)>=.95
U['Huge week, no manager owns it']=R_(A5,no)>=.95
U['Lottery: biggest one-day jump in a month (top 5%)']=R_(mx)>=.95
U['Jumpiest stocks (top 5%)']=R_(vol20)>=.95
U['Overheated: RSI over 80']=(rsi>80)&liq
U['Big jump on heavy trading (up 10%+, 3x volume)']=(r1>=.10)&(vs>=3)&liq
U['Big drop on heavy trading (down 10%+, 3x volume)']=(r1<=-.10)&(vs>=3)&liq
U['Falling knife: worst 3 months (bottom 5%)']=R_(m3)<=.05
U['Worst 6 months, bottom 10%']=R_(m6)<=.10
U['New 1-year low']=(C<=lo1)&liq&(lo1.notna())
U['MACD cross down above zero']=dn&(m>0)&liq
U['MACD cross down, below 200-day avg']=dn&(C<ma200)&liq
U['Broke below 50-day average today']=(C<ma50)&(C.shift()>=ma50.shift())&liq
U['Weak all round: worst 6mo + below 200-day + no manager']=(R_(m6)<=.2)&(C<ma200)&pd.DataFrame(np.broadcast_to(no,C.shape),C.index,C.columns)
U['Leaders among 5+ manager stocks (opposite of Snap-back)']=rk(A5,o5)>.8
lp=liq.values
def grpL(H):
    z=np.full(n,np.nan)
    for i in range(1,n-H): k=lp[i-1]; z[i]=np.nanmean(tr[i+H][k]/tr[i][k]-1)
    return z
def row(X,H):
    z=run(X,H,start=130,minn=3,cost=0); 
    if len(z)<60: return None
    N=len(z)/H; g=GL[H][z.i.values]; s=-z.r-.001; d=z.s-z.r-.001; dg=g-z.r-.001; h=(130+n)/2; f=lambda x:x.mean()/x.std()*N**.5*1
    return dict(wks=round(N),n=round(z.n.mean()),stocks=z.r.mean()*100,spy=z.s.mean()*100,group=np.nanmean(g)*100,short=s.mean()*100,t_short=f(s),win=(s>0).mean()*100,short_plus_spy=d.mean()*100,t=f(d),yr1=d[z.i<h].mean()*100,yr2=d[z.i>=h].mean()*100,vs_group=dg.mean()*100,t_g=f(dg),worst=s.min()*100)
pd.set_option('display.width',260); pd.set_option('display.max_columns',30)
GL={H:grpL(H) for H in(1,3,5,21)}
for H in(3,5,21): print('HOLD',H); print(pd.DataFrame({k:v for k,X in U.items() if (v:=row(X,H))}).T.round(2).to_string())
# long Snap-back laggards, short the leaders of the same group
a=run(S['Snap-back'],5,start=30,cost=.001) ; b=run(rk(A5,o5)>.8,5,start=30,cost=-.001); q=a.merge(b,on='i',suffixes=('','2')); d=q.r-q.r2; print('LONG laggards SHORT leaders, 5 days',round(d.mean()*100,2),'t',round(d.mean()/d.std()*(len(d)/5)**.5,1),'yr1',round(d[q.i<n/2].mean()*100,2),'yr2',round(d[q.i>=n/2].mean()*100,2),'worst',round(d.min()*100,1),'win',(d>0).mean().round(2),'corr with SPY',round(np.corrcoef(d,q.s)[0,1],2),'snapback corr',round(np.corrcoef(q.r,q.s)[0,1],2))
# single worst squeeze for shorts
i5=np.full(tr.shape,np.nan); i5[:-6]=tr[6:]/tr[1:-5]-1
for k in('Jumpiest stocks (top 5%)','Huge week: up most over 5 days (top 5%)','Falling knife: worst 3 months (bottom 5%)','Lottery: biggest one-day jump in a month (top 5%)'):
    x=i5[U[k].values]; x=x[np.isfinite(x)]; print(k,'rose 30%+ in 5 days',round((x>.3).mean()*100,1),'% fell 30%+',round((x<-.3).mean()*100,1),'% max',round(x.max()*100),'median',round(np.median(x)*100,1))
# market timing
sp=E.SPY; 
for nm,c in(('SPY below 50-day',sp<sp.rolling(50).mean()),('SPY below 200-day',sp<sp.rolling(200).mean())):
    c=c.shift(1).fillna(False); r=sp.pct_change(); print(nm,'days',int(c.sum()),'SPY per day %.3f%% vs other days %.3f%%'%(r[c].mean()*100,r[~c].mean()*100))
pickle.dump(None,open('/tmp/x','wb'))
