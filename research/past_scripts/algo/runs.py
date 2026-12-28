import pickle,numpy as np,pandas as pd
B=pickle.load(open('/tmp/swb.pkl','rb')); I=sorted([x for x in B if x[0]=='IND'],key=lambda x:x[1]); cols=list(I[-1][3].columns); d=pickle.load(open('old_IND.pkl','rb')); c=np.array(d['cal']); i0=np.searchsorted(c,19981001); LV=d['LV'][i0:]; SP=d['SP'][i0:]; c=c[i0:]; S=d['F']['score'][:,i0:]
yr=c//10000; Y=range(2000,2026); T={}
for j,k in enumerate(cols): T[k]=[ (LV[yr==y,j][-1]/LV[np.where(yr==y)[0][0]-1,j]-1)*100 for y in Y]
m=[(SP[yr==y][-1]/SP[np.where(yr==y)[0][0]-1]-1)*100 for y in Y]; T=pd.DataFrame(T,index=Y).T; print(pd.DataFrame([m],columns=Y).round(0).astype(int).to_string())
L=T-np.array(m)
print('top 4 each year'); 
for y in Y: s=T[y].sort_values(ascending=False); print(y,'mkt %.0f'%m[y-2000],[(k,round(v)) for k,v in s.head(5).items()])
# runs: turn when the lead gives back 25%
out=[]
for j,k in enumerate(cols):
    l=np.log(LV[:,j]/SP); lo=hi=0; up=True; st=0
    lo=0; hi=0; mode=1
    for t in range(1,len(l)):
        if mode==1:
            if l[t]>l[hi]: hi=t
            elif l[hi]-l[t]>.25:
                if l[hi]-l[lo]>.45: out.append((k,lo,hi))
                mode=0; lo=t
        else:
            if l[t]<l[lo]: lo=t
            elif l[t]-l[lo]>.25: mode=1; hi=t
    if mode==1 and l[hi]-l[lo]>.45: out.append((k,lo,hi))
R=[]
for k,a,b in out:
    j=cols.index(k); e=min(b+252,len(c)-1); R.append((k,c[a],c[b],(LV[b,j]/LV[a,j]-1)*100,(SP[b]/SP[a]-1)*100,(LV[e,j]/LV[b,j]/(SP[e]/SP[b])-1)*100,(S[j,a:b+1]>=.6).mean()*100))
print(pd.DataFrame(R,columns='ind start end gain mkt after score60'.split()).round(0).sort_values('start').to_string())
