from build import *
import json,sys
for k in('ADCT','LU'): START[k]='2099'
START.update({'Q':'2000','S':'2000','WMB':'2099'}); END.update({'Q':'2011-04-01','JAVA':'2010-01-26','S':'2013-07-01','DELL':'2013-10-29','ARBA':'2012-10-01','OPWV':'2012-05-01','ELX':'2015-05-05','PALM':'2010-06-30','BBRY':'2099','NOVL':'2011-04-27','EMC':'2015-12-31'})
cache.clear()
f=pd.read_pickle('/home/claude/algo/isp.pkl'); D95=pd.to_datetime(f.index.astype(str))
# full daily calendar from 1995
allmk=pickle.load(open('/tmp/swb.pkl','rb')); M_=pd.concat([x[4].iloc[x[2]:] for x in sorted([x for x in allmk if x[0]=='IND'],key=lambda x:x[1])]); M_=M_[~M_.index.duplicated()]; M_.index=pd.to_datetime(M_.index.astype(str)); spy=PX['SPY'].dropna(); m95=pd.concat([M_[(M_.index>='1995-01-01')&(M_.index<spy.index[0])],spy]).fillna(0); D=m95.index
def bk(ts,mn=1):
    X=pd.DataFrame({t:clean(t).reindex(D) for t in ts if len(clean(t))}); q=D.to_period('Q'); V=X.values; out=np.full(len(D),np.nan); qi=np.r_[0,np.where(q[1:]!=q[:-1])[0]+1,len(D)]
    for a,b in zip(qi,qi[1:]):
        g=[j for j in range(V.shape[1]) if np.isfinite(V[a:b,j]).mean()>.4]
        if len(g)<mn: continue
        z=np.cumprod(1+np.nan_to_num(V[a:b][:,g]),0).mean(1); out[a:b]=np.diff(np.r_[1,z])/np.r_[1,z[:-1]]
    return pd.Series(out,index=D)
G={'PCs and home software':'MSFT INTC AAPL HPQ DELL IBM','Web portals and AOL':'YHOO TWX','Online stores and auctions':'AMZN EBAY PCLN','Networking gear':'CSCO JNPR EXTR','Fiber optics':'VIAV GLW CIEN','Communication chips':'BRCM PMCS TXN RFMD SMTC CY ALTR XLNX','Chip machines':'AMAT LRCX KLAC TER','Storage and servers':'EMC NTAP JAVA QLGC BRCD ELX','Phone and network builders':'LVLT Q S','Mobile phones':'QCOM NOK ERI PALM RIMM OPWV','Web security':'VRSN CHKP SYMC','Internet software':'RHT AKAM FFIV CTXS ORCL ADBE','Business to business sites':'ARBA','Online brokers':'SCHW ETFC','Gene research biotech':'HGSI INCY VRTX GILD BIIB AMGN CELG REGN','Memory chips':'MU RMBS SNDK WDC'}
R=[]
for k,v in G.items():
    r=bk(v.split()); fv=r.first_valid_index(); r=r[fv:].fillna(0); P=(1+r).cumprod(); w=P['1998-06':'2001-06']; pk=w.idxmax(); lo=P['1998-06':pk].idxmin(); aft=P[pk:'2003-06']; bot=aft.idxmin(); back=P[pk:][P[pk:]>P[pk]]; a98=P[:pk]; dd98=(P['1998-04':'1998-12']/P['1998-04':'1998-12'].cummax()-1).min(); x=P['1999-01':pk]; dd99=(x/x.cummax()-1).min()
    base=P[P.index>=max(P.index[0],pd.Timestamp('1998-10-01'))].iloc[0]
    print(f"{k:28s} first {str(fv.date())} high {pk.date()} from Oct98 x{P[pk]/base:.1f} fell {100*(P[bot]/P[pk]-1):.0f} by {bot.date()} back {back.index[0].date() if len(back) else None} | 1998 dip {dd98*100:.0f} 1999 dip {dd99*100:.0f}")
