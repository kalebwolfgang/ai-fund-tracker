# double down on groups: evolve the best recipes, still 2020-23 only
from w2 import *
import copy
o=[]
for s in(1,2): o+=pickle.load(open(f'w2_{s}.pkl','rb'))
o.sort(key=lambda x:-x[1][1]); rng=np.random.default_rng(7)
print('top of the wide net')
for c,r in o[:8]: print('  extra %.1f IR %.2f drop %.0f n%d'%tuple(r),c['style'],[names_[i] for i in c['checks']],'base',c['basew'],'buy top',round(1-c['buyq'],2),'sell',c['sellq'],'cap',c['cap'],'trail',c['trail'],'hold',c['maxhold'],'spots',c['spots'],'mkt',names_[c['mkt']] if c['mkt']>=0 else '-')
def mut(c):
    c=copy.deepcopy(c); m=len(c['checks']); z=rng.integers(0,8)
    if z==0 and m>2: i=int(rng.integers(m)); c['checks'].pop(i); c['w'].pop(i); c['pairs']=[(a-(a>i),b-(b>i)) for a,b in c['pairs'] if i not in(a,b)] or [(0,1)]
    elif z==1 and m<12:
        q=[i for i in gi if i not in c['checks']]; c['checks'].append(int(rng.choice(q))); c['w'].append(float(rng.choice([1,2,3,4]))); 
        if rng.random()<.5: c['pairs'].append((int(rng.integers(m)),m))
    elif z==2: c['w'][int(rng.integers(m))]=float(rng.choice([1,2,3,4]))
    elif z==3: c['buyq']=float(rng.choice([.8,.85,.9,.93,.95,.97])); 
    elif z==4: c['sellq']=float(rng.choice([.1,.2,.3,.4,.5,.6]))
    elif z==5: k=str(rng.choice(['cap','trail','maxhold','spots'])); c[k]={'cap':[.2,.25,.3,.4,.5,9.],'trail':[.1,.12,.15,.2,.25,1.],'maxhold':[21,31,42,63,126,9999],'spots':[8,10,12,14,16]}[k][int(rng.integers(5))]
    elif z==6: c['style']=str(rng.choice(['equal','weights','combo','exp'])); c['bonus']=float(rng.choice([1,2,3])); c['basew']=float(rng.choice([0,.5,1,2,3]))
    else: c['mkt']=int(rng.choice(mk+[-1,-1,-1])); c['fits']=bool(rng.integers(2)); c['szp']=float(rng.choice([0,0,3]))
    return c
# score a recipe by its own IR and the IR of 6 neighbours, in both halves
mid=d2('2021-12-31')
def ir2(c):
    S=make(c); z=S[dev]; th=(np.quantile(z,c['buyq']),np.quantile(z,c['sellq'])); a=go(c,D0,mid,S=S,th=th)[0]; b=go(c,mid,D1,S=S,th=th)[0]; return min(a[1],b[1])+.3*(a[1]+b[1])/2,(a[1],b[1])
t=time.time(); pop=[(ir2(c)[0],c) for c,_ in o[:60]]; tried=0
while time.time()-t<330:
    pop.sort(key=lambda x:-x[0]); pop=pop[:30]; i=int(min(29,rng.exponential(9))); c=mut(pop[i][1]); s=ir2(c)[0]; tried+=1
    if s>pop[-1][0]: pop.append((s,c))
pop.sort(key=lambda x:-x[0]); fin=[]
for s,c in pop[:20]:
    nb_=[ir2(mut(c))[0] for _ in range(12)]; r=go(c,D0,D1,starts=(0,5,10,15))[0]; fin.append((np.median(nb_),s,c,r))
fin.sort(key=lambda x:-x[0]); pickle.dump(fin,open('w3a.pkl','wb')); print('tried',tried,'more')
for q,s,c,r in fin[:8]: print('neighbours %.2f own %.2f | extra %.1f IR %.2f drop %.0f n%d'%(q,s,*r),c['style'],[names_[i] for i in c['checks']],c['w'],'base',c['basew'],'buy',c['buyq'],'sell',c['sellq'],'cap',c['cap'],'trail',c['trail'],'hold',c['maxhold'],'spots',c['spots'],'mkt',names_[c['mkt']] if c['mkt']>=0 else '-')
