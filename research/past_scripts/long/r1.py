import numpy as np,pandas as pd,pickle,ctypes,itertools,time
A=pickle.load(open('A.pkl','rb')); X,m=A[0],A[1]; m=pd.Series(m.values,X.index); E=pickle.load(open('E.pkl','rb')); spy=E.SPY.pct_change().dropna(); spy.index=[int(str(d)[:10].replace('-','')) for d in spy.index]
K,_,_,_=pickle.load(open('CAT.pkl','rb')); 
def feats(m,X):
    M=(1+m.fillna(0)).cumprod(); P=(1+X.fillna(0)).cumprod().where(X.notna()); ma=lambda Z,k:Z.rolling(k,min_periods=k).mean(); c={}
    off=M/M.rolling(252,min_periods=126).max()-1; r=lambda k:M/M.shift(k)-1; rec=lambda b,k:b.rolling(k,min_periods=1).max()>0; v=m.rolling(21).std(); vm=v.rolling(252,min_periods=126).median(); vp=v.rolling(42,min_periods=10).max()
    b50=(P>ma(P,50)).where(ma(P,50).notna()).mean(axis=1); b200=(P>ma(P,200)).where(ma(P,200).notna()).mean(axis=1); b20=(P>ma(P,20)).where(ma(P,20).notna()).mean(axis=1); upd=(X>0).where(X.notna()).mean(axis=1); lo=(P<=P.rolling(252,min_periods=200).min()).mean(axis=1); hi=(P>=P.rolling(252,min_periods=200).max()).mean(axis=1)
    for q in(5,10,15,20): c[f'{q}%+ below 1yr high']=off<-q/100; c[f'was {q}%+ below high in past 2mo']=rec(off<-q/100,42)
    c['within 3% of high']=off>-.03
    for k,a in((5,.03),(5,.05),(10,.05),(10,.08),(21,.08),(21,.12)): c[f'up {a*100:.0f}%+ in {k}d']=r(k)>a
    for k,a in((5,.05),(10,.07),(21,.10),(63,.15)): c[f'down {a*100:.0f}%+ in {k}d']=r(k)<-a; c[f'fell {a*100:.0f}%+ in {k}d, sometime in past 2mo']=rec(r(k)<-a,42)
    c['above 200d']=M>ma(M,200); c['below 200d']=M<ma(M,200); c['above 50d']=M>ma(M,50); c['below 50d']=M<ma(M,50); c['crossed above 50d in 5d']=(M>ma(M,50))&(M.shift(5)<ma(M,50).shift(5)); c['crossed above 200d in 10d']=(M>ma(M,200))&(M.shift(10)<ma(M,200).shift(10)); c['50d above 200d']=ma(M,50)>ma(M,200)
    c['big up day 2.5%+ in past 10d']=rec(m>.025,10); c['two big up days in 10d']=(m>.02).rolling(10).sum()>=2; c['panic day -3% in past month']=rec(m<-.03,21); c['no 2% drop in 2mo']=~rec(m<-.02,42)
    c['washed out: <15% of groups above 50d in past month']=rec(b50<.15,21); c['<10% of groups above 200d in past 3mo']=rec(b200<.10,63); c['thrust: 85%+ of groups above 50d']=b50>.85; c['thrust: 90%+ of groups above 20d']=b20>.9; c['thrust from washout: 20d <15% to >85% within 15d']=(b20>.85)&rec(b20<.15,15); c['nearly everything up (90%+) 2+ days in 10']=(upd>.9).rolling(10).sum()>=2; c['nearly everything up (90%+) 4+ days in 10']=(upd>.9).rolling(10).sum()>=4; c['nearly everything down 3+ days in 10']=(upd<.1).rolling(10).sum()>=3; c['25%+ of groups at 1yr low in past month']=rec(lo>.25,21); c['20%+ of groups at 1yr high']=hi>.2
    c['fear: swings 2x normal in past 2mo']=rec(v>2*vm,42); c['fear fading: swings 30% off peak']=v<.7*vp; c['calm: swings below normal']=v<vm
    mo=pd.Series(m.index//100%100,m.index); c['Oct to Dec']=mo.isin([10,11,12]); c['Nov to Apr']=mo.isin([11,12,1,2,3,4]); c['up over 1yr']=r(252)>0; c['down over 1yr']=r(252)<0; c['down over 6mo']=r(126)<0
    return {k:v.fillna(False).values.astype(bool) for k,v in c.items()},M,P
L=ctypes.CDLL('./rare.so'); pt=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def run(C,rules,H,f,typ,era,NE,start=300):
    D=C.shape[1]; W=(D+63)//64; B=np.zeros((len(C),W*64),bool); B[:,:D]=C; B=np.packbits(B,axis=1,bitorder='little').view(np.uint64).copy(); r=np.ascontiguousarray(np.array(rules,np.int32)); o=np.zeros((len(r),NE,5),np.float32)
    L.rare(D,W,pt(B),len(r),pt(r),H,pt(f.astype(np.float32)),pt(typ.astype(np.float32)),pt(era.astype(np.int32)),NE,pt(o),start); return o
if __name__=='__main__':
    c,M,P=feats(m,X); n=list(c); C=np.stack([c[k] for k in n]); D=len(m); idx=m.index.values; era=np.where(idx<19770101,0,1); print(len(n),'conditions',D)
    rules=[tuple(q)+(-1,)*(4-len(q)) for k in(1,2,3,4) for q in itertools.combinations(range(len(n)),k)]; print('rules',len(rules)); lm=np.log(M.values); T={}
    for H in(21,63,126,252):
        f=np.full(D,np.nan); f[:D-H-1]=np.exp(lm[H+1:]-lm[1:D-H])-1; typ=np.where(era==0,np.nanmedian(f[era==0]),np.nanmedian(f[era==1])); base=[np.nanmean(f[era==e]>0) for e in(0,1)]; t=time.time(); o=run(C,rules,H,f,typ,era,2); N,win=o[:,:,0],o[:,:,1]; hr=win/np.maximum(N,1)
        print(f'\nHOLD {H}d: market up {base[0]*100:.0f}% / {base[1]*100:.0f}% of the time normally | sec {time.time()-t:.0f}')
        for tr,te,lab in((0,1,'picked on 1927-76, tested on 1977-2025'),(1,0,'picked on 1977-2025, tested on 1927-76')):
            ok=N[:,tr]>=12; lb=(win[:,tr]+2)/(N[:,tr]+4)-1.0*np.sqrt(np.maximum((win[:,tr]+2)/(N[:,tr]+4)*(1-(win[:,tr]+2)/(N[:,tr]+4)),1e-9)/(N[:,tr]+4)); s=np.where(ok,lb,-1); top=np.argsort(-s)[:300]; q=N[top,te]>=5
            print(' ',lab,'top 300: hit in-sample %.0f%% -> unseen %.0f%% (normal %.0f%%), avg gain unseen %.1f%% vs normal %.1f%%'%(win[top,tr].sum()/N[top,tr].sum()*100,win[top,te].sum()/N[top,te].sum()*100,base[te]*100,o[top,te,2].sum()/N[top,te].sum()*100,np.nanmean(f[era==te])*100))
        tot=N.sum(1); tw=win.sum(1); both=(N.min(1)>=6)&(hr.min(1)>=.9); print('  rules hitting 90%+ in BOTH halves with 6+ trades each:',both.sum()); s=np.where(both,tw/tot-.6/np.sqrt(tot)+ (o[:,:,2].sum(1)/np.maximum(tot,1)),-9)
        seen=set(); j=0
        for i in np.argsort(-np.where(both,(tw+1)/(tot+2)*1.0+.15*np.log(tot)/5,-9)):
            if not both[i] or j>=7: break
            key=(int(tw[i]),int(tot[i])); 
            if key in seen: continue
            seen.add(key); j+=1; print(f'    {int(tw[i])}/{int(tot[i])} ({int(win[i,0])}/{int(N[i,0])}, {int(win[i,1])}/{int(N[i,1])}) avg {o[i,:,2].sum()/tot[i]*100:.1f}% worst {o[i,:,3].min()*100:.0f}% beat typical {o[i,:,4].sum()/tot[i]*100:.0f}% :',' + '.join(n[k] for k in rules[i] if k>=0))
        T[H]=(o,base)
        # luck: slide the returns against the signals
        rng=np.random.default_rng(1); cnt=[]
        sub=[rules[i] for i in np.where(tot>=12)[0][::7]]; real=both[np.where(tot>=12)[0][::7]].sum()
        for _ in range(12):
            z=np.roll(f,int(rng.integers(2000,D-2000))); oo=run(C,sub,H,z,typ,era,2); h2=oo[:,:,1]/np.maximum(oo[:,:,0],1); cnt.append(int(((oo[:,:,0].min(1)>=6)&(h2.min(1)>=.9)).sum()))
        print('  luck check (1 in 7 rules): real',int(real),'scrambled',sorted(cnt))
    pickle.dump((n,rules,T),open('R1.pkl','wb'))
