import pickle,numpy as np,pandas as pd
PR,use,R,PX,TEC,a0,N,SPY,DATES,YEAR,SYM=pickle.load(open('/tmp/boom/pr.pkl','rb')); g=pickle.load(open('/tmp/lab_wide.pkl','rb'))['cik']; ck={}
for i,u in enumerate(use): ck.setdefault(str(g[u]).lstrip('0'),[]).append(i)
n=pd.read_csv('../../data/long/news_named.csv.xz',dtype={'cik':str}); n['c']=n.cik.str.lstrip('0'); n=n[n.c.isin(ck)]; n['r']=np.searchsorted(DATES,pd.to_datetime(n.day.astype(str)).dt.strftime('%Y-%m-%d').values)+1; n=n[n.r<N]; W=np.zeros((N,len(use)),np.float32)
for c,x in n.groupby('c'):
    for j in ck[c]: np.add.at(W[:,j],x.r.values,x.stories.values)
np.save('/tmp/boom/nwcum.npy',np.cumsum(W,0))
