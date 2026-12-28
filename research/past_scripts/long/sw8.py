import os,sys; os.chdir('/home/claude/long'); sys.path[:0]=['/home/claude/long','/home/claude/ai-fund-tracker']
from sw3 import *; from sw6 import stag,v
q=v(s=3,x=2,p=2); B=BD['Your 100 topics'][0]; r,m,E,K,X,g,b=B; Y=k1[3]; names=list(Y.columns); idx=list(Y.index); X0,km,V,area,use=pickle.load(open('/tmp/v100.pkl','rb')); T=pd.read_pickle('KB_T.pkl')[0]; T.index=[int(d.replace('-','')) for d in T.index]; pr=T.reindex(idx).ffill(); vol=None
import json; Lm=json.load(open('/home/claude/topics/L.json')); cap=lambda t:float(Lm[t]['marketCap'] or 0) if t in Lm else 0
rT=T.pct_change(fill_method=None).clip(-.6,1.5).reindex(idx).fillna(0)
def run(pick,start,capn=None,slots=12,tp=.30,cost=.0015):
    """pick(topic,t)-> stocks to hold; topic scores decide everything; money split evenly between slots"""
    h={};cool={};c=1.;path=[];pend=[];want=[];tr=[]
    for t in range(start-1,len(idx)):
        if t>=start:
            z=0
            for j,o in h.items():
                x=rT.iloc[t][o['s']].mean(); z+=x/slots; o['v']*=1+x; o['tv']*=1+r[t,j]; o['m']*=1+m[t]; o['d']+=1
            z+=(1-len(h)/slots)*m[t]; co=0
            for j in pend: o=h.pop(j); tr.append((names[j],idx[o['b']],idx[t],o['v']-1,o['m']-1,o['d'],False)); cool[j]=t+5; co+=cost/slots
            for j in want: h[j]=dict(s=pick(j,t),v=1.,tv=1.,m=1.,d=0,b=t); co+=cost/slots
            path.append(z-co)
        if t==len(idx)-1: break
        pend=[j for j,o in h.items() if X[2][t,j] or (tp and o['tv']>=1+tp)]; free=slots-len(h)+len(pend); want=[]; ar={}
        for j in h:
            if j not in pend: ar[area[names[j]]]=ar.get(area[names[j]],0)+1
        for j in np.argsort(-K[3][t]):
            if len(want)>=free: break
            if E[9][t,j] and j not in h and cool.get(j,-1)<=t and (capn is None or ar.get(area[names[j]],0)<capn): want.append(j); ar[area[names[j]]]=ar.get(area[names[j]],0)+1
    for j,o in h.items(): tr.append((names[j],idx[o['b']],0,o['v']-1,o['m']-1,o['d'],True))
    p=np.array(path); w=np.cumprod(1+p); return (w[-1]-1)*100,(w/np.maximum.accumulate(w)-1).min()*100,tr
av=lambda j,t:[s for s in use[names[j]] if pd.notna(pr[s].iloc[max(t-63,0)])] or use[names[j]]
lead=lambda j,t,k,top:sorted(av(j,t),key=lambda s:-(pr[s].iloc[t]/pr[s].iloc[max(t-k,0)]))[:top]
P={'all main stocks':av,'3 strongest (3mo)':lambda j,t:lead(j,t,63,3),'2 strongest':lambda j,t:lead(j,t,63,2),'1 strongest':lambda j,t:lead(j,t,63,1),'3 weakest (3mo)':lambda j,t:sorted(av(j,t),key=lambda s:(pr[s].iloc[t]/pr[s].iloc[max(t-63,0)]))[:3],'3 biggest (size today)':lambda j,t:sorted(av(j,t),key=lambda s:-cap(s))[:3],'1 biggest':lambda j,t:sorted(av(j,t),key=lambda s:-cap(s))[:1]}
print('which stocks to buy inside the topic (avg of 8 start days)')
for k,f in P.items(): z=[run(f,b+o)[:2] for o in range(0,40,5)]; print(f'{k:26s} avg %.0f worst %.0f drop %.0f'%(np.mean([x[0] for x in z]),min(x[0] for x in z),np.mean([x[1] for x in z])))
for c_ in(2,3,4): z=[run(av,b+o,c_)[:2] for o in range(0,40,5)]; print('max',c_,'topics per area avg %.0f worst %.0f drop %.0f'%(np.mean([x[0] for x in z]),min(x[0] for x in z),np.mean([x[1] for x in z])))
R=[run(av,b+o) for o in range(0,40,5)]; tr=pd.DataFrame([t for x in R for t in x[2]],columns='g buy sell r m d open'.split()); print('trades: made money %.0f%%, beat SPY %.0f%%, avg gain %.1f vs SPY %.1f, winner avg %.1f loser avg %.1f, median days %.0f, per run %.0f'%((tr.r>0).mean()*100,(tr.r>tr.m).mean()*100,tr.r.mean()*100,tr.m.mean()*100,tr.r[tr.r>0].mean()*100,tr.r[tr.r<=0].mean()*100,tr.d.median(),len(tr)/8)); t3=tr[tr.buy>=20260701]; print('bought since July 2026: made money %.0f%% beat SPY %.0f%% avg %.1f vs %.1f n %d'%((t3.r>0).mean()*100,(t3.r>t3.m).mean()*100,t3.r.mean()*100,t3.m.mean()*100,len(t3)))
# after tax, long test
st,lt=.2825,.1925
for nm in('IND1 1930-76','IND2 1977-2025'):
    y=[]; 
    for Bk in BD[nm]: x,a,mm,_,_=runrule([Bk],q); y.append((np.prod(1+x)-1,np.prod(1+mm)-1))
    y=np.array(y); o=[]
    for i in range(0,len(y)-9):
        w=1.;c=0.
        for a_ in y[i:i+10,0]: gain=w*a_; tx=gain+c; c=min(tx,0); w+=gain-max(tx,0)*st
        s=1.;base=1.
        for a_ in y[i:i+10,1]: dv=.013*s; s=s*(1+a_)-dv*lt; base+=dv*(1-lt)
        s-=max(s-base,0)*lt; o.append((w**.1-1,s**.1-1))
    o=np.array(o)*100; print(nm,'10 years after tax: rule %.1f SPY-like %.1f, rule ahead in %.0f%% of windows'%(*o.mean(0),(o[:,0]>o[:,1]).mean()*100))
# today's list
t=len(idx)-1; print('as of',idx[t],'SPY above 100-day',bool(g[t])); L=[(names[j],area[names[j]],round(K[3][t,j],2),round(float(np.exp(K[1][t,j])-1)*100),use[names[j]][:6]) for j in np.argsort(-K[3][t]) if E[9][t,j]]; print(len(L)); [print(x) for x in L[:20]]
