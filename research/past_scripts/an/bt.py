import sys,os,pickle,lzma; sys.path.insert(0,'/home/claude/ai-fund-tracker'); os.chdir('/home/claude/ai-fund-tracker')
import pandas as pd, numpy as np
from collector import market,site_data,baskets
C0='/tmp/ctx.pkl'
if not os.path.exists(C0):
    cap={}
    def grab(px,traded,b,funds,stats,sy): cap.update(b=b,sy=sy); raise SystemExit
    baskets.build=grab
    try: site_data.build()
    except SystemExit: pass
    b,sy=cap['b'],cap['sy']; own,_=baskets.owners(b,'2026-12-24'); pickle.dump(({sy[k]:len(v) for k,v in own.items() if k in sy},{s:b.area_of.get(k) or 'Other' for k,s in sy.items()}),open(C0,'wb'))
O,TH=pickle.load(open(C0,'rb'))
H=pd.read_csv('data/market/history/us_stocks_2y.csv.xz'); H=H[H.close>0]
piv=lambda c:H.pivot_table(index='date',columns='symbol',values=c,aggfunc='last').sort_index()
C,Hi,Lo,V,Dv=[piv(c) for c in('close','high','low','volume','dividend')]; Dv=Dv.reindex(index=C.index,columns=C.columns).fillna(0)
E=pd.DataFrame(market.total_returns({'SPY','QQQ'})).sort_index(); days=[d for d in C.index if d in E.index]; C,Hi,Lo,V,Dv,E=[x.reindex(days) for x in(C,Hi,Lo,V,Dv,E)]
r1=(C+Dv)/C.shift()-1; bad=(r1.abs()>3); print('days',len(days),days[0],days[-1],'stocks',C.shape[1],'moves over 300%',int(bad.sum().sum())); r1=r1.mask(bad)
T=(1+r1.fillna(0)).cumprod().where(C.notna()); sy=T.columns; th=pd.Series(TH).reindex(sy).fillna('Other'); own=pd.Series(O).reindex(sy).fillna(0)
P=C.values; tr=T.values; n=len(days); spy,qqq=E.SPY.values,E.QQQ.values
DV=(C*V); dv20=DV.rolling(20,min_periods=10).median()
def agn(L):
    x=C/C.shift(L)-1; x=x.where(x.abs()<1); return x-x.T.groupby(th.values).transform('median').T
A5,A1=agn(5),agn(1); G5=C/C.shift(5)-1; G5=G5.where(G5.abs()<1)
ci=((C-Lo)/(Hi-Lo).where(Hi>Lo)).clip(0,1); ci5=ci.rolling(5,min_periods=5).mean()
jump=DV.rolling(5,min_periods=3).max()/DV.shift(5).rolling(15,min_periods=5).median()
m=C.ewm(span=12,adjust=False,min_periods=26).mean()-C.ewm(span=26,adjust=False,min_periods=26).mean(); sg=m.ewm(span=9,adjust=False,min_periods=9).mean(); up=(m>sg)&(m.shift()<=sg.shift()); dn=(m<sg)&(m.shift()>=sg.shift()); ma200=C.rolling(200,min_periods=200).mean()
o1,o2,o5=[(own>=k).values for k in(1,2,5)]
rk=lambda X,mask:X.loc[:,mask].rank(axis=1,pct=True).reindex(columns=sy)
S={}
S['Snap-back']=rk(A5,o5)<=.2
S['Quiet Buying']=(rk(G5.where(ci5.notna()),o2)<=.3)&(rk(ci5.where(G5.notna()),o2)>=.6)
q20=A5.rank(axis=1,pct=True)<=.2; S['Quiet Laggard']=q20&(jump<1.5)&o2
S['  weak and closing LOW']=(rk(G5.where(ci5.notna()),o2)<=.3)&(rk(ci5.where(G5.notna()),o2)<=.4)
S['  strongest 20%, owned by 5+']=rk(A5,o5)>.8
S['  fell most, any stock']=q20
top500=dv20.rank(axis=1,ascending=False)<=500
S['Dip Buyer, price part']=(A1.rank(axis=1,pct=True)<=.25)&top500&o1
S['Breather, price part']=(A1.rank(axis=1,pct=True)<=.25)&(A5.shift().rank(axis=1,pct=True)>=.75)&o1
S['MACD up below zero']=up&(m<0)
S['  MACD up above zero']=up&(m>=0)
S['MACD below zero, above 200-day']=up&(m<0)&(C>ma200)
S['MACD below zero, 2+ managers']=up&(m<0)&o2
S['All stocks (the bar to beat)']=C.notna()
S['All stocks owned by 5+']=C.notna()&o5
