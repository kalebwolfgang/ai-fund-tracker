"""Read one company by eye: python read_reports.py AAPL 2013-01-01 2015-12-31  (headline, first lines, quotes, and what the stock did)"""
import sys
from report_map import *
t,a0,z0=sys.argv[1:4]; d,e=releases(); a=e[(e.ticker==t)&e.type.str.startswith('EX-99')].sort_values(['filed','type']).drop_duplicates('accession')
r=returns(t,a.filed.tolist()); r.index=a.index
for k,(f,x) in enumerate(zip(a.filed,a.text)):
    if not a0<=f<=z0: continue
    v=r.iloc[k]; print(f"\n## {f} jump {v.jump_vs_spy:.0f} | 3m {v['3m_vs_spy']:.0f} | 1y {v['1y_vs_spy']:.0f} | before3m {v['3m_before_vs_spy']:.0f}")
    i=x.find('today announced'); print('H:',re.sub(r'\s*\n\s*',' / ',x[:max(i,60)])[-330:]); b=x[i:i+650].replace('\n',' '); print('N:',b[:480])
    for q in re.findall(r'[“"]([^“”"]{40,900})[”"]([^“"]{0,70})',x[i:i+6500]): print('Q:',q[0].replace('\n',' '),'~',q[1].replace('\n',' ')[:40])
