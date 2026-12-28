from build import *
import json
LY,al,G=pickle.load(open('ly.pkl','rb')); ai=json.load(open('ai.json')); src=open('dot.py').read()
# full lines from 1995
exec(src[:src.index("R=[]")])
fr=lambda t:round(t.year+(t.dayofyear-1)/365.25,2); rows=[]
why={'PCs and home software':'Everyone needed a computer to get online.','Web portals and AOL':'The front page of the web, paid for by ads from other dot-coms.','Online stores and auctions':'Shopping moves online. Most early stores failed, but Amazon and eBay made it.','Networking gear':'The boxes that move web traffic.','Fiber optics':'Glass cable and lasers for all the traffic people expected.','Communication chips':'Chips inside the phones and network boxes.','Chip machines':'The tools to build chip factories.','Storage and servers':'The computers that ran the websites.','Phone and network builders':'Laid the cable, mostly with borrowed money.','Mobile phones':'Cell phones, and the hope of web on the phone.','Web security':'Locks and ID checks for the web.','Internet software':'The programs that keep websites running.','Business to business sites':'Companies buying from each other online. Prices for Ariba only.','Online brokers':'Trading stocks from home.','Gene research biotech':'Not internet, but it rode the same money.','Memory chips':'Memory for all those new computers.'}
for k,v in G.items():
    r=bk(v.split()); fv=r.first_valid_index(); r=r[fv:].fillna(0); P=(1+r).cumprod(); w=P[(P.index>='1998-01-01')&(P.index<='2001-06-30')]; pk=w.idxmax(); aft=P[(P.index>=pk)&(P.index<='2003-06-30')]; bot=aft.idxmin(); back=[d for d in P.index[(P>P[pk]).values] if d>bot]; rows.append(dict(n=k,s=fr(fv),p=fr(pk),pd=str(pk.date()),q=fr(bot),g=round((P[pk]-1)*100),f=round((P[bot]/P[pk]-1)*100),b=fr(back[0]) if back else None,w=why[k],st=v))
rows.sort(key=lambda r:r['p']); [print(r['n'],r['s'],r['pd'],r['g'],r['f'],r['b']) for r in rows]
W={w['n']:w for w in json.load(open('page/waves.json'))}; later=[]
for n,l,t in (('Smartphones','Phones','The iPod, BlackBerry and iPhone put the web in your pocket.'),('China internet 2005','China comes online','Baidu and others repeated the US story for a billion people.'),('Early cloud','First cloud and streaming','Renting software online, and Netflix streaming.'),('Online travel','Online travel','Booking hotels and flights online became normal.'),('Social media','Social media','Facebook, Twitter and Yelp.'),('Big Tech','Big Tech','The survivors and Google grew into giants.'),('Payment companies','Online payments','Cards and apps replaced cash.'),('Cloud software','Cloud software','Almost every business tool moved online.'),('Cybersecurity 2019','Cybersecurity','Protecting everything that had moved online.'),('Stay at home','Life online','Zoom, Etsy and telehealth during lockdowns.')):
    w=W[n]; later.append(dict(n=l,s=round(w['s'],2),p=round(w['p'],2),q=round(w['q'],2),g=w['g'],f=w['d'],w=t)); print(l,w['s'],w['p'],w['g'],w['d'])
# recovery after the low: share of layers within 15% of high
import sys,os; sys.path.insert(0,'/home/claude/ai-fund-tracker'); os.chdir('/home/claude/ai-fund-tracker'); tp={t['topic']:t['main'] for t in T.topics()}; os.chdir('/home/claude/hist')
AL={}
d=spy.index[spy.index>='2022-11-30']
for o in ai:
    ts=[t for t in tp[o['k']] if t in PX]; X=PX[ts].reindex(d); q=d.to_period('Q'); V=X.values; out=np.full(len(d),np.nan); qi=np.r_[0,np.where(q[1:]!=q[:-1])[0]+1,len(d)]
    for a,b in zip(qi,qi[1:]):
        c=[j for j in range(V.shape[1]) if np.isfinite(V[a:b,j]).mean()>.5]
        if c: z=np.cumprod(1+np.nan_to_num(V[a:b][:,c]),0).mean(1); out[a:b]=np.diff(np.r_[1,z])/np.r_[1,z[:-1]]
    AL[o['k']]=(1+pd.Series(out,index=d).dropna()).cumprod()
