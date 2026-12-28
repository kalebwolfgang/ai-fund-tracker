import os; os.chdir('/home/claude/ai-fund-tracker'); import sys; sys.path.insert(0,'.')
import pandas as pd,numpy as np
from collector import site_data,common
st=site_data.load_stats(); fr=pd.read_csv('funds.csv').set_index('ticker'); fs=[f for f in fr.index if fr.company[f] in('State Street','VanEck')]
nav=pd.DataFrame({f:{d:v['nav'] for d,v in st[f].items() if v['nav']} for f in fs}).sort_index(); so=pd.DataFrame({f:{d:v['shares_outstanding'] for d,v in st[f].items() if v['shares_outstanding']} for f in fs}).sort_index().reindex(nav.index)
r=nav.pct_change(fill_method=None); r=r.where(r.abs()<.35); X=(1+r.fillna(0)).cumprod().where(nav.notna()); fl=so/so.shift(1)-1; fl=fl.where(fl.abs()<1); n=len(X); x=X.values
S={'investor money in, 1 week':so/so.shift(5)-1,'investor money in, 1 month':so/so.shift(21)-1,'investor money in, 3 months':so/so.shift(63)-1,'investors pulling out, 1 month':-(so/so.shift(21)-1),'3-month gain':X/X.shift(63)-1,'6-month gain':X/X.shift(126)-1,'gain up but money leaving':(X/X.shift(63)-1).rank(axis=1,pct=True)-(so/so.shift(63)-1).rank(axis=1,pct=True),'gain up and money coming':(X/X.shift(63)-1).rank(axis=1,pct=True)+(so/so.shift(63)-1).rank(axis=1,pct=True)}
print(X.index[0],X.index[-1],n)
for H in(5,21,63):
    for k,s in S.items():
        s=s.reindex(X.index).values; o=[]
        for i in range(1500,n-H-1):
            c=np.where(np.isfinite(s[i])&np.isfinite(x[i+1])&np.isfinite(x[i+1+H]))[0]
            if len(c)<9: continue
            f=x[i+1+H]/x[i+1]-1; p=c[np.argsort(-s[i][c],kind='stable')[:3]]; o.append((i,f[p].mean()-.0005,f[c].mean()))
        z=pd.DataFrame(o,columns='i r a'.split()); d=z.r-z.a; q=[d[(z.i-z.i.min())//((n-1500)//4+1)==j].mean()*100 for j in range(4)]; print(f"{k:32s} hold {H:2d} from {X.index[z.i.min()]} windows {len(z)//H} edge over average fund {d.mean()*100:+.2f} t {d.mean()/d.std()*(len(z)/H)**.5:.1f} quarters of history {np.round(q,2)}")
