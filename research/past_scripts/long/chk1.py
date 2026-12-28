import os,sys; sys.path[:0]=['/home/claude/ai-fund-tracker','/home/claude/long']; os.chdir('/home/claude/ai-fund-tracker')
from collector import trends as tr; import numpy as np,pandas as pd,pickle
os.chdir('/home/claude/long')
X,km,V,area,use=pickle.load(open('/tmp/v100.pkl','rb')); X=X.reindex(km.index).fillna(0); S,fit,q=tr.score(X.values,km.values)
S=pd.DataFrame(S,X.index,X.columns); O=V.rolling(5,min_periods=1).mean().reindex(X.index); z=S.index>=20250715
d=(S-O[S.columns])[z]; print('days',len(S),'corr',np.corrcoef(S[z].values.ravel(),O[z][S.columns].fillna(0).values.ravel())[0,1],'mean abs',d.abs().mean().mean(),'same on/off %.3f'%(((S>=.4)==(O[S.columns]>=.4))[z].values.mean()),'last day max diff',d.iloc[-1].abs().max()); print(pd.DataFrame({'new':S.iloc[-1],'old':O.iloc[-1]}).round(2).loc[lambda x:(x.new-x.old).abs()>.08])
pickle.dump((S,pd.DataFrame(fit,X.index,X.columns),pd.DataFrame(q,X.index,X.columns)),open('/tmp/prod.pkl','wb'))
