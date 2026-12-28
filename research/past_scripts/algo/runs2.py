import pickle,numpy as np,pandas as pd
B=pickle.load(open('/tmp/swb.pkl','rb')); I=sorted([x for x in B if x[0]=='IND'],key=lambda x:x[1]); X=pd.concat([x[3].iloc[x[2]:] for x in I]); X=X[~X.index.duplicated()]; M=pd.concat([x[4].iloc[x[2]:] for x in I]); M=M[~M.index.duplicated()]; X=X[X.index>=19981001]; M=M.reindex(X.index)
c=np.array(X.index); yr=c//10000; Y=range(2000,2026); LV=(1+X.fillna(0)).cumprod(); SP=(1+M).cumprod()
A=pd.DataFrame({y:((1+X[yr==y]).prod()-1)*100 for y in Y}); m=pd.Series({y:((1+M[yr==y]).prod()-1)*100 for y in Y}); A.to_pickle('yr.pkl'); m.to_pickle('ym.pkl'); LV.to_pickle('ilv.pkl'); SP.to_pickle('isp.pkl')
print(m.round(0).astype(int).to_dict()); 
for y in Y: print(y,[(k,round(v)) for k,v in A[y].sort_values(ascending=False).head(6).items()])
print((A.sub(m)).round(0).astype(int).to_string())
