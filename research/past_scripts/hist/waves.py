from build import *
import json
BK,_,m=pickle.load(open('bk.pkl','rb')); 
TH2=dict(TH); TH2['Cannabis']='TLRY CGC CRON ACB'; TH2['Quantum']='IONQ RGTI QBTS QUBT'; TH2['Graphics chips']='NVDA AMD'; TH2['Clean energy']='ENPH SEDG FSLR RUN CSIQ JKS SPWR PLUG BE FCEL BLDP'; TH2['Early electric cars']='TSLA KNDI PLUG'; TH2['Smartphones']='AAPL RIMM PALM GRMN QCOM'; TH2['Oil and coal']='XOM CVX OXY EOG DVN CHK APA HAL SLB BTU HCC AMR ARCH CNR'; TH2['Rare earths']='MP USAR TMC'; TH2['Stay at home']='ZM PTON DOCU ETSY ROKU TDOC CHWY W'; TH2['Vaccines']='MRNA BNTX NVAX'; TH2['Space']='RKLB ASTS LUNR RDW PL'
W=[('Internet stocks','1998-06','2000-06'),('Fiber and network gear','1998-06','2000-11'),('Gene research biotech','1998-06','2000-11'),('Defense','2000-01','2002-12'),('For-profit colleges','2000-01','2004-06'),('Homebuilders','2000-01','2005-12'),('Gold miners','2000-06','2008-04'),('China internet','2005-01','2007-12'),('Copper and iron','2001-06','2008-07'),('Coal','2002-06','2008-07'),('Steel','2003-01','2008-07'),('Oil and gas','2001-06','2008-08'),('Fertilizer and seeds','2003-01','2008-07'),('Dry bulk ships','2005-06','2008-07'),('Solar','2005-06','2008-01'),('Smartphones','2003-01','2012-12'),('Gold miners','2008-09','2011-12'),('Early cloud','2008-09','2011-06'),('Shale oil','2008-11','2014-12'),('Macau casinos','2009-02','2014-06'),('Hot restaurants','2008-10','2015-12'),('Big biotech','2010-06','2015-12'),('3D printing','2011-06','2014-03'),('Airlines','2012-06','2015-03'),('Social media','2012-06','2014-06'),('Early electric cars','2012-12','2014-06'),('Big Tech','2013-01','2020-10'),('Graphics chips','2015-06','2021-12'),('Cloud software','2016-01','2021-12'),('Cannabis','2018-07','2019-06'),('Crypto','2017-10','2018-02'),('Stay at home','2019-06','2021-06'),('Vaccines','2019-06','2021-09'),('Electric cars','2019-05','2021-12'),('Clean energy','2019-01','2021-06'),('Meme stocks','2020-03','2021-06'),('Crypto','2020-03','2021-12'),('Container ships','2020-06','2022-06'),('Oil and coal','2020-09','2022-12'),('Weight loss drugs','2021-10','2024-08'),('AI chips','2022-09','2026-12'),('AI power','2022-12','2026-12'),('Space','2024-01','2026-12'),('Crypto','2022-12','2025-12'),('Gold miners','2024-01','2026-12'),('Nuclear and uranium','2023-01','2025-12'),('Quantum','2024-08','2025-12'),('Rare earths','2024-12','2026-06'),('Optics','2023-05','2026-12'),('Memory chips','2025-01','2026-12'),('Cybersecurity','2026-01','2026-12')]
OUT=[]; memo={}
for k,s,e in W:
    if k not in memo:
        r,X,cnt=basket(TH2[k].split()); fv=r.first_valid_index(); r=r[fv:].fillna(0); mm=m[fv:]; R2=r.values.reshape(-1,1).copy(); R2[0]=0; ms=mm.values.copy(); ms[0]=0; S,f,_=T.score(R2,ms); memo[k]=(r,mm,X,cnt[-len(r):],np.nan_to_num(S[:,0]),np.nan_to_num(f[:,0])>0)
    r,mm,X,cnt,S,fit=memo[k]; d=r.index; P=np.cumprod(1+r.values); Q=np.cumprod(1+mm.values); L=np.log(P/Q); i0=d.searchsorted(pd.Timestamp(s)); i1=min(d.searchsorted(pd.Timestamp(e)+pd.offsets.MonthEnd(0),side='right')-1,len(d)-1)
    # best low to high of the lead inside the window
    lo=i0;best=(0,i0,i0)
    for t in range(i0,i1+1):
        if L[t]<L[lo]: lo=t
        if L[t]-L[lo]>best[0]: best=(L[t]-L[lo],lo,t)
    a,b=best[1],best[2]; z=min(b+504,len(P)-1); q=b+int(np.argmin(P[b:z+1])); half=next((t for t in range(b,len(P)) if L[t]<L[a]+(L[b]-L[a])/2),None)
    # score: decide on day t, trade at close t+1. start as if watching from the low
    pos=False;w=1.;ms_=1.;tr=[];t=a
    while t<len(P)-2:
        if not pos and S[t]>=.6 and fit[t] and t<=b: pos=True; en=t+1
        elif pos and S[t]<.4: pos=False; w*=P[t+1]/P[en]*(1-.0015)**2; ms_*=Q[t+1]/Q[en]; tr.append((en,t+1)); 
        if not pos and t>b: break
        t+=1
    if pos: w*=P[-1]/P[en]*(1-.0015); ms_*=Q[-1]/Q[en]; tr.append((en,None))
    names=[c for c in X.columns if X[c].reindex(d).iloc[a:b+1].notna().mean()>.3]
    OUT.append(dict(k=k,a=a,b=b,start=str(d[a].date()),peak=str(d[b].date()),gain=round((P[b]/P[a]-1)*100),mkt=round((Q[b]/Q[a]-1)*100),drop=round((P[q]/P[b]-1)*100),dropd=str(d[q].date()),half=str(d[half].date()) if half else None,now=len(P)-1-b<504,score=round((w-1)*100),smkt=round((ms_-1)*100),tr=[(str(d[x].date()),str(d[y].date()) if y else None) for x,y in tr],names=names,first=str(d[0].date()),since=round((P[-1]/P[b]-1)*100)))
    o=OUT[-1]; print(f"{k:24s} {o['start']} {o['peak']} yrs {(b-a)/252:.1f} +{o['gain']}% mkt {o['mkt']} | drop2y {o['drop']} by {o['dropd']} half {o['half']} | score {o['score']} vs {o['smkt']} n{len(tr)} first {o['tr'][0][0] if tr else None} | {len(names)} {' '.join(names)}")
pickle.dump((OUT,memo),open('waves.pkl','wb'))
g=[o for o in OUT]; full=[o for o in g if not o['now']]; print('n',len(g),'median years',np.median([(o['b']-o['a'])/252 for o in g]),'median gain',np.median([o['gain'] for o in g]),'median drop in 2y (finished)',np.median([o['drop'] for o in full]),len(full),'score beat mkt',sum(o['score']>o['smkt'] for o in g),'share caught median',np.median([o['score']/o['gain'] for o in g]),'no buy',[o['k'] for o in g if not o['tr']])
