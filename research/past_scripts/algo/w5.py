import w3; from w3 import *
def rob(e,x=None,**k):
    L=[stS(e,x,K=K,**k) for K in(25,40,60)]; return {a:np.mean([l[a] for l in L]) for a in L[0]}
def show(nm,s): print(f"{nm:52} 20-23 {s['x1']:+5.1f} 24-26 {s['x2']:+5.1f} | drop {s['dd']:.0f} | trades/yr {s['yr']:.0f} win {s['win']:.0f}% made 10%+ {s['p10']:.0f}% avg {s['avg']:+.1f}% (vs SPY {s['vs']:+.1f}) {s['days']:.0f} days",flush=True)
top=np.where(ok&(q>.9),q,0)
show('best stocks, hold 6mo',rob(top,maxd=126))
for k in(1,2,3):
    e=topn(ok&(q>.8),q,k)
    show(f'at most {k} new per wave a day, hold 6mo',rob(e,maxd=126)); show(f'  same, sell at +10',rob(e,tgt=.1,maxd=126))
hot=topn((g['r63']>.10)&ok&(q>.8),q,2); show('only waves up 10%+ in 3mo, best 2, hold 6mo',rob(hot,maxd=126)); show('  same, sell at +10',rob(hot,tgt=.1,maxd=126))
show('  same, hold 6mo, stop at -10',rob(hot,stop=.1,maxd=126)); show('best stocks, hold 6mo, stop at -10',rob(top,stop=.1,maxd=126)); show('best stocks, hold 6mo, stop at -20',rob(top,stop=.2,maxd=126)); show('best stocks, hold 6mo, double cost',rob(top,maxd=126,cost=.003)); show('best stocks, hold 9mo',rob(top,maxd=189)); show('best stocks, hold 4mo',rob(top,maxd=84))
# half sold at +10, half held
for nm,e in(('best stocks',top),('hot waves',hot)):
    for T in SPLIT:
        a=np.mean([.5*simS(e,None,T,K=K,tgt=.1,maxd=126)[0]+.5*simS(e,None,T,K=K,maxd=126)[0] for K in(25,40,60)],0); print(nm,'half sold at +10: ahead of SPY a year %+.1f'%(ann(a)-ann(SP[T[0]:T[1]+1]/SP[T[0]])),end='  ')
print(); T=(d2('2025-12-31'),n-1); sp=SP[T[1]]/SP[T[0]]-1
for nm,e,k in(('best stocks hold 6mo',top,dict(maxd=126)),('best stocks +10 else 6mo',top,dict(tgt=.1,maxd=126)),('hot waves hold 6mo',hot,dict(maxd=126)),('hot waves +10',hot,dict(tgt=.1,maxd=126))):
    v=[simS(e,None,(T[0]+s,T[1]),K=K,**k)[0][-1]-SP[T[1]]/SP[T[0]+s] for K in(25,40,60) for s in(0,10,20)]; print('2026 only',nm,'vs SPY %+.1f pts (range %+.0f to %+.0f)'%(np.mean(v)*100,min(v)*100,max(v)*100))
# waves caught: groups that rose 30%+ within 3 months from a low. does the rule own one of its stocks, and what did it make?
p,tr=simS(top,None,ALL,K=40,maxd=126); fut=np.full((m,n),np.nan); fut[:,:-63]=lv[:,63:]/lv[:,:-63]-1; tot=c1=c2=0
for j in range(m):
    a=max(q0[vt[j]],ALL[0]); b=min(end[vt[j]],n-64); 
    if b<=a: continue
    t=a+int(np.nanargmax(fut[j,a:b]))
    if fut[j,t]<.3: continue
    tot+=1; mm={jof[x] for x in ms[j] if x in jof}; z_=[r for r in tr if int(r[0]) in mm and r[1]<=t+63 and r[2]>t]; c1+=bool(z_); c2+=any(r[3]>=.1 for r in z_)
print(f'waves of 30%+ in 3 months: {tot}; owned at least one of its stocks in {c1/tot:.0%}; made 10%+ on one in {c2/tot:.0%}')
nm=[sy[i] for i in S]
for s in('RCL','NCLH','VIK','CCL'):
    if s in nm: i=nm.index(s); print(s,[(cal[t][5:],int(q[i,t]*100),'%+.0f%%'%(s63[i,t]*100)) for t in range(n-66,n,13)],'managers ok',bool(big[-1,i]))
# simple rule on cruise: buy when up 15% in 3mo
L=np.cumprod(1+RR[:,[si[s] for s in('RCL','NCLH','VIK')]].mean(1)); r3=L[63:]/L[:-63]-1; c=[t for t in range(n-60,n) if r3[t-63]>.15]; print('cruise trio first up 15% in 3 months on',cal[c[0]] if c else None,'gain since %+.0f%%'%((L[-1]/L[min(c[0]+1,n-1)]-1)*100) if c else '', 'first up 10%:',next((cal[t]+' gain since %+.0f%%'%((L[-1]/L[min(t+1,n-1)]-1)*100) for t in range(n-60,n) if r3[t-63]>.10),None))
print('own now:',[nm[int(r[0])] for r in tr if r[5]==9])
