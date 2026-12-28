from build import *
import sys; sys.path.insert(0,'/home/claude/ai-fund-tracker'); import os; os.chdir('/home/claude/ai-fund-tracker')
tp={t['topic']:t['main'] for t in T.topics()}; os.chdir('/home/claude/hist')
L={'Build it':['AI processors','Custom AI chips','Memory chips','Flash and hard drives','Chip-making machines','Chip testing and packaging','Chip factories','Chip design software','Data-moving chips','Optical transceivers','Fiber and cable','Network switches','AI servers','Cooling','Data center builders','Data center landlords','AI cloud renters','Bitcoin miners turned AI'],'Power it':['Nuclear plant owners','Small reactors','Grid equipment','On-site power','Natural gas'],'Run it':['Giant cloud companies','Data platforms','System monitoring','Web traffic and edge'],'Use it':['AI decision software','Business apps','Coding tools','AI agents and automation','Voice and customer service AI','Ads and social media','Creative software','IT services','AI drug discovery','AI and online health','Self-driving','Surgical robots','Warehouse robots','Factory automation','On-device AI chips'],'Protect it':['Device protection','Cloud and remote access security','Firewalls','Logins and identity','Data protection and backup','Finding weak spots']}
d=spy.index; d=d[d>='2021-06-01']; out=[]
for g,ks in L.items():
    for k in ks:
        ts=[t for t in tp[k] if t in PX]; X=PX[ts].reindex(d); q=d.to_period('Q'); V=X.values; o_=np.full(len(d),np.nan); qi=np.r_[0,np.where(q[1:]!=q[:-1])[0]+1,len(d)]; 
        for a,b in zip(qi,qi[1:]):
            c=[j for j in range(V.shape[1]) if np.isfinite(V[a:b,j]).mean()>.5]
            if not c: continue
            z=np.cumprod(1+np.nan_to_num(V[a:b][:,c]),0).mean(1); o_[a:b]=np.diff(np.r_[1,z])/np.r_[1,z[:-1]]
        r=pd.Series(o_,index=d); fv=r.first_valid_index(); r=r[fv:].fillna(0); P=(1+r).cumprod(); ms=spy.reindex(r.index).fillna(0); R2=r.values.reshape(-1,1).copy();R2[0]=0; mv=ms.values.copy(); mv[0]=0; S,f,_=T.score(R2,mv) if len(r)>300 else (np.full((len(r),1),np.nan),np.zeros((len(r),1)),0)
        A=P[P.index>='2022-11-30']; pk=A.idxmax(); now=A.iloc[-1]; ma=P.rolling(200,min_periods=100).mean().iloc[-1]; 
        # earlier falls of 25%+ that were fully recovered
        ev=[];x=A.values;j=0
        while j<len(x):
            h=int(np.argmax(x[:j+1]))
            if x[j]/x[h]-1<=-.30:
                n=[i for i in range(j,len(x)) if x[i]>x[h]]; e=n[0] if n else len(x)-1; ev.append((str(A.index[h].date())[:7],round((x[h:e+1].min()/x[h]-1)*100),bool(n),round((A.index[e]-A.index[h]).days/30.4)))
                if not n: break
                j=e
            else: j+=1
        out.append(dict(g=g,k=k,n=len(ts),st=' '.join(ts[:8]),fr=str(A.index[0].date()),gain=round((now/A.iloc[0]-1)*100),top=round((A.max()/A.iloc[0]-1)*100),pk=str(pk.date()),off=round((now/A.max()-1)*100),low=round((A[pk:].min()/A.max()-1)*100),up=bool(P.iloc[-1]>ma),sc=None if np.isnan(S[-1,0]) else round(float(S[-1,0])*100),y=round((now/A[A.index<'2026-01-01'].iloc[-1]-1)*100) if (A.index<pd.Timestamp('2026-01-01')).any() else None,ev=ev))
        o=out[-1]; print(f"{g:10s} {k:32s} n{o['n']} from {o['fr'][:7]} gain {o['gain']} high {o['pk']} now {o['off']} worst {o['low']} above200 {o['up']} score {o['sc']} 2026 {o['y']} {ev}")
v=np.array([o['off'] for o in out]); print(len(v),'median',np.median(v),'within15',(v>=-15).sum(),'35+ down',(v<=-35).sum(),'above200',sum(o['up'] for o in out)); 
for g in L: w=[o for o in out if o['g']==g]; print(g,len(w),'median off',np.median([o['off'] for o in w]),'gain',np.median([o['gain'] for o in w]),'score60+',sum((o['sc'] or 0)>=60 for o in w))
v2=np.array([o['low'] for o in out]); print('at Nov 20 2026 roughly worst median',np.median(v2),'35+',(v2<=-35).sum()); json=__import__('json'); json.dump(out,open('ai.json','w'))
rec=[e for o in out for e in o['ev'] if e[2]]; print('earlier 30%+ falls fully recovered since 2022:',len(rec),'median months',np.median([e[3] for e in rec])); print('QQQ',{y:round(((1+PX['QQQ'][PX.index>='2022-11-30'].fillna(0)).cumprod().iloc[-1]-1)*100) for y in[0]},'off high',round(((lambda p:p.iloc[-1]/p.max()-1)((1+PX['QQQ'].fillna(0)).cumprod()))*100))
