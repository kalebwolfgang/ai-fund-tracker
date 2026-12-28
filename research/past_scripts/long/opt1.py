"""The swing plan's own trades, replayed with calls and covered calls priced by Black-Scholes."""
import os,sys; os.chdir('/home/claude/long'); sys.path[:0]=['/home/claude/long','/home/claude/ai-fund-tracker']
from sw3 import *
from scipy.special import ndtr,ndtri
RF=.035; DT=1/252
def bs(S,K,T,v):
    T=np.maximum(T,1e-9); s=v*np.sqrt(T); d=(np.log(S/K)+RF*T)/s+s/2; return S*ndtr(d)-K*np.exp(-RF*T)*ndtr(d-s),ndtr(d)
def strike(S,T,v,delta): s=v*np.sqrt(T); return S*np.exp(-(ndtri(delta)*s)+RF*T+s*s/2)
def longcall(P,iv,delta,mult,months=4,ba=.03,spend=None):
    """value path of $1: calls for `mult` times the stock's daily move (or `spend` of the money), the rest in cash; rolled with a month left"""
    n=len(P); out=np.empty(n); T0=months*21; T=T0; v=1.
    def opn(t,v):
        K=strike(P[t],T0*DT,iv[t],delta); c,d=bs(P[t],K,T0*DT,iv[t]); q=(v*mult/(d*P[t])) if spend is None else v*spend/(c*(1+ba)); q=min(q,v/(c*(1+ba))); return K,q,v-q*c*(1+ba)
    K,q,cash=opn(0,1.); out[0]=1.
    for t in range(1,n):
        T-=1; cash*=1+RF*DT; c,_=bs(P[t],K,T*DT,iv[t]); out[t]=cash+q*c
        if t==n-1: out[t]=cash+q*c*(1-ba)
        elif T<=21: v=cash+q*c*(1-ba); T=T0; K,q,cash=opn(t,max(v,1e-9))
    return out
def covered(P,iv,delta,ba=.03):
    n=len(P); out=np.empty(n); out[0]=1.; v=1.; T=21; K=strike(P[0],T*DT,iv[0],delta); c0=bs(P[0],K,T*DT,iv[0])[0]; q=v/P[0]; cash=q*c0*(1-ba)
    for t in range(1,n):
        T-=1; c=bs(P[t],K,T*DT,iv[t])[0] if T>0 else max(P[t]-K,0); out[t]=q*P[t]+cash-q*c*(1+(ba if t==n-1 and T>0 else 0))
        if T==0 and t<n-1: v=out[t]; T=21; K=strike(P[t],T*DT,iv[t],delta); c0=bs(P[t],K,T*DT,iv[t])[0]; q=v/P[t]; cash=q*c0*(1-ba)
    return out
ST={'stock':lambda P,v,b:P/P[0]*1.,'covered call, 30 delta':lambda P,v,b:covered(P,v,.3,b),'covered call, at the price':lambda P,v,b:covered(P,v,.5,b),
 'calls 80 delta, same exposure':lambda P,v,b:longcall(P,v,.8,1,ba=b),'calls at the price, same exposure':lambda P,v,b:longcall(P,v,.5,1,ba=b),'calls at the price, 2x exposure':lambda P,v,b:longcall(P,v,.5,2,ba=b),
 'far calls 25 delta, 10% of spot':lambda P,v,b:longcall(P,v,.25,1,ba=b,spend=.10),'all in, 80 delta':lambda P,v,b:longcall(P,v,.8,1,ba=b,spend=1),'all in, at the price':lambda P,v,b:longcall(P,v,.5,1,ba=b,spend=1)}
def ivol(R,mk):
    d=pd.DataFrame(np.log1p(np.nan_to_num(R))); a=d.rolling(21,min_periods=15).std(); b=d.rolling(126,min_periods=60).std(); return np.clip(((a+b)/2*252**.5*mk).bfill().values,.08,2.5)
def events(E,K,X,Pt,start,area=None,take=.30,spots=12,end=None):
    """list of (topic,t0,t1 or None): decided at t, traded at t+1, same as the live account"""
    end=end or len(Pt); held={}; cool={}; ev=[]; 
    for t in range(start-1,end-1):
        out=[g for g,o in held.items() if o<=t and (not K[t,g] or Pt[t,g]/Pt[o,g]-1>=take)]
        for g in out: ev.append((g,held.pop(g),t+1)); cool[g]=t+1
        if len(held)<spots:
            c=[g for g in np.argsort(-X[t],kind='stable') if E[t,g] and g not in held and t+1-cool.get(g,-99)>5]
            for g in c:
                if len(held)>=spots: break
                if area is not None and sum(area[h]==area[g] for h in held)>=4: continue
                held[g]=t+1
    return ev+[(g,o,None) for g,o in held.items()]
def account(ev,start,end,mk,path,spots=12,cost=0):
    """path(g,a,b)->value path of $1. Spots with nothing in them sit in the market fund."""
    M=np.cumprod(1+mk); tot=np.zeros(end-start); free=[(start,1.)]*spots; res=[]; seg=[]
    for g,a,b in sorted(ev,key=lambda e:e[1]):
        e=b if b is not None else end-1
        if e<=a: continue
        # the spot that has been free the longest before a
        i=min((i for i,(t,_) in enumerate(free) if t<=a),key=lambda i:free[i][0]); t0,v=free[i]
        tot[t0-start:a-start]+=v*M[t0:a]/M[t0]; v*=M[a]/M[t0]; p=path(g,a,e); tot[a-start:e-start]+=v*p[:-1]; res.append((g,a,e,p[-1]-1,M[e]/M[a]-1,b is not None)); free[i]=(e,v*p[-1])
    for t0,v in free: tot[t0-start:]+=v*M[t0:end]/M[t0]
    return tot/spots,res
