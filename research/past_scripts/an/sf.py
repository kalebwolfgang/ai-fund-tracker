import pandas as pd,numpy as np,os,pickle
D='/home/claude/ai-fund-tracker/data/sec_funds/'; rd=lambda n:pd.read_csv(D+n+'.csv.xz',keep_default_na=False,na_values=[''])
pr=rd('prices'); sp=rd('splits'); st=rd('stocks').set_index('k'); pr['m']=pr.d.str[:7]
pr=pr.sort_values('n').groupby(['k','m']).tail(1); P=pr.pivot(index='m',columns='k',values='p').sort_index(); allm=pd.period_range(P.index[0],P.index[-1],freq='M').strftime('%Y-%m'); P=P.reindex(allm)
F=pd.DataFrame(1.0,P.index,P.columns); done=0; ix={m:i for i,m in enumerate(P.index)}
sp['m0'],sp['m1']=sp.d0.str[:7],sp.d.str[:7]; ff=P.ffill(limit=2); LR=np.log(ff/ff.shift(1))
for (k,x),g in sp.groupby(['k','x']):
    if k not in P: continue
    lo,hi=max(ix[g.m0.iloc[0]],0),ix[g.m1.iloc[0]]; 
    for a,b in sorted(zip(g.m0,g.m1)):
        a,b=ix[a],ix[b]
        if a<hi: lo,hi=max(lo,a),min(hi,b)
        else:
            j=(LR[k].iloc[lo+1:hi+1]+np.log(x)).abs()
            if j.notna().any(): F.loc[P.index[:ix[j.idxmin()]],k]/=x; done+=1
            lo,hi=a,b
    j=(LR[k].iloc[lo+1:hi+1]+np.log(x)).abs()
    if j.notna().any(): F.loc[P.index[:ix[j.idxmin()]],k]/=x; done+=1
A=P*F; r=A.ffill(limit=2).pct_change(fill_method=None); print('splits applied',done,'stocks',A.shape,'monthly moves over 300%',int((r>3).sum().sum()),'under -80%',int((r<-.8).sum().sum()))
A=A.mask((r>4)); pickle.dump((A,st),open('/tmp/A.pkl','wb'))
spy='78462F103'; s=A[spy].dropna(); print('SPY',s.iloc[[0,-1]].to_dict(),'yearly',(s.iloc[-1]/s.iloc[0])**(12/(len(s)-1))-1)
nv='67066G104'; print('NVDA',A[nv].dropna().iloc[::9].round(1).to_dict())
mv=rd('moves'); pickle.dump(mv,open('/tmp/mv.pkl','wb')); print(mv.groupby('kind')[['holders','n_new','n_up','n_down','n_out']].sum()); print(rd('reports').pivot(index='mon',columns='kind',values='compared').iloc[::6])
