from k7 import *
own_=pickle.load(open('/home/claude/own/o.pkl','rb')); O_,MV=own_[3],own_[4]; print('own keys',list(O_),'moves keys',list(MV)); ok=pickle.load(open('match.pkl','rb')); sy=pickle.load(open('px.pkl','rb'))[1]; ixs=np.load('sml_base.npz')['ix']; names=[sy[i] for i in ixs]
own=O_['active']; from collections import defaultdict; k_of=defaultdict(list); [k_of[v].append(k) for k,v in ok.items()]
mo=np.array([pd.Period(c[:7],'M').ordinal for c in cal]); mi=np.clip(mo-3-own.index[0].ordinal,2,len(own)-1)      # same 3 month delay as the other fund numbers
def fund(X): 
    X=X.reindex(columns=own.columns); c={k:i for i,k in enumerate(X.columns)}; V_=X.values; return np.stack([np.nanmax(V_[:,[c[k] for k in k_of[s] if k in c]],1) if any(k in c for k in k_of[s]) else np.zeros(len(X)) for s in names],1)
F_={}
for k in MV: 
    try: F_[k]=np.nan_to_num(fund(MV[k]))
    except Exception as e: print(k,repr(e)[:80])
AC=fund(own); print({k:(v.shape,round(float(v[-6].mean()),3)) for k,v in F_.items()},AC[-6].mean()); pickle.dump((F_,AC,mi,names),open('fund.pkl','wb'))
print(open('/home/claude/own/ex.py').read()[:1800])