def snap(S,dt): 
    v=np.array([float(P[P.index<=dt].iloc[-1]/P[P.index<=dt].max()-1)*100 for P in S if (P.index<=dt).sum()>60]); return round(float(np.median(v)),1),round((v>=-15).mean()*100),round((v<=-35).mean()*100)
I2=[P for k,P in LY.items() if k!='Business to business sites']; A2=list(AL.values()); C={}
for n,S,lo,hi in (('1998',I2,'1998-07-20','1998-12-31'),('2000',I2,'2000-03-10','2000-06-30'),('AI',A2,'2026-06-01','2026-12-24')):
    days=[x for x in (D if n!='AI' else d) if pd.Timestamp(lo)<=x<=pd.Timestamp(hi)]; m_=[snap(S,x)[0] for x in days]; b=days[int(np.argmin(m_))]; al_=[x for x in (D if n!='AI' else d)]; i=al_.index(b); wk=[[ (j-i)//5, *snap(S,al_[j])] for j in range(max(0,i-60),min(len(al_),i+131),5)]; C[n]=dict(low=str(b.date()),wk=wk); print(n,'low',b.date(),[w for w in wk if w[0] in(0,3,4,5,6,8,10,12,16,20,24)],'last',wk[-1])
last=snap(A2,d[-1]); print('AI today',last,d[-1])
stk=[]
for t,n in (('AMZN','Amazon'),('EBAY','eBay'),('PCLN','Priceline, now Booking'),('YHOO','Yahoo'),('AAPL','Apple'),('MSFT','Microsoft'),('INTC','Intel'),('DELL','Dell'),('CSCO','Cisco'),('JNPR','Juniper'),('VIAV','JDS Uniphase, now Viavi'),('GLW','Corning'),('CIEN','Ciena'),('QCOM','Qualcomm'),('NOK','Nokia'),('NVDA','Nvidia'),('AMAT','Applied Materials'),('MU','Micron'),('EMC','EMC'),('NTAP','NetApp'),('ORCL','Oracle'),('ADBE','Adobe'),('AKAM','Akamai'),('VRSN','VeriSign'),('CHKP','Check Point'),('LVLT','Level 3'),('SCHW','Schwab'),('ETFC','E*Trade'),('BRCM','Broadcom, the original'),('ARBA','Ariba')):
    x=clean(t); x=x[x.index>='1998-01-01']; x=pd.concat([x,clean('BKNG')]) if t=='PCLN' else x; P=(1+x).cumprod(); w=P[P.index<='2000-12-31']; pk=w.idxmax(); bot=P[(P.index>=pk)&(P.index<='2003-06-30')].idxmin(); back=[q for q in P.index[(P>P[pk]).values] if q>bot]; live=x.index[-1]>=pd.Timestamp('2026-12-01'); stk.append([n,t,round((P[bot]/P[pk]-1)*100),back[0].year if back else None,round(float(P.iloc[-1]/P[pk]),2) if live else None,x.index[-1].year])
print(stk); print('back by 2010',sum(s[3] is not None and s[3]<=2010 for s in stk),'11-20',sum(s[3] is not None and 2010<s[3]<=2020 for s in stk),'later',sum(s[3] is not None and s[3]>2020 for s in stk),'never',sum(s[3] is None for s in stk),len(stk))
json.dump(dict(dot=rows,later=later,rec=C,stk=stk,ai=[dict(g=o['g'],k=o['k'],off=o['off'],low=o['low'],pk=o['pk'],gain=o['gain'],up=o['up'],sc=o['sc'],y=o['y'],nr=sum(e[2] for e in o['ev']),st=o['st']) for o in ai],today=last),open('page/net.json','w'),separators=(',',':')); print(os.path.getsize('page/net.json'))
