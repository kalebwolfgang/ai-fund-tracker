import json,pandas as pd,glob
core='LITE COHR CIEN FN AAOI AXTI VIAV GLW TSEM MRVL CRDO MTSI SMTC'.split()
S=json.load(open('docs/data/stocks.json')); idd={s['ticker']:s['id'] for s in S if s['ticker'] in core}; idd.update({s['name'][:18]:s['id'] for s in S if (s['ticker'] or ' ').split(' ')[0] in('3081','3363','1879','9856','6442')}); inv={v:k for k,v in idd.items()}
H=[]
for f in glob.glob('data/holdings/*/*.csv'):
    d=pd.read_csv(f,usecols=lambda c:c in('fund','as_of','line_type','security_id','name','shares','weight_pct','market_value_usd','price_usd')); d['nm']=d.security_id.map(inv); H.append(d[d.nm.notna()])
H=pd.concat(H); u=H.groupby(['nm','fund','as_of'])[['shares','weight_pct','market_value_usd']].sum().reset_index()
fr=pd.read_csv('funds.csv').set_index('ticker'); 
# fund's own size change: median ratio across its stocks
rows=[]
for fund,g in u.groupby('fund'):
    fs=sorted(glob.glob(f'data/holdings/{fund}/*.csv')); a,b=pd.read_csv(fs[0]),pd.read_csv(fs[-1]); a,b=[x[x.line_type=='stock'].groupby('security_id')[['shares','weight_pct']].sum() for x in(a,b)]; j=a.join(b,lsuffix='0',rsuffix='1',how='inner'); med=(j.shares1/j.shares0).median()
    for nm in g.nm.unique():
        i=idd[nm]; s0=a.shares.get(i,0); s1=b.shares.get(i,0); rows.append([nm,fund,fr.company.get(fund) if 'company' in fr else '',fs[0][-14:-4],fs[-1][-14:-4],s0,s1,round((s1/s0-1)*100,1) if s0 else None,round((med-1)*100,1),b.weight_pct.get(i,0)])
R=pd.DataFrame(rows,columns='stock fund co d0 d1 s0 s1 chg fundsize w'.split()); R['own']=((1+R.chg.fillna(0)/100)/(1+R.fundsize/100)-1)*100
q=R[(R.s0==0)|(R.s1==0)|(R.own.abs()>=3)].sort_values(['stock','own']); print(q.round(1).to_string(index=False))
print(R.groupby('stock').agg(funds=('s1',lambda x:(x>0).sum()),was=('s0',lambda x:(x>0).sum()),medown=('own','median')).round(2))
