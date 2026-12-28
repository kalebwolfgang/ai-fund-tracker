import io,contextlib
from owned import *
for st in('2025-07-15','2026-01-02'):
    i=days.index(st); print(st,'SPY %.1f QQQ %.1f'%tuple((b[s][ready]/b[s][i]-1)*100 for s in('SPY','QQQ')))
    for l in(1,2,3,5,8,12):
        a=ours(st,least=l); z=[]
        for ng in(50,70,90,110,140):
            try: z.append(blind(st,ng,['topic'],l))
            except Exception as e: pass
        print(' held by',l,'+ theme funds: our topics plan %.0f drop %.0f all equally %.0f (%d topics)'%(a[1],a[2],a[3],a[0]),'| computer groups plan',[round(x[3]) for x in z],'avg %.0f drop %.0f equally %.0f stocks %d'%(np.mean([x[3] for x in z]),np.mean([x[4] for x in z]),np.mean([x[5] for x in z]),z[0][0]) if z else '',flush=True)
