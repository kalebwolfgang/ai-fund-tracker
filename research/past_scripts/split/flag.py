from corr import *; import warnings; warnings.filterwarnings('ignore')
from moves3 import final3 as final2
from sklearn.feature_extraction.text import TfidfVectorizer
F=final2(); T=groups(F); X=list(T); n=len(S)
txt=[]
for i,s in enumerate(S):
    p=P.get(s['id']) or {}; txt.append(((p.get('d') or '')+' '+(p.get('i') or '')*2) )
WR={106,280,1016,1811,1909,2374,2701,2899,2911,2970,3079,3239,1780,115,135,157,304,683,2632,2656,1465}
for i in WR: txt[i]=''
V=TfidfVectorizer(sublinear_tf=True,min_df=2,max_df=.15,stop_words='english',ngram_range=(1,2)).fit_transform(txt)
import scipy.sparse as sp
M=sp.csr_matrix((n,len(X))).tolil()
for j,x in enumerate(X):
    for i in T[x]: M[i,j]=1
M=M.tocsr(); cen=(M.T@V).tocsr(); cnt=np.array(M.sum(0)).ravel()
own=np.array([X.index(F[i]) for i in range(n)])
D=(V@cen.T).toarray(); self=np.array(V.multiply(V).sum(1)).ravel()
nr=np.sqrt(np.array(cen.multiply(cen).sum(1)).ravel()); TS=D/np.maximum(nr,1e-9)
for i in range(n):
    c=cen[own[i]]-V[i]; q=np.sqrt(c.multiply(c).sum()) or 1; TS[i,own[i]]=(D[i,own[i]]-self[i])/q
# prices
PS=np.full((n,len(X)),np.nan)
for i in range(n):
    if i not in row: continue
    c=C[row[i]].copy(); c[row[i]]=np.nan
    for j,x in enumerate(X):
        r=[row[k] for k in T[x] if k in row]
        v=c[r]; v=v[np.isfinite(v)]
        if len(v)>=2: PS[i,j]=v.mean()
out=[]
for i in range(n):
    if i in WR or not txt[i]: continue
    o=own[i]; t=np.argsort(-TS[i])[:6]; bt=t[0]
    pr=PS[i]; pb=np.nanargmax(pr) if np.isfinite(pr).any() else None
    tr=int((TS[i]>TS[i,o]).sum()); 
    if bt==o: continue
    ratio=TS[i,bt]/max(TS[i,o],.01); gain=(pr[bt]-pr[o]) if np.isfinite(pr[bt]) and np.isfinite(pr[o]) else 0
    score=np.log(ratio)*2+gain*5
    out.append((score,i,X[o][1],X[bt][1],round(float(TS[i,o]),2),round(float(TS[i,bt]),2),round(float(pr[o]),2),round(float(pr[bt]),2),tr))
out.sort(reverse=True); print(len(out),'text prefers another trend; top:')
for r in out[:230]: print(f"{r[1]} {S[r[1]]['ticker'][:10]} {nm(S[r[1]])[:20]} | {r[2]} > {r[3]} | text {r[4]}>{r[5]} price {r[6]}>{r[7]} rank {r[8]}")
print('\n=== PRICE says elsewhere, words agree somewhat')
o2=[]
for i in range(n):
    if i in WR or i not in row: continue
    o=own[i]; pr=PS[i]
    if not np.isfinite(pr[o]): continue
    top=[j for j in np.argsort(-TS[i])[:8] if j!=o and np.isfinite(pr[j])]
    if not top: continue
    j=max(top,key=lambda j:pr[j]); g=pr[j]-pr[o]
    if g>=.14: o2.append((g,i,j))
o2.sort(reverse=True); print(len(o2))
for g,i,j in o2: print(f"{i} {S[i]['ticker'][:9]} {nm(S[i])[:20]} | {X[own[i]][1]} > {X[j][1]} | text {TS[i,own[i]]:.2f}>{TS[i,j]:.2f} price {PS[i,own[i]]:.2f}>{PS[i,j]:.2f}")
