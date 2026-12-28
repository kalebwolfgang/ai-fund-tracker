"""Trends and industries again with fresh prices only, stock by stock (market_buckets.py didn't ask for a fresh price). Dec 28, 2026."""
from all_buckets import *
cum=np.cumsum(LR,0,dtype=np.float64).astype(np.float32)
q=pd.read_csv(os.path.join(HERE,"..","data","labels","trend_stocks.csv")); q=q[q.us_ticker.notna()&(q.trend!="Other")]
j=cols_of(q.us_ticker,np.full(len(q),N-5)); code={x:i for i,x in enumerate(sorted(q.trend.unique()))}
L=np.full(M,-1)
for t,c in zip(q.trend,j):
    if c>=0: L[c]=code[t]
ok=(CELL[DAYS]>=0)&(L>=0)[None]
ind=np.where(CO.sic.fillna(0)>0,CO.sic.fillna(0).astype(int)//10,-1)
def group(x,lab,ok,k=4):
    d=pd.DataFrame(np.where(ok,x,np.nan)).T; g=d.groupby(lab); return g.transform("mean").where(g.transform("count")>=k).T.values
Y0=size_later()
def line(n,x,Y,h):
    r=link(x,Y); c=len(r)//2
    print(n,"link %+.3f (%+.1f)"%tval(r[:,0],h),"older %+.3f (%+.1f)"%tval(r[:c,0],h),"newer %+.3f (%+.1f)"%tval(r[c+ h//21:,0],h),"top tenth %+.2f%% bottom %+.2f%%"%(100*np.nanmean(r[:,1]),100*np.nanmean(r[:,2])))
for k,kn in((21,"month"),(126,"6 months"),(252,"year")):
    b=cum[DAYS]-cum[np.maximum(DAYS-k,0)]
    m=group(b,L,ok); mi=group(b,ind,(CELL[DAYS]>=0)&(ind>=0)[None],5)
    for i,h in((1,21),(3,126),(4,252)):
        line(f"our trends: ahead of trend, {kn} -> {h}d",np.where(np.isfinite(m),b-m,np.nan),Y0[i],h)
        line(f"our trends: the trend's climb, {kn} -> {h}d",m,Y0[i],h)
        line(f"industry's climb, {kn} -> {h}d",mi,Y0[i],h)
        line(f"industry's climb, {kn} -> {h}d, 800 biggest",np.where(BIG,mi,np.nan),Y0[i],h)
