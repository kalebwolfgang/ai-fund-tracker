import numpy as np,pandas as pd,pickle,time,itertools,sys
from numba import njit
def sma(P,k): return pd.DataFrame(P).rolling(k,min_periods=k).mean().values
def prep(Y,m,V):
    """everything known at the close of day t"""
    r=np.nan_to_num(Y.values); N=r.shape[1]; lp=np.log1p(np.clip(r,-.95,None)).cumsum(0); lm=np.log1p(m.values).cumsum(); e=lp-lm[:,None]; P=np.exp(lp); R=np.exp(e); S=np.nan_to_num(V.values,nan=0)
    ch=lambda Z,k:np.vstack([np.zeros((k,N)),Z[k:]-Z[:-k]]); a5,a21,a63,a126=[ch(e,k) for k in(5,21,63,126)]; sd=pd.DataFrame(np.vstack([np.zeros((1,N)),np.diff(e,axis=0)])).rolling(63,min_periods=40).std().values+1e-9
    ema=lambda Z,k:pd.DataFrame(Z).ewm(span=k,adjust=False).mean().values; mc=ema(P,12)-ema(P,26); sg=ema(mc,9); up=mc>sg; cb=np.zeros_like(up); cb[1:]=up[1:]&~up[:-1]; cb5=pd.DataFrame(cb).rolling(5,min_periods=1).max().values>0; below=pd.DataFrame((cb&(mc<0)).astype(float)).rolling(5,min_periods=1).max().values>0
    on=S>=.4; was=pd.DataFrame(S).shift(10).fillna(0).values; hi=pd.DataFrame(P).rolling(63,min_periods=63).max().values; s50,s20,s100=sma(R,50),sma(R,20),sma(R,100); p50,p100=sma(P,50),sma(P,100); 
    fr=np.zeros((len(r),N)); ex=np.vstack([np.zeros((1,N)),np.diff(e,axis=0)]); 
    for t in range(100,len(r),21):
        Z=ex[max(0,t-252):t]; Z=Z-Z.mean(0); Z=Z/(np.sqrt((Z**2).sum(0))+1e-12); C=Z.T@Z; np.fill_diagonal(C,-9); g=np.argsort(-C,axis=1)[:,:5]; fr[t:t+21]=on[t:t+21][:,g].mean(2)
    E=[np.ones_like(on),on,S>=.6,S>=.8,on&(was<.2),on&(a5<-.02),on&(P>=hi*.999),on&cb5,on&(fr>=.6),on&(P>p100)&(R>s50),(S>=.1)&(S<.4)&(S>was),on&(a21<a63/3)&(a63>0),below,on&(a21>0)&(a63>0)&(a126>0),(~on)&(a5>.03)]
    age=np.zeros((len(r),N)); 
    for t in range(1,len(r)): age[t]=np.where(on[t],age[t-1]+1,0)
    K=[a21,a63,a126,S+a63*1e-3,a63/sd,-age,-sd,-a5,a21/sd,a126/sd]
    X=[np.zeros_like(on),S<.2,S<.4,R<s50,R<s20,P<p50,~up,R<s100]
    M=np.exp(lm); gate=(M>=sma(M[:,None],100)[:,0]); return r.astype(np.float64),m.values.astype(np.float64),np.array(E),np.array(K),np.array(X),gate
