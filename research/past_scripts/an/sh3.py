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

q=lambda i:days[i][:4]+'Q'+str((int(days[i][5:7])+2)//3)
def gr(mask,H):
    z=np.full(n,np.nan)
    for i in range(1,n-H): k=lp[i-1]&mask; z[i]=np.nanmean(tr[i+H][k]/tr[i][k]-1)
    return z
hw={'no manager':(R_(A5,no)>=.95,no),'exactly 1 manager':(R_(A5,one)>=.95,one),'2+ managers':(R_(A5,o2)>=.95,o2),'anyone':(R_(A5)>=.95,np.ones(len(sy),bool)),'no manager, top 10%':(R_(A5,no)>=.9,no),'no manager, top 2%':(R_(A5,no)>=.98,no)}
for nm,(X,mk) in hw.items():
    for H in(5,21):
        z=run(X,H,start=30,minn=3,cost=0); g=gr(mk,H)[z.i.values]; dg=g-z.r-.001; d=z.s-z.r-.001; N=len(z)/H; f=lambda v:f"{v.mean()*100:+.2f} t {v.mean()/v.std()*N**.5:.1f}"; qq=dg.groupby(z.i.map(q)).mean()
        print(f"huge week, {nm:20s} hold {H:2d} picks made {z.r.mean()*100:+.2f} own group {g.mean()*100:+.2f} SPY {z.s.mean()*100:+.2f} | short {f(-z.r-.001)} | short+SPY {f(d)} | below own group {f(dg)} quarters {(qq>0).sum()}/{len(qq)} | worst {(-z.r).min()*100:.0f}")
X=hw['no manager'][0].values; x=i5=np.full(tr.shape,np.nan); 
H=21; f=np.full(tr.shape,np.nan); f[:-(H+1)]=tr[H+1:]/tr[1:-H]-1; v=f[X&np.isfinite(f)]; print('single picks: median',round(np.median(v)*100,1),'fell',round((v<0).mean()*100),'% rose 50%+',round((v>.5).mean()*100,1),'% doubled',round((v>1).mean()*100,1),'% max',round(v.max()*100)); print('now',[(s,TH.get(s)) for s in sy[X[-1]]])
sp=E.SPY; r=sp.pct_change()
for nm,c in(('below 50-day',sp<sp.rolling(50).mean()),('below 200-day',sp<sp.rolling(200).mean())):
    c=c.shift(1).fillna(False).astype(bool); print('SPY',nm,'days',int(c.sum()),'per day',round(r[c].mean()*100,3),'other days',round(r[~c].mean()*100,3))
