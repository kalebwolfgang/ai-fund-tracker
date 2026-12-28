exec(open('f3.py').read())
import json
np.savez('final.npz',p=p,base=base,cal=np.array(cal[A:Z+1])); mk=np.array([c[:7] for c in cal[A:Z+1]]); s=pd.Series(p).groupby(mk).last(); b=pd.Series(base).groupby(mk).last()
a=s/s.shift(1).fillna(1)-1; c=b/b.shift(1).fillna(1)-1; d=a-c
print(json.dumps({k:[round(a[k]*100,1),round(c[k]*100,1)] for k in a.index}))
print(len(a),'up',(a>0).sum(),'spy up',(c>0).sum(),'beat',(d>0).sum(),'avg %.2f %.2f med %.2f %.2f'%(a.mean()*100,c.mean()*100,a.median()*100,c.median()*100)); print('best',a.nlargest(3),'worst',a.nsmallest(3),'spy worst',c.nsmallest(3),'gap best',d.nlargest(3),'gap worst',d.nsmallest(3))
run=mx_=0
for x in d: run=run+1 if x<0 else 0; mx_=max(mx_,run)
print('longest losing to spy',mx_, 'spy down months',(c<0).sum(),'we beat in those',(d[c<0]>0).sum(),'avg cond',a[c<0].mean(),c[c<0].mean(), 'up months',a[c>0].mean(),c[c>0].mean(), 'check',(1+a).prod(),p[-1])
