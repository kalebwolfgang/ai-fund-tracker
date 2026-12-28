from load import *
import sys; sys.path[:0]=['/home/claude/ai-fund-tracker']
from collector import trends as T
END={'WLT':'2015-07-10','ENER':'2012-02-10','SCTY':'2016-11-18','LDK':'2014-02-01','STP':'2013-03-20','WLL':'2020-03-31','OAS':'2020-03-31','AMR_':'','MCP':'2015-06-20','JRCC':'2014-04-07','ANR':'2015-08-01','PALM':'2010-06-30','PCU':'2005-02-28','SAVE':'2024-11-12','NVAX':'2099','BBBY':'2023-04-21','TRA':'2010-04-10','RIMM':'2013-01-31','S':'2013-07-01','ROKU':'2099','LNKD':'2016-12-07','VMW':'2023-11-20','HANS':'2012-01-05','GMCR':'2016-03-02','DRYS':'2016-06-01','MEE':'2011-05-31','ICO':'2011-06-15','CTX':'2009-08-17','CNET':'2008-06-30','VJET':'2099'}
START={'S':'2021-07-01','HTC':'2099','AMR':'2021-02-10','ACI':'2099','LU':'2099','COCO':'2099','ESI':'2099','ADCT':'2099','B':'2025-05-09','GOLD_':'','CHK_':'','CNET':'2000','CLSK':'2020-12-10','MSTR':'2020-08-11','MARA':'2017-10-01','RIOT':'2017-10-04','OSTK':'2017-08-01','NXE':'2000','QUBT':'2022-07-01','SMR':'2022-05-03','OKLO':'2024-05-13','LUNR':'2023-03-01','IRDM':'2009-10-01','HUT':'2018-03-01','CEG':'2022-02-02','SPCE':'2019-10-28','NNDM':'2016-03-10','COHR':'2005','SNDK':'2000','INSP':'2099','MCHX':'2005','BLNK':'2018-03-01','WFR':'2005','GOOD':'','BB':'2000','META':'2022-06-09','FB':'2000','CONT':'','SPWR':'2000','GG':'2000','P':'2011-06-15','ARCH':'2016-10-05','CTVA':'2019-06-01','LCID':'2021-07-26','QS':'2020-11-27','CHPT':'2021-03-01','LRN':'2007'}
END.update({'GOLD':'2018-12-31','P':'2019-01-31','CHKx':'','SPWR':'2024-08-01','CEGx':'','B_':'','LYC':'2000','CIEN_':''})
START.update({'BEAM':'2020-02-06','TCOM':'2019-11-05','AI':'2020-12-09','SERV':'2024-04-18','RCAT':'2021-01-01','WULF':'2021-12-15','APLD':'2022-04-13','SYM':'2022-06-08','BKNG':'2018-02-27','LAC':'2023-10-04','CIFR':'2021-08-30','NBIS':'2024-10-21','DKNG':'2020-04-24','ONDS':'2020-12-04','DPRO':'2021-07-30','BBAI':'2021-12-08','SOUN':'2022-04-28','PLL':'2099','WPM':'2005-02','UUUU':'2008-10'})
END.update({'PCLN':'2018-02-26','KORS':'2018-12-31'})
cache={}
def clean(t):
    if t in cache: return cache[t]
    S,r=ret(t); o=pd.Series(dtype=float); M=None
    for k in('K','S','Q','P'):
        if k in r:
            x=r[k].dropna().copy(); v=np.array(x.values)
            for i in range(len(v)-1):
                if v[i]<-.6 and abs((1+v[i])*(1+v[i+1])-1)<.25: v[i]=0;v[i+1]=0
            r[k]=pd.Series(v,index=x.index)
    if 'M' in r:
        x=r['M'].dropna(); q=1+x
        for m in(2,3,4,5,10,1.5,20): x=x.where(~((q*m-1).abs()<.07),0.) if m>1.5 else x.where(~((q*m-1).abs()<.03),0.)
        x=x.where(x<1.5,0.); r['M']=x
    for k in('P','K','S','Q','M'):
        if k in r and len(r[k]): o=o.combine_first(r[k]) if len(o) else r[k].copy()
    o=o[(o.index>=START.get(t,'1990') )&(o.index<=(END.get(t) or '2099'))] if len(o) else o
    cache[t]=o; return o
f=pd.read_pickle('/home/claude/algo/isp.pkl'); mk=f.pct_change(); mk.index=pd.to_datetime(mk.index.astype(str)); spy=PX['SPY'].dropna(); m=pd.concat([mk[mk.index<spy.index[0]],spy]).fillna(0); m=m[m.index>='1998-01-01']; D=m.index
def basket(ts,mn=2):
    X=pd.DataFrame({t:clean(t).reindex(D) for t in ts if len(clean(t))}); X=X.loc[:,X.notna().any()]; q=D.to_period('Q'); w=pd.DataFrame(np.nan,index=D,columns=X.columns); out=np.full(len(D),np.nan); cnt=np.zeros(len(D))
    V=X.values; qi=np.r_[0,np.where(q[1:]!=q[:-1])[0]+1,len(D)]
    for a,b in zip(qi,qi[1:]):
        g=[j for j in range(V.shape[1]) if np.isfinite(V[a:b,j]).mean()>.5]
        if len(g)<mn: continue
        z=np.cumprod(1+np.nan_to_num(V[a:b][:,g]),0).mean(1); out[a:b]=np.diff(np.r_[1,z])/np.r_[1,z[:-1]]; cnt[a:b]=len(g)
    return pd.Series(out,index=D),X,cnt
if __name__=='__main__':
    BK={}; RUNS=[]
    for k,v in TH.items():
        r,X,cnt=basket(v.split()); fv=r.first_valid_index(); r2=r[fv:].fillna(0); mm=m[fv:]; L=(np.log1p(r2)-np.log1p(mm)).cumsum().values; Pz=np.cumprod(1+r2.values); BK[k]=(r2,X.columns.tolist(),cnt); d=r2.index; Q=np.cumprod(1+mm.values)
        lo=0;hi=0;mode=1;TH_=.28; ev=[]
        for t in range(1,len(L)):
            if mode==1:
                if L[t]>L[hi]: hi=t
                elif L[hi]-L[t]>TH_: ev.append((lo,hi,t)); mode=0; lo=t
            else:
                if L[t]<L[lo]: lo=t
                elif L[t]-L[lo]>TH_: mode=1; hi=t
        if mode==1: ev.append((lo,hi,None))
        for a,b,c in ev:
            g=L[b]-L[a]; 
            if g<np.log(1.5) or b-a<50: continue
            nh=Pz[b]>=Pz[max(0,b-756):b+1].max()*.97
            e=min(b+252,len(Pz)-1); RUNS.append((k,str(d[a].date()),str(d[b].date()),round((Pz[b]/Pz[a]-1)*100),round((Q[b]/Q[a]-1)*100),round((Pz[b:e+1].min()/Pz[b]-1)*100),'NEW' if nh else 'bounce',int(cnt[D.get_loc(d[b])]),'open' if c is None else ''))
    pickle.dump((BK,RUNS,m),open('bk.pkl','wb'))
    for r in RUNS: print(r)
