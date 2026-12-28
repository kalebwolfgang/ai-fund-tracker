import pickle,numpy as np,pandas as pd,json
A=pd.read_pickle('yr.pkl'); m=pd.read_pickle('ym.pkl'); LV=pd.read_pickle('ilv.pkl'); SP=pd.read_pickle('isp.pkl'); c=np.array(LV.index); d=pickle.load(open('old_IND.pkl','rb')); cc=np.array(d['cal']); off=np.searchsorted(cc,19981001); 
B=pickle.load(open('/tmp/swb.pkl','rb')); I=sorted([x for x in B if x[0]=='IND'],key=lambda x:x[1]); X=pd.concat([x[3].iloc[x[2]:] for x in I]); cols=list(X.columns); S=d['F']['score'][:,off:]; Fi=np.nan_to_num(d['F']['fits'][:,off:])>0; print(len(cols),S.shape,len(c), abs(d['LV'][off+500]/d['LV'][off]-LV.values[500]/LV.values[0]).max())
cal,sy,C,H,V,R=pickle.load(open('px.pkl','rb')); cal=list(cal); P=np.cumprod(1+np.nan_to_num(R),0); y0=max(i for i,x in enumerate(cal) if x<'2026'); spy=P[-1,sy.index('SPY')]/P[y0,sy.index('SPY')]-1; print('SPY 2026',spy)
K={'Guns':'LMT NOC GD RTX LHX HII','Cnstr':'DHI LEN PHM NVR TOL KBH','Gold':'NEM AEM KGC WPM FNV AU','Coal':'BTU CNR AMR HCC ARLP','Oil':'XOM CVX COP EOG OXY DVN SLB','Mines':'FCX SCCO BHP RIO VALE TECK','Steel':'NUE STLD CLF RS CMC','Agric':'CTVA ADM BG FMC DE MOS','Drugs':'LLY JNJ MRK PFE ABBV AMGN GILD','Fun':'NFLX DIS LYV WBD SPOT','Autos':'TSLA F GM RIVN TM','Chips':'NVDA AVGO AMD TSM MU INTC QCOM TXN','Softw':'MSFT ORCL CRM ADBE NOW INTU PLTR'}
for k,v in K.items(): v=[x for x in v.split() if x in sy]; ix=[sy.index(x) for x in v]; r=[(P[-1,i]/P[y0,i]-1)*100 for i in ix]; print(k,'2026 lead %.0f'%(np.mean(r)-spy*100),dict(zip(v,np.round(r))))
def yrs(st,yr): 
    a=max(i for i,x in enumerate(cal) if x<str(yr)); b=max(i for i,x in enumerate(cal) if x<str(yr+1)); v=[sy.index(x) for x in st.split() if x in sy and np.isfinite(C[a,sy.index(x)])]; return round((np.mean([P[b,i]/P[a,i] for i in v])-1)*100),len(v)
for nm,st in {'solar':'ENPH SEDG FSLR RUN CSIQ','EV':'TSLA NIO LI XPEV PLUG BLNK','vaccines':'MRNA BNTX NVAX','stay home':'ZM PTON DOCU ROKU TDOC ETSY','crypto':'COIN MARA RIOT MSTR','cyber':'CRWD PANW ZS FTNT OKTA','weight loss':'LLY NVO','space':'RKLB ASTS LUNR'}.items(): print(nm,{y:yrs(st,y) for y in range(2019,2027) if any(np.isfinite(C[max(i for i,x in enumerate(cal) if x<str(y)),sy.index(x)]) for x in st.split() if x in sy)})
print('runs')
RUN=[('Gold',20001115,20040106),('Cnstr',20000301,20050728),('Coal',20030101,20080630),('Mines',20030101,20080630),('Oil',20040101,20080630),('Steel',20030101,20080630),('Agric',20060901,20080630),('Drugs',20110801,20150720),('Fun',20090309,20140306),('Autos',20190603,20211104),('Coal',20201101,20220831),('Oil',20201101,20221115),('Chips',20151001,20211227),('Chips',20221014,20250808)]
for k,a,b in RUN:
    j=cols.index(k); i,e=np.searchsorted(c,a),min(np.searchsorted(c,b),len(c)-1); l=LV[k].values; seg=l[i:e+1]; i+=0; p=i+int(np.argmax(l[i:e+1]/SP.values[i:e+1])); pos=False; w=1.; sp=SP.values; first=None
    for t in range(i,e):
        nx=l[t+1]/l[t] if False else 1
        if pos: w*=l[min(t+1,e)]/l[t]
        if not pos and S[j,t]>=.6 and Fi[j,t]: pos=True; first=first or t
        elif pos and S[j,t]<.4: pos=False
    q=min(p+252,len(c)-1); print(k,a,'peak lead',c[p],'gain %.0f%% mkt %.0f%%'%((l[e]/l[i]-1)*100,(sp[e]/sp[i]-1)*100),'score first',c[first],'caught %.0f%%'%((w-1)*100),'lead year after peak %.0f'%((l[q]/l[p]-sp[q]/sp[p])*100))
sel='Guns Cnstr Gold Mines Steel Coal Oil Agric Fun Drugs Softw Autos Chips'.split(); print(json.dumps({k:A.loc[k].sub(m).round(0).astype(int).tolist() for k in sel}))