print('--- stocks'); 
for t in 'AMZN EBAY PCLN YHOO TWX MSFT INTC AAPL ORCL ADBE CSCO JNPR VIAV GLW CIEN QCOM NOK TXN NVDA AMAT LRCX MU EMC NTAP JAVA AKAM RHT VRSN CHKP LVLT Q ETFC SCHW BRCM PMCS ARBA PALM RIMM IBM DELL SYMC'.split():
    x=clean(t); x=x[x.index>=pd.Timestamp('1998-01-01')] if len(x) else x; x2=clean('BKNG') if t=='PCLN' else None
    if x2 is not None: x=pd.concat([x,x2])
    if not len(x): print(t,'none'); continue
    P=(1+x).cumprod(); w=P[:'2000-12-31']; pk=w.idxmax(); bot=P[pk:'2003-06'].idxmin(); back=P[pk:][P[pk:]>P[pk]]; bk_=[d for d in back.index if d>bot]; print(f"{t} from {x.index[0].date()} high {pk.date()} fell {100*(P[bot]/P[pk]-1):.0f} back {bk_[0].date() if bk_ else 'never'} last {x.index[-1].date()} now x{P.iloc[-1]/P[pk]:.2f}")
I=pd.concat([x[3].iloc[x[2]:] for x in sorted([x for x in allmk if x[0]=='IND'],key=lambda x:x[1])]); I=I[~I.index.duplicated()]; I.index=pd.to_datetime(I.index.astype(str)); I=I['1995-01-01':]
for k in('Softw','Hardw','Chips','Telcm','BusSv'):
    P=(1+I[k].fillna(0)).cumprod(); pk=P['1998':'2001'].idxmax(); bot=P[pk:'2003-06'].idxmin(); b=P[bot:][P[bot:]>P[pk]]; print('ALL',k,'95 to high x%.1f'%P[pk],pk.date(),'fell %.0f'%(100*(P[bot]/P[pk]-1)),'back',b.index[0].date() if len(b) else None,'Aug25 x%.1f'%(P.iloc[-1]/P[pk]))
pickle.dump((D,m95,I),open('dot.pkl','wb'))
print('=== layers at moments'); LY={}
for k,v in G.items():
    r=bk(v.split()); r=r[r.index>=pd.Timestamp('1997-06-01')].dropna(); LY[k]=(1+r).cumprod().astype(float)
for dt in('1997-10-27','1998-10-08','1999-08-04','2000-05-23','2000-09-01','2000-12-20','2001-04-04'):
    o={k:round(float(P[P.index<=pd.Timestamp(dt)].iloc[-1]/P[P.index<=pd.Timestamp(dt)].max()-1)*100) for k,P in LY.items() if (P.index<=pd.Timestamp(dt)).sum()>60 and k!='Business to business sites'}; v=np.array(list(o.values())); print(dt,len(v),'median %d'%np.median(v),'within 15%%: %d'%(v>=-15).sum(),'35%%+ down: %d'%(v<=-35).sum(),o)
# falls of 35%+ before March 2000 and how long until new high
for k,P in LY.items():
    x=P[P.index<=pd.Timestamp('2000-03-01')]
    if len(x)<60: continue
    x=x; hi=x.cummax(); i=0; ev=[]
    dd=x/hi-1; t=x.index; j=0
    while j<len(x):
        if dd.iloc[j]<=-.35:
            pk=x[:t[j]].idxmax(); nh=P[t[j]:][P[t[j]:]>P[pk]]; e=nh.index[0] if len(nh) else None; seg=P[pk:e]; ev.append((str(pk.date()),round((seg.min()/P[pk]-1)*100),str(e.date()) if e is not None else None,round((e-pk).days/30.4,1) if e is not None else None)); 
            if e is None: break
            j=x.index.searchsorted(e)
        else: j+=1
    print(k,ev)

al=[]
for dt in pd.bdate_range('1998-01-05','2003-01-01',freq='W-FRI'):
    v=[float(P[P.index<=dt].iloc[-1]/P[P.index<=dt].max()-1)*100 for k,P in LY.items() if (P.index<=dt).sum()>120 and k!='Business to business sites']; al.append((str(dt.date()),round(np.median(v)),sum(q>=-15 for q in v),sum(q<=-35 for q in v),len(v)))
print('weekly breadth',[a for a in al if a[0][:4] in('1998','1999','2000','2001')][::6])
pickle.dump((LY,al,G),open('ly.pkl','wb'))
