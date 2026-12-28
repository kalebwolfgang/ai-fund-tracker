"""Matches company names in federal contract files (data/outside/gov_*) to stock symbols. load("contracts") gives every saved year with a column t, the symbol (blank = no match). Checked by eye on the biggest and on a random 70; small ones may be wrong."""
import glob
import os
import sys

import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from collector.headlines import core_name
D=os.path.join(ROOT,'data','outside','')
C=pd.read_csv(D+'companies.csv',keep_default_na=False); tl=pd.read_csv(os.path.join(ROOT,'data','labels','trend_stocks.csv'),keep_default_na=False); live=set(tl.us_ticker)-{''}
GEN=set('inc corp corporation company companies co group holdings holding international global technologies technology systems services solutions industries enterprises the usa us of america americas north american federal government defense limited ltd llc lp plc sa ag nv and financial'.split())
def key(n):
    w=[x for x in core_name(n).split()]; 
    while len(w)>1 and w[-1] in GEN: w.pop()
    return ' '.join(w)
full={}; ky={}
for t,n in zip(C.ticker,C.name):
    if t.endswith('F') and len(t)==5 and t not in live: continue
    for d,k in((full,core_name(n)),(ky,key(n))):
        o=d.get(k)
        if o is None or (o not in live and t in live) or (o in live and t in live and len(t)<len(o)): d[k]=t
HAND={'lockheed martin':'LMT','sikorsky':'LMT','rockwell collins':'RTX','raytheon':'RTX','pratt':'RTX','goodrich':'RTX','hamilton sundstrand':'RTX','collins aerospace':'RTX','boeing':'BA','electric boat':'GD','general dynamics':'GD','gulfstream':'GD','bath iron':'GD','national steel and shipbuilding':'GD','csra':'GD','huntington ingalls':'HII','newport news':'HII','ingalls':'HII','northrop grumman':'NOC','orbital sciences':'NOC','orbital atk':'NOC','l3harris':'LHX','l3 tech':'LHX','l 3':'LHX','harris corporation':'LHX','aerojet':'LHX','leidos':'LDOS','bae systems':'BAESY','booz allen':'BAH','cencora':'COR','amerisourcebergen':'COR','mckesson':'MCK','cardinal health':'CAH','unitedhealth':'UNH','optum':'UNH','humana':'HUM','health net federal':'CNC','centene':'CNC','express scripts':'CI','cigna':'CI','amentum':'AMTM','fluor':'FLR','science applications':'SAIC','caci':'CACI','space exploration':'SPCX','spacex':'SPCX','general electric':'GE','ge aviation':'GE','accenture':'ACN','kbr':'KBR','wyle':'KBR','kellogg brown':'KBR','merck sharp':'MRK','merck':'MRK','pfizer':'PFE','moderna':'MRNA','textron':'TXT','bell textron':'TXT','bell helicopter':'TXT','oshkosh':'OSK','jacobs':'J','parsons government':'PSN','parsons corp':'PSN','v2x':'VVX','vectrus':'VVX','vertex aerospace':'VVX','cerner':'ORCL','oracle':'ORCL','fedex':'FDX','federal express':'FDX','united parcel':'UPS','maxar':'MAXR','viasat':'VSAT','palantir':'PLTR','dell':'DELL','dxc':'DXC','perspecta':'PRSP','unisys':'UIS','honeywell':'HON','international business machines':'IBM','ibm':'IBM','johnson johnson':'JNJ','janssen':'JNJ','glaxosmithkline':'GSK','sanofi':'SNY','emergent bio':'EBS','novavax':'NVAX','general motors':'GM','ford motor':'F','aecom':'ACM','tetra tech':'TTEK','icf':'ICFI','maximus':'MMS','verizon':'VZ','at t':'T','att':'T','motorola solutions':'MSI','axon':'AXON','kratos':'KTOS','aerovironment':'AVAV','mercury systems':'MRCY','curtiss wright':'CW','moog':'MOG/A','elbit':'ESLT','rolls royce':'RYCEY','siemens':'SIEGY','philips':'PHG','amazon web':'AMZN','amazon':'AMZN','microsoft':'MSFT','google':'GOOGL','centrus':'LEU','american centrifuge':'LEU','bwx':'BWXT','bwxt':'BWXT','geo group':'GEO','geo secure':'GEO','corecivic':'CXW','corrections corp':'CXW','insight public sector':'NSIT','carahsoft':'','cdw':'CDW','world fuel':'WKC','world kinect':'WKC','valero':'VLO','bp products':'BP','exxon':'XOM','shell':'SHEL','tyson':'TSN','cal maine':'CALM','sysco':'SYY','us foods':'USFD','engility':'SAIC','conduent':'CNDT','abbvie':'ABBV','gilead':'GILD','regeneron':'REGN','eli lilly':'LLY','lilly':'LLY','astrazeneca':'AZN','bavarian nordic':'','rocket lab':'RKLB','intuitive machines':'LUNR','firefly':'FLY','ses government':'','iridium':'IRDM','intelsat':'','leonardo drs':'DRS','drs ':'DRS','teledyne':'TDY','flir':'TDY','cubic':'CUB','cae usa':'CAE','great lakes dredge':'GLDD','granite':'GVA','tutor perini':'TPC','anduril':'','westinghouse':'','national government services':'ELV','ngs':'','elevance':'ELV','anthem':'ELV','wps':'','triwest':'','atlas air':'AAWW','air transport services':'ATSG','aar':'AIR','johnson controls':'JCI','nelnet':'NNI','chevron':'CVX','crane':'CR','lumen':'LUMN','triple canopy':'','stellantis':'STLA','relx':'RELX','saab':'SAABY','leonardo s':'FINMY','leonardo spa':'FINMY','safran':'SAFRY','airbus':'EADSY','owens minor':'OMI','vertex modernization':'VVX','united concordia':'','22nd century':'','hawkeye 360':'HAWK','roche':'RHHBY','fidelity tech':'','apogee':'','graham':'','emera':'','phillips 66':'PSX','medline':'MDLN','stonex':'SNEX','tyson project':'','carter s contracting':'','fathom 4':'','greenbrier gov':'','thales':'THLLY','aevex':'AVEX'}
ORD=sorted(HAND,key=len,reverse=True)
GOV=set('federal government defense usa us of america americas north public sector the company co and inc corp group holdings holding technologies services solutions'.split())
OK1=set('federal government defense usa us america americas north public sector company holdings holding group'.split())
def tick(n):
    c=core_name(n)
    for h in ORD:
        if c==h.strip() or c.startswith(h.strip()+' '): return HAND[h]
    if c in full: return full[c]
    w=c.split()
    for i in range(len(w)-1,0,-1):
        p=' '.join(w[:i]); rest=w[i:]
        if p in full and ((i>=2 and not set(w[:i])<=GEN and p.split()[1] not in GEN) or all(x in OK1 for x in rest)): return full[p]
    k=key(n)
    if k in ky and len(k.split())>1: return ky[k]
    return ''
def load(kind,years=range(2018,2027)):
    o=[]
    for y in years:
        for f in glob.glob(D+f'gov_{kind}_{y}_days.csv.xz'): o.append(pd.read_csv(f,dtype={'who':str,'uei':str}))
    d=pd.concat(o); m={n:tick(n) for n in d.who.dropna().unique()}; d['t']=d.who.map(m).fillna(''); return d,m
