from us import *
import numpy as np,pickle
K,days,px,rs,*_=pickle.load(open('/tmp/now.pkl','rb')); Q=json.load(open('/home/claude/hold3/px.json')); W=json.load(open('/tmp/want.json'))
at={d:i for i,d in enumerate(days)}; n=len(days)
def ffill(a):
    idx=np.where(~np.isnan(a),np.arange(len(a)),0); np.maximum.accumulate(idx,out=idx); b=a[idx]; return b
PX={}; SUF={}
for i in range(len(S)):
    k=str(i)
    if k in Q and Q[k][3]:
        a=np.full(n,np.nan)
        for d,c in Q[k][3]:
            if d in at: a[at[d]]=c
        PX[i]=ffill(a); SUF[i]=Q[k][0].rsplit('.',1)[1] if '.' in Q[k][0] else 'US'
    elif k not in W and ussym(i) in px: PX[i]=ffill(px[ussym(i)]); SUF[i]='US'
if __name__=='__main__':
    print(len(PX),'of',len(S)); 
    print('no price',[(i,S[i]['ticker'],nm(S[i])) for i in range(len(S)) if i not in PX])
    # jumps
    for i,a in PX.items():
        r=a[1:]/a[:-1]; j=np.nanargmax(np.abs(np.log(r))) if np.isfinite(r).any() else None
        if j is not None and abs(np.log(r[j]))>1.1: print(i,S[i]['ticker'],nm(S[i]),days[j+1],round(r[j],2))
    def w(x): 
        x=re.sub(r'[^a-z0-9 ]',' ',x.lower()); return {q[:4] for q in x.split() if len(q)>2 and q not in('inc','corp','ltd','plc','the','group','holdings','company','limited','corporation')}
    for k,v in Q.items():
        if v[3] and v[2] and not w(v[2])&w(S[int(k)]['name']): print(k,S[int(k)]['ticker'],S[int(k)]['name'][:30],'|',v[0],v[2])
