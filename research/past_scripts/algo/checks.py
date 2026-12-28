from sim8 import *
tday=(q0[gvi][:,None]+np.arange(W)[None,:]); inr=tday<n; TD=np.minimum(tday,n-1)
sp=pd.Series(SP); m200=(SP>sp.rolling(200,min_periods=150).mean().values); vix=pd.Series(C[:,sy.index('^VIX')]).ffill().values; s21=(sp/sp.shift(21)-1).values; tnx=pd.Series(C[:,sy.index('^TNX')]).ffill().values; hyg=pd.Series(np.cumprod(1+np.nan_to_num(R[:,sy.index('HYG')]))/np.cumprod(1+np.nan_to_num(R[:,sy.index('IEF')]))); iwm=pd.Series(np.cumprod(1+np.nan_to_num(R[:,sy.index('RSP')]))/SP)
M=lambda a:np.asarray(a)[TD]
# breadth of the market in groups: share of current groups above own line average
gup=np.zeros(n); g100=f('g100')
for v in range(len(vint)):
    a=q0[v]; b=q0[v+1] if v+1<len(vint) else n; x=g100[first[v]:first[v+1]]
    for t in range(a,b): gup[t]=np.nanmean(x[:,t-a]>0)
def rk(k):
    x=f(k); o=np.full_like(x,np.nan)
    for v in range(len(vint)): o[first[v]:first[v+1]]=pd.DataFrame(x[first[v]:first[v+1]]).rank(pct=True).values
    return o
CH={}
def add(k,v): CH[k]=np.where(np.isfinite(v) if v.dtype!=bool else True,v,0).astype(np.uint8)
l=lambda k:f(k)
add('line>50d',l('g50')>0);add('line>100d',l('g100')>0);add('line>200d',l('g200')>0);add('price>50d',l('p50')>0);add('price>100d',l('p100')>0);add('price>200d',l('p200')>0)
add('ahead 1wk',l('l5')>0);add('behind 1wk (dip)',l('l5')<-.02);add('ahead 3+ 1mo',l('l21')>.03);add('behind 1mo (dip)',l('l21')<0);add('ahead 5+ 3mo',l('l63')>.05);add('ahead 10+ 3mo',l('l63')>.10);add('ahead 10+ 6mo',l('l126')>.10);add('ahead 20+ 6mo',l('l126')>.20);add('ahead 20+ 12mo',l('l252')>.20);add('behind over 12mo',l('l252')<0)
add('top fifth 3mo',l('rank63')>.8);add('top fifth 6mo',l('rank126')>.8);add('top tenth 6mo',l('rank126')>.9);add('swing>1',l('swing')>1);add('swing>1.5',l('swing')>1.5);add('slow MACD>0',l('slow')>0);add('MACD>signal',l('macdh')>0);add('MACD cross below 0',l('crossneg')>0);add('MACD>0',l('macd')>0)
add('line near 1yr high',l('hi252')>-.03);add('price near 3mo high',l('off63')>-.03);add('pullback 5-15%',(l('off63')<-.05)&(l('off63')>-.15));add('not stretched',l('p50')<.10);add('stretched 15%+',l('p50')>.15);add('steady',l('smooth')>.54);add('speeding up',l('acc')>0);add('slowing down',l('acc')<0);add('calm',l('vol21')<np.nanmedian(l('vol21')));add('getting calmer',l('volr')<.9);add('getting wilder',l('volr')>1.2)
add('70% of stocks >50d',l('br50')>.7);add('60% beat SPY 1mo',l('brspy')>.6);add('30%+ at highs',l('brhi')>.3);add('typical stock ahead 3mo',l('medlead')>0);add('typical stock ahead 5+',l('medlead')>.05);add('one star carries it',l('top1')>.5);add('volume up',l('dvr')>1.15);add('volume down',l('dvr')<.9);add('buyers in charge',l('upv')>.55)
add('headlines 1.5x 30d',l('hr30')>1.5);add('headlines quiet 30d',l('hr30')<.7);add('headlines 2x 7d',l('hr7')>2);add('no headline burst',l('hr7')<1.5);add('name drops up 30d',l('dr30')>1.2);add('name drops down 30d',l('dr30')<.8);add('name drops up 7d',l('dr7')>1.4);add('top fifth name drops',rk('dr30')>.8)
nr=rk('net');add('funds net buying',l('net')>0);add('funds buying most (top 30%)',nr>.7);add('funds selling most',nr<.3);add('new owners 5%+',l('hgr')>.05);add('few managers own it',rk('nact')<.3);add('many managers own it',rk('nact')>.7)
add('SPY>200d',M(m200));add('SPY<200d',M(~m200));add('VIX<18',M(vix<18));add('VIX>25',M(vix>25));add('SPY up 1mo',M(s21>0));add('SPY down 1mo',M(s21<0));add('rates rising',M(tnx>pd.Series(tnx).shift(63).values));add('credit calm',M((hyg>hyg.rolling(100).mean()).values));add('most stocks beat SPY',M((iwm>iwm.rolling(100).mean()).values));add('half of groups lead',M(gup>.5))
names_=list(CH); A=np.stack([CH[k] for k in names_]); base=f('score'); fits=f('fits')>0
D0,D1,E0,E1=d2('2020-01-02'),d2('2023-12-29'),d2('2023-12-29'),n-1
