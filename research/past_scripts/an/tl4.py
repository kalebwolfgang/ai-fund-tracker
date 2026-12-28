src=open('/home/claude/an/tl3.py').read().split("rules_={")[0]; exec(src)
import io
A=(1+C.pct_change(fill_method=None).mean(axis=1).fillna(0)).cumprod()   # daily yardstick: average of all groups
R=C.div(A,axis=0)
def hold(on,off):
    a,b_=on.values,off.values; o=np.zeros(a.shape,bool); s=np.zeros(a.shape[1],bool)
    for i in range(len(a)): s=(s|a[i])&~b_[i]; o[i]=s
    return pd.DataFrame(o,C.index,C.columns)
hi=lambda k:C>=C.rolling(k,min_periods=k).max(); lo=lambda k:C<=C.rolling(k,min_periods=k).min()
ah=C/C.shift(63)-1; ah=ah.sub(A/A.shift(63)-1,axis=0)
m=C.ewm(span=60,adjust=False,min_periods=130).mean()-C.ewm(span=130,adjust=False,min_periods=130).mean()
RU={'beating the pack: ratio>100-day':R>sma(R,100),'ratio>200-day':R>sma(R,200),'20-day high in, 40-day low out (research)':hold(hi(20),lo(40)),'6-month high in, 100-day avg out':hold(hi(126),C<sma(C,100)),'12-month high in, 200-day avg out':hold(hi(252),C<sma(C,200)),'10 pts ahead 3 months, out ratio<100-day':hold((ah>.10)&(R>sma(R,100)),R<sma(R,100)),'10 pts ahead, out price<200-day':hold((ah>.10)&(C>sma(C,200)),C<sma(C,200)),'weekly MACD>0':m>0,'50>200':sma(C,50)>sma(C,200)}
i0=list(X.index).index(X.index[X.index>='2012-07-01'][0]); b=(S/S.iloc[i0-1]).values[i0:]; ann=lambda v:(v[-1]**(252/len(v))-1)*100; yr=X.index[i0:].year
Y=lambda v:pd.Series(v,X.index[i0:]).groupby(yr).last().pct_change().mul(100); bs=Y(b)
print('S&P %.1f, pack %.1f'%(ann(b),ann((A/A.iloc[i0-1]).values[i0:])))
for k,on in RU.items():
    for cap in(1,3,5):
        p,dd,t=port(on,C,S,i0,cap=cap); L=lambda v,l,h:(lambda z:(z[-1]/z[0])**(252/len(z))*100-100)(v[(yr>=l)&(yr<=h)])
        print(f"{k:42s} cap{cap} {ann(p):5.1f}/yr ahead {(Y(p)>bs).sum()}/14 drop {dd*100:.0f} | "+' '.join(f'{L(p,l,h)-L(b,l,h):+.1f}' for l,h in((2012,2016),(2017,2021),(2022,2026))))
    T=trades(on,C,S,i0); T['x']=T.r-T.s; print('   trades',len(T),'beat %.0f%%'%((T.x>0).mean()*100),'avg edge %.1f'%(T.x.mean()*100),'win %.1f lose %.1f'%(T.x[T.x>0].mean()*100,T.x[T.x<0].mean()*100))
print('BIG RUNS: calendar years a group beat the S&P by 25+ points; what each rule got while in it')
G_=C.groupby(C.index.year).last(); s_=S.groupby(S.index.year).last(); gy=G_.pct_change(fill_method=None).sub(s_.pct_change(),axis=0); r=C.pct_change(fill_method=None)
big=[(g,y) for g in C for y in gy.index if y>=2013 and gy.loc[y,g]>.25]; print(len(big),'of',int(gy.loc[2013:].notna().sum().sum()),big)
for k in('beating the pack: ratio>100-day','20-day high in, 40-day low out (research)','weekly MACD>0','10 pts ahead 3 months, out ratio<100-day'):
    on=RU[k]; q=[]
    for g,y in big:
        ix=C.index.year==y; w=on[g].shift(2).fillna(False)[ix].astype(bool); full=(1+r[g][ix].fillna(0)).prod()-1; got=np.where(w,r[g][ix].fillna(0),S.pct_change()[ix].fillna(0)); q.append((full,np.prod(1+got)-1,(1+S.pct_change()[ix].fillna(0)).prod()-1))
    q=np.array(q)*100; print(' %-42s run %.0f caught %.0f S&P %.0f'%(k,*q.mean(0)),'beat S&P in',int((q[:,1]>q[:,2]).sum()),'of',len(q))
