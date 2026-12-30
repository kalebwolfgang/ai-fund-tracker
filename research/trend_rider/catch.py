from sim import *
from groups import L_,S_
import re
s=open('../past_scripts/hist/load.py').read(); exec(s[s.index('TH={'):s.index('def rd(')]); w=open('../past_scripts/hist/waves2.py').read(); ns={'TH':TH}; exec(w[w.index('TH2=dict'):w.index('W.sort')],ns); TH2,W=ns['TH2'],ns['W']
syms=[set(str(x).replace('/',' ').split())|{str(y)} for x,y in zip(CO.symbols,CO.symbol)]; by={}
for j,q in enumerate(syms):
    for z in q: by.setdefault(z,[]).append(j)
D=pd.read_pickle(B+'cases.pkl'); P=pd.read_pickle(B+'pred.pkl').set_index(['top','t','g']); out=[]
for k,a,b in sorted(W,key=lambda x:x[1]):
    if b<'2012-09': continue
    i0=max(day(a+'-01'),day('2012-01-03')-0); i1=min(day(b+'-31'),N-1); js=[]
    for tk in TH2[k].split():
        c=[j for j in by.get(tk,[]) if np.isfinite(PRICE[i0:i1,j]).mean()>.4]
        if c: js.append(max(c,key=lambda j:np.isfinite(PRICE[i0:i1,j]).sum()))
    js=list(dict.fromkeys(js))
    if len(js)<2: out.append((k,a[:4],len(js),'too few in our prices')); continue
    Z=np.where(np.isfinite(PRICE[i0:i1+1][:,js]),R[i0:i1+1][:,js],np.nan)
    for q in range(Z.shape[1]):     # a wrong tick: a huge jump that comes straight back within 5 days
        l=np.log1p(np.nan_to_num(Z[:,q]))
        for u in np.where(np.abs(l)>.5)[0]:
            for v in range(u+1,min(u+6,len(l))):
                if abs(l[u]+l[v])<.35*abs(l[u]): l[u]=l[v]=0; break
        l=np.clip(l,-1.2,.9); Z[:,q]=np.where(np.isfinite(Z[:,q]),np.expm1(l),np.nan)
    p=np.zeros(len(Z)); lev=0.
    for q in range(0,len(Z),63):    # equal money, evened out every quarter
        z=Z[q:q+63]; k=np.isfinite(z).mean(0)>.5
        if k.any(): w_=np.log(np.cumprod(1+np.nan_to_num(z[:,k]),0).mean(1)); p[q:q+63]=lev+w_; lev+=w_[-1]
        else: p[q:q+63]=lev
    L=p-np.log1p(SPY[i0:i1+1]).cumsum(); lo=0;best=(0,0,0)
    for t in range(len(L)):
        if L[t]<L[lo]: lo=t
        if L[t]-L[lo]>best[0]: best=(L[t]-L[lo],lo,t)
    A,Bk=best[1],best[2]; S=set(js); f={}
    for top in(1000,3000):
        for t in sorted(t for (q,t) in GG if q==top and i0+A<=t<=i0+Bk):
            d=GG[top,t][126]; ok=[(len(S&set(g)),i) for i,g in enumerate(d['G']) if len(S&set(g))>=min(3,max(2,len(S)-1)) and d['med'][i]>=np.log(1.3)]
            if ok: f[top]=t; break
    t=min(f.values()) if f else None
    out.append((k,a[:4],len(js),DATES[i0+A],DATES[i0+Bk],round(np.expm1(p[Bk]-p[A])*100),DATES[t] if t else '-',round(np.expm1(p[t-i0]-p[A])*100) if t else None,round(np.expm1(p[Bk]-p[min(t+1-i0,Bk)])*100) if t else 0,round((t-i0-A)/21,1) if t else None))
for o in out: print(*o,sep=' | ')
g=[o for o in out if len(o)>5]; c=[o for o in g if o[6]!='-']; print('trends',len(g),'alarmed',len(c),'median left',np.median([o[8] for o in c]),'median climb',np.median([o[5] for o in c]),'median gone before',np.median([o[7] for o in c]),'months late',np.median([o[9] for o in c]),'left>=100%',sum(o[8]>=100 for o in c)); pickle.dump(out,open(B+'catch.pkl','wb'))
