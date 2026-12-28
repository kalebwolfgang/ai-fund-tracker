exec(open('f3.py').read())
from collections import OrderedDict
yr=np.array([c[:4] for c in cal[A:Z+1]]); print(cal[A],cal[Z]); a0=b0=1; rows=[]
for Y in sorted(set(yr)):
    i=np.where(yr==Y)[0][-1]; a,b=p[i]/a0-1,base[i]/b0-1; seg=p[(yr==Y)]; sb=base[yr==Y]
    dd=lambda s,st:(np.r_[st,s]/np.maximum.accumulate(np.r_[st,s])-1).min()
    print(Y,'%.1f %.1f %+.1f | drop %.0f %.0f | 10k %d %d'%(a*100,b*100,(a-b)*100,dd(seg,a0)*100,dd(sb,b0)*100,p[i]*1e4,base[i]*1e4)); a0,b0=p[i],base[i]
