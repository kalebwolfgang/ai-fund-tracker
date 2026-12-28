from new import *
import numpy as np,pandas as pd; sys.path.insert(0,'/home/claude/long'); from y26 import T as TR,days,b,ready,sr
G={'Smart home and security':'ALRM ARLO NSSC ADT REZI ADIG SMRT','Gadgets':'GRMN SONO GPRO ZEPP OWLT VUZI ARLO LOGI CRSR HPQ','Biofuels':'GEVO GPRE DAR ANDE','Eye drugs':'KOD LENZ TARS SGP BLTE','Rare disease drugs':'BBIO AGIO ETON XFOR ZVRA SPRB','Schools':'LAUR TAL DUOL','Drug royalties':'HALO LGND INVA','Leisure gear':'MCFT GRMN SWBI HAS MAT','Water? base cyber':'PANW FTNT CRWD ZS'}
al={x for v in G.values() for x in v.split()}; lv=TR.levels(al); g=TR.grid(lv,days); E={}
for s,a in g.items():
    f=TR._filled(a); r=np.r_[0,f[1:]/f[:-1]-1][1:ready+1]; E[s]=np.clip(np.where(np.isfinite(r),r-sr[1:ready+1],np.nan),-.3,.3)
C=pd.DataFrame(E).corr(min_periods=60)
for k,v in G.items():
    m=[x for x in v.split() if x in C.index]; c=C.loc[m,m].values; print(k,m,round(np.nanmean(c[np.triu_indices(len(m),1)]),3))
