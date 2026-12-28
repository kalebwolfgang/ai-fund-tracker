from corr import *; import warnings; warnings.filterwarnings('ignore')
from moves3 import final3 as final2
F=final2(); T=groups(F); print(len(T),'trends')
W={x:float(ac(v,v)) for x,v in T.items()}
for x,v in sorted(T.items(),key=lambda z:W[z[0]]):
    if W[x]<.10 or W[x]!=W[x]:
        print('%s %d in %.2f: '%(x[1],len(v),W[x]),', '.join(f"{i} {nm(S[i])[:18]}" for i in v[:30]))
