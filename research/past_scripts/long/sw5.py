import os,sys; os.chdir('/home/claude/long'); sys.path[:0]=['/home/claude/long','/home/claude/ai-fund-tracker']
from sw3 import *
import json
SHv=dict(zip(BD,['I1','I2','SP','NQ','BL','T100']))
def line(lab,q,cost=.0015):
    o=[]
    for nm,B in BD.items():
        r,a,m,tt,iv=runrule(B,q,cost); s=stats(r,a,m); y=len(r)/252; o.append(f"{SHv[nm]} {s[0]:.1f} v {s[2]:.1f}/{s[1]:.1f} dd{s[3]:.0f} n{tt[0]/y:.0f} w{tt[1]/max(tt[0],1)*100:.0f} d{tt[4]/max(tt[0],1):.0f}")
    print(f'{lab:46s}',' | '.join(o))
print('rule yearly v market/avg group, worst drop, trades a year, % beating market, days held')
b=(2,3,1,2,0,0,0,0,0,0)
line('PLAIN: 60+, rank score, 8, sell<20',b)
v=lambda **k:tuple({**dict(zip('eKxstmpigk',b)),**k}[c] for c in 'eKxstmpigk')
for lab,k in {'3 slots':dict(s=0),'5 slots':dict(s=1),'12 slots':dict(s=3),'20 slots':dict(s=4),'on 40+':dict(e=1),'80+':dict(e=3),'above trend lines':dict(e=9),'rising 1,3,6':dict(e=13),'at 3mo high':dict(e=6),'dipped this week':dict(e=5),'resting':dict(e=11),'just turned on':dict(e=4),'sell<40':dict(x=2),'sell behind SPY 100d':dict(x=7),'sell behind SPY 50d':dict(x=3),'rank 3mo':dict(K=1),'rank 6mo':dict(K=2),'stop 8%':dict(t=1),'stop 12%':dict(t=2),'stop 18%':dict(t=3),'stop 25%':dict(t=4),'take 15%':dict(p=1),'take 30%':dict(p=2),'max 10 days':dict(m=2),'max 20 days':dict(m=3),'max 40 days':dict(m=4),'max 63 days':dict(m=5),'only SPY>100d':dict(g=1),'only SPY>100d, cash':dict(g=1,i=1),'cash idle':dict(i=1),'trend lines, sell<40':dict(e=9,x=2),'trend lines, 5, sell<40':dict(e=9,x=2,s=1),'rising, sell<40':dict(e=13,x=2)}.items(): line(lab,v(**k))
line('PLAIN, double costs',b,.003); line('PLAIN 5 slots double cost',v(s=1),.003)
# decades
q=v(s=1)
for nm in('IND1 1930-76','IND2 1977-2025','SP groups 1987-2015','Nasdaq groups 2019-23'):
    for lab,qq in(('8',b),('5',q)):
        yrs=[]; 
        for i,Bk in enumerate(BD[nm]):
            r,a,m,_,_=runrule([Bk],qq); yrs.append((np.prod(1+r)-1,np.prod(1+m)-1,np.prod(1+a)-1))
        Y=np.array(yrs); print(nm,lab,'years beating market %d of %d, beating avg group %d'%((Y[:,0]>Y[:,1]).sum(),len(Y),(Y[:,0]>Y[:,2]).sum()),'by thirds extra',[round((x[:,0]-x[:,1]).mean()*100,1) for x in np.array_split(Y,3)])
