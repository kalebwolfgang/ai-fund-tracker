import pandas as pd,numpy as np,glob,json,os
os.chdir('/home/claude/ai-fund-tracker'); fr=pd.read_csv('funds.csv').set_index('ticker'); S=json.load(open('docs/data/stocks.json')); tk={s['id']:s['ticker'] for s in S}; pr={s['id']:s['price'] for s in S}; thm={s['id']:s['theme'] for s in S}; nm={s['id']:s['name'] for s in S}
L=[]
for f in fr.index:
    fs=[x for x in sorted(glob.glob(f'data/holdings/{f}/*.csv')) if x[-14:-4]>='2026-12-15']
    if len(fs)<2: continue
    a,b=[pd.read_csv(x) for x in(fs[0],fs[-1])]; a,b=[x[x.line_type=='stock'].groupby('security_id')[['shares','weight_pct','market_value_usd']].sum() for x in(a,b)]; j=a.join(b,lsuffix='0',rsuffix='1',how='outer').fillna(0); both=j[(j.shares0>0)&(j.shares1>0)]
    if len(both)<8: continue
    med=(both.shares1/both.shares0).median()
    if not .7<med<1.4: continue
    px=(j.market_value_usd1/j.shares1).where(j.shares1>0,(j.market_value_usd0/j.shares0).where(j.shares0>0)); d=(j.shares1-j.shares0*med); usd=d*px; w1=j.weight_pct1; own=(j.shares1/(j.shares0*med)-1)
    for i in j.index:
        if abs(own.get(i,0))<.05 and j.shares0[i]>0 : continue
        L.append([f,fr.company[f],fr['style'][f],i,tk.get(i,i),thm.get(i),usd[i],own[i] if j.shares0[i]>0 else np.inf,w1[i]-j.weight_pct0[i],j.shares0[i]==0,j.shares1[i]==0])
D=pd.DataFrame(L,columns='fund co style id t area usd own dw new gone'.split()); mg=pd.read_csv('data/status/mergers.csv'); print(mg.to_string()[:600]); D.to_pickle('/tmp/chose.pkl')
A=D[D['style']=='active']; A=A[np.isfinite(A.usd)]
g=A.groupby('area').agg(net=('usd','sum'),buys=('usd',lambda x:x[x>0].sum()),sells=('usd',lambda x:x[x<0].sum())); 
def cos(d): n=d.groupby('co').usd.sum(); return (n>2e5).sum(),(n<-2e5).sum()
g['cos_in'],g['cos_out']=zip(*[cos(A[A.area==k]) for k in g.index]); g[['net','buys','sells']]/=1e6; print(g.sort_values('net',ascending=False).round(1).to_string())
q=A.groupby(['id','t','area']).apply(lambda d:pd.Series({'net':d.usd.sum()/1e6,'in':len(set(d[d.usd>0].co)),'out':len(set(d[d.usd<0].co)),'new':int(d.new.sum()),'who':' '.join(f"{r.co.split()[0]}{'*' if r.new else ''}" for r in d[d.usd>0].itertuples())})).reset_index(); q['score']=q['in']-q['out']; print(q.sort_values(['score','net'],ascending=False).head(40).drop(columns='id').round(1).to_string(index=False)); print('\nOUT'); print(q.sort_values(['score','net']).head(20).drop(columns=['id','who']).round(1).to_string(index=False))
