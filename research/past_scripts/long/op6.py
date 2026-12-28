import pickle,pandas as pd,numpy as np,os,sys
os.chdir('/home/claude/long'); 
def ev(X,m,lab,up=1.0,dn=.40,gap=250):
    P=(1+X.fillna(0)).cumprod().where(X.notna()); Mk=(1+m).cumprod(); o=[]
    for g in X:
        p=P[g].dropna(); 
        if len(p)<500: continue
        v=p.values; mk=Mk.reindex(p.index).values; hi=pd.Series(v).rolling(500,min_periods=250).max().values; last=-9999; ma=pd.Series(v).rolling(200).mean().values
        rat=v/mk; rma=pd.Series(rat).rolling(100).mean().values
        for i in range(500,len(v)):
            if i-last<gap: continue
            a=max(0,i-250); pk=a+int(np.argmax(v[a:i+1])); 
            if pk<250: continue
            ran=v[pk]/v[pk-250:pk+1].min()-1; low=v[pk:i+1].min()/v[pk]-1; now=v[i]/v[pk]-1
            if ran>=up and low<=-dn and now<=-.35 and v[i]/v[pk:i+1].min()-1>=.10 and v[i]<ma[i] and i-pk>=80:
                f=lambda k:(v[i+k]/v[i]-1,mk[i+k]/mk[i]-1) if i+k<len(v) else (np.nan,np.nan); a6,a12=f(126),f(252)
                # wait for the line: next time ratio goes above its 100-day and stays there that day
                j=next((q for q in range(i,len(v)) if rat[q]>rma[q]),None); w=(v[j+126]/v[j]-1-(mk[j+126]/mk[j]-1)) if j and j+126<len(v) else np.nan
                nh=next((q-i for q in range(i,len(v)) if v[q]>=v[pk]),None)
                o.append((g,p.index[i],round(ran*100),round(now*100),a6[0]*100,(a6[0]-a6[1])*100,a12[0]*100,(a12[0]-a12[1])*100,(j-i) if j else None,w*100,nh/250 if nh else None)); last=i
    D=pd.DataFrame(o,columns='grp day ran now r6 x6 r12 x12 wait xw yrs_to_high'.split()); print('\n##',lab,'events',len(D),'groups',D.grp.nunique(),'years',D.day.astype(str).str[:4].nunique())
    if len(D): 
        for c in('r6','x6','r12','x12','xw'): s=D[c].dropna(); print(c,'n',len(s),'avg %.0f median %.0f up %d'%(s.mean(),s.median(),(s>0).sum()))
        print('got back to old high within 1yr %d, 2yr %d, 5yr %d, of %d'%((D.yrs_to_high<=1).sum(),(D.yrs_to_high<=2).sum(),(D.yrs_to_high<=5).sum(),len(D))); print(D.round(0).to_string() if len(D)<45 else '')
    return D
A=pickle.load(open('A.pkl','rb')); X=A[0]; m=A[1].copy(); m.index=X.index; ev(X,m,'49 INDUSTRIES 1926-2025')
src=open('ex.py').read(); exec(src.split("def exam")[0].split("class Bed")[0])
D=ev(X,m,'again'); D['y']=D.day.astype(str).str[:4].astype(int); q=D[D.y>=1950]; print('since 1950: n',len(q),'x12 up',(q.x12>0).sum(),'of',q.x12.notna().sum(),'median %.0f avg %.0f'%(q.x12.median(),q.x12.mean()),'x6 up',(q.x6>0).sum(),'median %.0f'%q.x6.median(),'r12 up',(q.r12>0).sum(),'xw up',(q.xw>0).sum(),'median %.0f'%q.xw.median(),'high 1yr',(q.yrs_to_high<=1).sum(),'5yr',(q.yrs_to_high<=5).sum()); print(q[['grp','day','ran','now','r12','x12','xw','yrs_to_high']].round(1).to_string()); base=[]
try: print(r.shape,r.index[[0,-1]].tolist()); D=ev(r,mm,'THEME FUNDS',up=.8,dn=.35)
except Exception as e: print('theme',e)
