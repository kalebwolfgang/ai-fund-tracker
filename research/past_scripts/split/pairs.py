from corr import *
import warnings; warnings.filterwarnings('ignore')
F=final(); T=groups(F); W={x:ac(v,v) for x,v in T.items()}
X=list(T); out=[]
for a in range(len(X)):
    for b in range(a+1,len(X)):
        x,y=X[a],X[b]
        if x[0]!=y[0]: continue
        m=ac(T[x],T[y]); s=(W[x]+W[y])/2-m
        if m>=.15 and s<.06: out.append((s,m,W[x],W[y],x[0],x[1],len(T[x]),y[1],len(T[y])))
for r in sorted(out,key=lambda r:(r[4],r[0])): print('%s: [%s %d in %.2f] + [%s %d in %.2f] between %.2f gap %.2f'%(r[4],r[5],r[6],r[2],r[7],r[8],r[3],r[1],r[0]))
print('\nweak inside (<0.08):'); print([(x[1],len(v),round(float(W[x]),2)) for x,v in T.items() if W[x]<.08])
