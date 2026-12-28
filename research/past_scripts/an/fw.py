import os,sys; os.chdir('/home/claude/ai-fund-tracker'); sys.path.insert(0,'.')
import pandas as pd,numpy as np
from collector import site_data
st=site_data.load_stats(); fr=pd.read_csv('funds.csv').set_index('ticker'); fs=[f for f in fr.index if fr.company[f] in('State Street','VanEck')]
nav=pd.DataFrame({f:{d:v['nav'] for d,v in st[f].items() if v.get('nav')} for f in fs}).sort_index(); print(list(next(iter(st['SMH'].values())).keys()))
sk=[k for k in next(iter(st['SMH'].values())) if 'share' in k or k in('so','shares')]; print(sk)
sh=pd.DataFrame({f:{d:v[sk[0]] for d,v in st[f].items() if v.get(sk[0])} for f in fs}).sort_index().reindex(nav.index)
r=nav.pct_change(fill_method=None); r=r.where(r.abs()<.35); g=sh.ffill(limit=5).pct_change(fill_method=None); g=g.where((g.abs()<.5)&(nav.pct_change(fill_method=None).abs()<.3),0).where(sh.notna())
P=(1+r.fillna(0)).cumprod().where(nav.notna()); m=r.mean(axis=1); 
print('funds',P.shape[1],P.index[0],P.index[-1]); i0=P.index.searchsorted('2012-01-01')
fl={k:np.log1p(g).rolling(k,min_periods=int(k*.8)).sum() for k in(21,63,126)}; ex={k:np.log(P/P.shift(k)) for k in(21,63,126)}; ex={k:v.sub(v.mean(axis=1),axis=0) for k,v in ex.items()}
def test(mask,H,lab):
    f=P.shift(-1-H)/P.shift(-1)-1; e=f.sub(f.mean(axis=1),axis=0); x=e.where(mask).iloc[i0:-H-1]; s=x.mean(axis=1); n=s.notna().sum(); s=s.dropna()
    if len(s)<50: print(lab,'few'); return
    t=s.mean()/s.std()*np.sqrt(len(s)/H); q=[s[(s.index>=a)&(s.index<b)].mean()*100*21/H for a,b in(('2012','2016'),('2016','2020'),('2020','2024'),('2024','2028'))]; print(f'  {lab:58s} {s.mean()*100*21/H:+.2f}%/mo t {t:4.1f} active {len(s)/(len(x)):.0%} beat {(x.stack()>0).mean():.0%} |',np.round(q,2))
for H in(21,63):
    print('NEXT',H,'days, vs the average theme fund')
    for k in(21,63,126):
        a=fl[k]; R=a.rank(axis=1,pct=True); X=ex[k].rank(axis=1,pct=True); en=a.notna().sum(axis=1)>=8; b=lambda z:z&pd.DataFrame(np.repeat(en.values[:,None],P.shape[1],1),P.index,P.columns)
        test(b(R>.75),H,f'most money in, {k}d'); test(b(R<.25),H,f'most money out, {k}d'); test(b((R>.7)&(X<.5)),H,f'money pouring in, price just fine or weak, {k}d'); test(b((R>.7)&(X>.7)),H,f'money pouring in, price hot, {k}d'); test(b((R<.3)&(X>.7)),H,f'money leaving, price hot, {k}d'); test(b((a>.10)&(ex[k].abs()<.03)),H,f'fund grew 10%+ from new money, price flat, {k}d')
    a=fl[21]; up=(a>.01)&(a>a.shift(21))&(a.shift(21)>a.shift(42)); test(up,H,'money in speeding up 3 months in a row'); test((fl[21]>.01)&(fl[21].shift(21)>.01)&(fl[21].shift(42)>.01),H,'money in 3 months in a row'); 
# area breadth: groups with 2+ funds, share of the area's funds taking in money
