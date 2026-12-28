from ssim import *
nm=pickle.load(open('cr.pkl','rb')); X=np.load('CR.npy',mmap_mode='r'); ls=np.log(SP); L=np.log(LV)
XR=np.load('XR.npy',mmap_mode='r'); fz=lambda k:np.nan_to_num(np.asarray(XR[:,:,nms.index(k)],np.float32))
SIG=(fz('l12_1')+fz('l126')+fz('g200'))/3; NEW=fz('drop21'); fa=fz('fact'); many=fa>=0
def fwd(h): x=np.full(L.shape,np.nan); x[:-h-1]=np.exp(L[h+1:]-L[1:-h])-np.exp(ls[h+1:]-ls[1:-h])[:,None]; return x
if __name__=='__main__':
    F21,F63=fwd(21),fwd(63); A=[(d2('2020-02-03'),d2('2023-12-29')),(d2('2023-12-29'),n)]
    rows=[]
    for pool,P in(('all',U),('widely owned',U&many)):
        for i,k in enumerate(nm+['OLD score']):
            x=np.asarray(X[i],np.float32) if i<len(nm) else SIG+NEW/2; x=pd.DataFrame(np.where(P,x,np.nan)).rank(axis=1,pct=True).values; o=[pool,k]
            for a,b in A:
                for F in(F21,F63):
                    y=np.where(P,F,np.nan)[a:b:5]; q=x[a:b:5]; av=np.nanmean(y,1); t=np.nanmean(np.where(q>.9,y,np.nan),1); d=(t-av); d=d[np.isfinite(d)]; o+=[d.mean()*100,(d>0).mean()*100]
                    if F is F63: o+=[np.nanmean(t)*100]
            rows.append(o)
    d=pd.DataFrame(rows,columns='pool sig a21 aw a63 aw63 aSPY b21 bw b63 bw63 bSPY'.split()); d.to_pickle('c2.pkl')
    d['both']=np.minimum(d.a63,d.b63)
    for p in('all','widely owned'): print(p); print(d[d.pool==p].sort_values('both',ascending=False).drop(columns='pool').round(1).to_string(index=False))