EN='everything|score 40%+|score 60%+|score 80%+|just turned on|on, dipped this week|on, at 3-month high|on, MACD just crossed up|on, and related topics on too|on, above its trend lines|warming up|on, resting this month|MACD crossed up below zero|on, rising at 1, 3 and 6 months|off but popping'.split('|')
KN='1-month lead|3-month lead|6-month lead|score|3-month lead for its swings|newest signal|calmest|biggest dip this week|1-month lead for its swings|6-month lead for its swings'.split('|')
XN='never by signal|score under 20%|score under 40%|falls behind SPY 50-day|falls behind SPY 20-day|price under 50-day|MACD crosses down|falls behind SPY 100-day'.split('|')
@njit(cache=True)
def sim(r,m,E,K,X,gate,b,slots,trail,mh,tp,idle,gt,keep,cost,out,inv,tr):
    """decide at close t, trade at close t+1, earn from t+2. out: daily return, tr: closed trades (n, wins vs market, sum extra, sum gain, days)"""
    T,N=r.shape; h=np.full(slots,-1); ent=np.zeros(slots); pk=np.zeros(slots); mk0=np.zeros(slots); age=np.zeros(slots); w=np.zeros(slots); 
    cM=1.0; q=0; cool=np.zeros(N)
    pend_s=np.zeros(slots,np.bool_); 
    want=np.full(slots,-1)
    for t in range(b-1,T):
        # today's return on what is held
        if t>=b:
            g=0.0; u=0.0
            for s in range(slots):
                if h[s]>=0:
                    x=r[t,h[s]]; g+=x/slots; u+=1.0/slots; ent[s]*=1+x; pk[s]=max(pk[s],ent[s]); mk0[s]*=1+m[t]; age[s]+=1
            g+=(1-u)*(m[t] if idle==1 else 0.0)
            # orders decided yesterday fill at today's close
            c=0.0
            for s in range(slots):
                if pend_s[s] and h[s]>=0:
                    tr[0]+=1; ex=ent[s]/mk0[s]-1; tr[1]+=1.0 if ent[s]-2*cost>mk0[s] else 0.0; tr[2]+=ent[s]-1-2*cost-(mk0[s]-1); tr[3]+=ent[s]-1-2*cost; tr[4]+=age[s]; tr[5]+=1.0 if ent[s]-1-2*cost>0 else 0.0; cool[h[s]]=t+5; h[s]=-1; c+=cost/slots
                pend_s[s]=False
            for s in range(slots):
                if want[s]>=0 and h[s]<0: h[s]=want[s]; ent[s]=1.0; pk[s]=1.0; mk0[s]=1.0; age[s]=0; c+=cost/slots
                want[s]=-1
            out[t]=g-c; inv[t]=u
        if t>=T-1: break
        # decide
        k=K[t]; ok=E[t]; nout=0
        thr=-1e18
        if keep>0:
            a=np.sort(k); thr=a[max(N-keep*slots,0)]
        for s in range(slots):
            if h[s]>=0:
                j=h[s]; z=X[t,j]
                if trail>0 and ent[s]<pk[s]*(1-trail): z=True
                if mh>0 and age[s]>=mh and not (ok[j]): z=True
                if mh<0 and age[s]>=-mh: z=True
                if tp>0 and ent[s]>=1+tp: z=True
                if keep>0 and k[j]<thr: z=True
                if gt==1 and not gate[t]: z=True
                pend_s[s]=z
        if gt==1 and not gate[t]: continue
        for s in range(slots):
            if h[s]<0 or pend_s[s]:
                bj=-1; bv=-1e18
                for j in range(N):
                    if ok[j] and k[j]>bv and cool[j]<=t:
                        taken=False
                        for q2 in range(slots):
                            if h[q2]==j or want[q2]==j: taken=True; break
                        if not taken: bv=k[j]; bj=j
                want[s]=bj
    return 0
SL=[3,5,8,12,20]; TR=[0,.08,.12,.18,.25]; MH=[0,-5,-10,-20,-40,-63]; TP=[0,.15,.3]; ID=[1,0]; GT=[0,1]; KE=[0,2,4]
def runrule(B,q,cost=.0015):
    """B: list of blocks; q: tuple of option numbers -> daily returns, average group, market, trades"""
    e,k,x,s,tr,mh,tp,idl,g,ke=q; R=[];A=[];Mk=[];TT=np.zeros(6);IV=[]
    for (r,m,E,K,X,gate,b) in B:
        o=np.zeros(len(r)); iv=np.zeros(len(r)); sim(r,m,E[e],K[k],X[x],gate,b,SL[s],TR[tr],MH[mh],TP[tp],ID[idl],GT[g],KE[ke],cost,o,iv,TT); R.append(o[b:]); Mk.append(m[b:]); IV.append(iv[b:]); A.append(r[b:].mean(1))
    return np.concatenate(R),np.concatenate(A),np.concatenate(Mk),TT,np.concatenate(IV)
def stats(o,a,m):
    y=252/len(o); ln=lambda v:np.log1p(np.clip(v,-.99,None)); g=lambda v:(np.exp(ln(v).sum()*y)-1)*100; c=np.exp(ln(o).cumsum()); dd=(c/np.maximum.accumulate(c)-1).min()*100; return g(o),g(a),g(m),dd,o.mean()/o.std()*252**.5
def drawrules(n,seed):
    rng=np.random.default_rng(seed); s=set()
    while len(s)<n:
        q=(int(rng.integers(15)),int(rng.integers(10)),int(rng.integers(8)),int(rng.integers(5)),int(rng.choice(5,p=[.4,.15,.15,.15,.15])),int(rng.choice(6,p=[.4,.12,.12,.12,.12,.12])),int(rng.choice(3,p=[.6,.2,.2])),int(rng.integers(2)),int(rng.choice(2,p=[.6,.4])),int(rng.choice(3,p=[.5,.25,.25])))
        if q[2]==0 and q[4]==0 and q[5]==0 and q[9]==0 and q[6]==0: continue
        s.add(q)
    return sorted(s)
