import warnings; warnings.filterwarnings('ignore')
from caps import *
R2={'cap30':R['cap30'],'cap50':R['cap50'],'none':R['none'],'trail15':R['trail15'],'trail15 after30':R['trail15 after30']}
ix=np.array(X.index); eras=[(1930,1950),(1950,1970),(1970,1990),(1990,2010),(2010,2027)]; out={k:[] for k in R2}; dd={k:[] for k in R2}
for sp in(5,8,12):
    for s0 in(130,151,172,193):
        for k,r in R2.items():
            p,m,tr=run(X,M,V,r,spots=sp,s0=s0); z=ix[s0:s0+len(p)]; e=[]
            for a,b in eras: q=np.where((z>=a*10000)&(z<b*10000))[0]; e.append(((p[q[-1]]/p[q[0]])/(m[q[-1]]/m[q[0]]))**(252/len(q))*100-100)
            e.append((p[-1]/p[0]/(m[-1]/m[0]))**(252/len(p))*100-100); out[k].append(e); dd[k].append((p/np.maximum.accumulate(p)-1).min()*100)
print('INDUSTRIES 1930-2025, points a year ahead of the market, average of 12 versions; eras then all years')
for k in R2: a=np.array(out[k]); print(f'{k:16s}',a.mean(0).round(1),'range',a[:,-1].min().round(1),a[:,-1].max().round(1),'worst drop',np.mean(dd[k]).round(0))
d=np.array(out['none'])[:,-1]-np.array(out['cap30'])[:,-1]; print('no cap better than cap30 in',(d>0).sum(),'of 12, by',d.mean().round(2),'a year')
