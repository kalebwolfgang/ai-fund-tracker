import os,sys; os.chdir('/home/claude/long'); sys.path[:0]=['/home/claude/long','/home/claude/ai-fund-tracker']
from sw2 import *
import warnings; warnings.filterwarnings('ignore')
if not os.path.exists('/tmp/swk.pkl'):
    from sw1 import vote,groups
    T,th=pd.read_pickle('KB_T.pkl')[:2]; T.index=[int(d.replace('-','')) for d in T.index]; rT=T.pct_change(fill_method=None).clip(-.6,1.5); X,km,V,area,use=pickle.load(open('/tmp/v100.pkl','rb')); ks=[]
    for a,z in((20250701,20260101),(20260101,20260701),(20260701,20270101)):
        i=np.where((rT.index>=a)&(rT.index<z))[0]; b=i[0]; Q=rT.iloc[:i[-1]+1]; ok=T.iloc[1:b].notna().all(); Q=Q.loc[:,ok]; f=max(1,b-252); g=groups(Q.iloc[f:b],km.reindex(Q.index).fillna(0).iloc[f:b],62); Y=pd.DataFrame({j:Q[x].mean(axis=1) for j,x in enumerate(g)}).fillna(0); mk=km.reindex(Y.index).fillna(0); ks.append(('KG',a,b,Y,mk,vote(Y,mk,126)))
    S=V.rolling(5,min_periods=1).mean().reindex(X.index); Y=X.reindex(km.index).fillna(0); S=S.reindex(Y.index); b=int((Y.index<20250702).sum()); pickle.dump((ks,('K',0,b,Y,km.fillna(0),S)),open('/tmp/swk.pkl','wb'))
ks,k1=pickle.load(open('/tmp/swk.pkl','rb')); O=pickle.load(open('/tmp/swb.pkl','rb')); 
P=lambda x:(lambda q:(q[0],q[1],q[2],q[3],q[4],q[5],x[2]))(prep(x[3],x[4],x[5]))
BD={'IND1 1930-76':[P(x) for x in O if x[0]=='IND' and x[1]<1977],'IND2 1977-2025':[P(x) for x in O if x[0]=='IND' and x[1]>=1977],'SP groups 1987-2015':[P(x) for x in O if x[0]=='SP'],'Nasdaq groups 2019-23':[P(x) for x in O if x[0]=='NQ'],'Your stocks, blind groups':[P(x) for x in ks],'Your 100 topics':[P(k1)]}
if __name__=='__main__':
    n=int(sys.argv[1]); seed=int(sys.argv[2]); rules=drawrules(n,seed); t=time.time(); res={}
    for nm,B in BD.items():
        z=np.zeros((n,12))
        for i,q in enumerate(rules):
            o,a,m,tt,iv=runrule(B,q); s=stats(o,a,m); z[i]=[*s,tt[0],tt[1],tt[2],tt[3],tt[4],tt[5],iv.mean()]
        res[nm]=z; print(nm,round(time.time()-t),'s','market %.1f avg group %.1f'%(z[0,2],z[0,1]),'rules beating market %.0f%%, beating average group %.0f%%'%((z[:,0]>z[:,2]).mean()*100,(z[:,0]>z[:,1]).mean()*100),flush=True)
    pickle.dump((rules,res),open(f'/tmp/swr{seed}.pkl','wb'))
