from day import *
import warnings; warnings.filterwarnings('ignore')
st=list(range(START0,START0+190,10))
def ev(rule=None,buy=None,half=None):
    a=[sim(rule,s,buy_ok=buy) for s in st]; return np.array([[x['ret'],x['dd'],x['spy'],len(x['tr'])] for x in a])
def show(lab,e): print(f'{lab:52s} full {e[0,0]*100:5.0f}% | 2026 {e26(lab)} | avg of {len(st)} starts {e[:,0].mean()*100:5.0f}% (SPY {e[:,2].mean()*100:.0f}%) typical drop {e[:,1].mean()*100:.0f}% trades {e[0,3]:.0f}')
cur=[None,None]
def e26(l): return f"{sim(cur[0],days.index('2025-12-31'),buy_ok=cur[1])['ret']*100:4.0f}%"
def go(lab,rule=None,buy=None): cur[0],cur[1]=rule,buy; e=ev(rule,buy); show(lab,e); return e[:,0].mean()
SG={(w,s):sig('n',w,sel=s) for w in(7,14,30) for s in('all','big','stock sites')}
SC={c:sig(c,30) for c in CLS[1:]}
def news(key,x,after,tb=SG,mn=2): R,A,E=tb[key]; return lambda i,j,G,P,a:'news' if G>=after and R[i,j]>=x and (E[i,j]>=mn or A[i,j]>=6) else None
print('--- exits without news'); go('NOW: sell at +30%',cap(.3)); base=go('no cap, score only')
print('--- sell at a headline pileup, any gain / once up 30%+')
res=[]
for (w,s) in SG:
    for x in(1.5,2,3):
        for af in(0.,.3): res.append((go(f'{s} {w}d {x}x+ usual, once up {af:.0%}',news((w,s),x,af)),w,s,x,af))
for c_ in SC:
    for af in(0.,.3): go(f'{c_} stories 2x+ (30d), once up {af:.0%}',news(c_,2,af,SC,1))
r=np.array([z[0] for z in res]); print('news exits beating no cap:',(r>base).mean().round(2),'median',np.median(r).round(2),'best',r.max().round(2))
print('--- buying')
for lab,rl in(('cap30',cap(.3)),('no cap',None)):
    for w,s in((30,'all'),(30,'big'),(7,'big')):
        R,A,E=SG[w,s]; go(f'{lab}: only buy when quiet {s} {w}d (<1.2x)',rl,lambda i,j:R[i,j]<1.2); go(f'{lab}: skip pileups {s} {w}d (1.5x+)',rl,lambda i,j:R[i,j]<1.5); go(f'{lab}: only buy when loud {s} {w}d (1.2x+)',rl,lambda i,j:R[i,j]>=1.2)
# luck: give every topic another topic's news, keep the rule that looked best
b=max(res); print('best news exit',b); R0,A0,E0=SG[b[1],b[2]]; rng=np.random.default_rng(1); q=[]
for _ in range(150):
    p=rng.permutation(100); R,A,E=R0[:,p],A0[:,p],E0[:,p]; f_=lambda i,j,G,P,a:'news' if G>=b[4] and R[i,j]>=b[3] and (E[i,j]>=2 or A[i,j]>=6) else None; q.append(np.mean([sim(f_,s)['ret'] for s in st[::3]]))
R,A,E=R0,A0,E0; f_=news((b[1],b[2]),b[3],b[4]); me=np.mean([sim(f_,s)['ret'] for s in st[::3]]); print('real news',round(me,2),'random other topic\'s news: average',np.mean(q).round(2),'as good or better',np.mean(np.array(q)>=me).round(2))
