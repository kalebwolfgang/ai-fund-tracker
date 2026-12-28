import os,sys; os.chdir('/home/claude/ai-fund-tracker'); sys.path.insert(0,'.')
import pandas as pd,numpy as np
from collector import site_data
st_=site_data.load_stats(); fr=pd.read_csv('funds.csv').set_index('ticker'); fs=[f for f in fr.index if fr.company[f] in('State Street','VanEck')]
nav=pd.DataFrame({f:{d:v['nav'] for d,v in st_[f].items() if v['nav']} for f in fs}).sort_index(); r=nav.pct_change(fill_method=None); r=r.where(r.abs()<.35); X=(1+r.fillna(0)).cumprod().where(nav.notna()); X.index=pd.to_datetime(X.index)
sp=pd.read_csv('/tmp/sp.csv'); sp.columns=[c.strip() for c in sp.columns]; s=sp.set_index(pd.to_datetime(sp.Date)+pd.Timedelta(days=14)).SP500.astype(float); S=s.reindex(s.index.union(X.index)).interpolate('time').reindex(X.index)
d=pd.read_csv('data/benchmarks/SPY.csv').set_index('date').nav; d.index=pd.to_datetime(d.index); j=d.index[0]; S=pd.concat([S[S.index<j],(d/d.iloc[0]*S[S.index<=j].iloc[-1] if len(S[S.index<=j]) else d).reindex(X.index).dropna()]).reindex(X.index).ffill()
G={'Semiconductors':['SMH','XSD'],'Tech broad':['XLK','XNTK','XITK'],'Software':['XSW'],'Telecom gear':['XTL'],'Defense':['XAR'],'Nuclear':['NLR'],'Farming':['MOO'],'China':['CNXT'],'Cyber':['FITE'],'Self-driving':['HAIL'],'Clean/grid':['CNRG','SIMS'],'Space':['ROKT'],'New economy':['KOMP','XLSR']}
rr=X.pct_change(fill_method=None); C=pd.DataFrame({g:rr[[f for f in v if f in rr]].mean(axis=1) for g,v in G.items()}); C=(1+C.fillna(0)).cumprod().where(C.notna()); Slag=S.shift(21)
exec("def sma"+open('/home/claude/an/tl.py').read().split("def sma",1)[1].split("if __name__=='__main__'")[0])
R=C.div(Slag,axis=0); avg=C.pct_change(fill_method=None).mean(axis=1).fillna(0); m=C.ewm(span=60,adjust=False,min_periods=130).mean()-C.ewm(span=130,adjust=False,min_periods=130).mean(); 
rules_={'ratio above 100-day avg':R>sma(R,100),'ratio above 200-day avg':R>sma(R,200),'price above 50-day':C>sma(C,50),'price above 100-day':C>sma(C,100),'price above 200-day':C>sma(C,200),'20 above 50':sma(C,20)>sma(C,50),'50 above 200':sma(C,50)>sma(C,200),'weekly MACD above zero':m>0,'top 3 by 3-month gain':(C/C.shift(63)-1).rank(axis=1,ascending=False)<=3,'top 3 by 6-month gain':(C/C.shift(126)-1).rank(axis=1,ascending=False)<=3,'top 3 by 12-month gain':(C/C.shift(252)-1).rank(axis=1,ascending=False)<=3}
i0=list(X.index).index(X.index[X.index>='2012-07-01'][0]); b=(S/S.iloc[i0-1]).values[i0:]; a=np.cumprod(1+avg.values[i0:]); ann=lambda v:(v[-1]**(252/len(v))-1)*100; yr=X.index[i0:].year
print('from',X.index[i0].date(),'S&P 500 %.1f%% a year, all categories equally %.1f%%'%(ann(b),ann(a)))
Y=lambda v:pd.Series(v,X.index[i0:]).groupby(yr).last().pct_change().mul(100)
bs=Y(b)
for k,on in rules_.items():
    p,dd,t=port(on,C,S,i0,cap=3); y=Y(p); w=(y>bs).sum(); L=lambda v,lo,hi:(v[(yr>=lo)&(yr<=hi)][-1]/v[(yr>=lo)&(yr<=hi)][0])**(252/((yr>=lo)&(yr<=hi)).sum())*100-100
    print(f"{k:28s} {ann(p):5.1f}%/yr  years ahead of S&P {w}/{y.notna().sum()}  worst drop {dd*100:.0f}% turnover/yr {t/len(p)*252:.0f} | 2012-16 {L(p,2012,2016)-L(b,2012,2016):+.1f} 2017-21 {L(p,2017,2021)-L(b,2017,2021):+.1f} 2022-26 {L(p,2022,2026)-L(b,2022,2026):+.1f}")
print('S&P drop',round((b/np.maximum.accumulate(b)-1).min()*100)); print(pd.DataFrame({'S&P':bs,**{k:Y(port(rules_[k],C,S,i0,cap=3)[0]) for k in('ratio above 100-day avg','top 3 by 6-month gain','weekly MACD above zero')}}).round(0).T.to_string())
