import pandas as pd,numpy as np,pickle,os,re
A='/home/claude/quantsoftware/quantsoftwaretoolkit/QSTK/QSData/Yahoo/';Bm='/home/claude/willhjw/big_movers/collected_stocks/';Cc='/home/claude/101story/studyml/TimeseriesTutorial/stock-data/'
SPx,_=pickle.load(open('/home/claude/long/SP.pkl','rb')); SPx.index=pd.to_datetime(SPx.index.astype(str)); cal,sy,C,H,V,R=pickle.load(open('/home/claude/algo/px.pkl','rb')); PX=pd.DataFrame(R,index=pd.to_datetime(cal),columns=sy)
TH={
'Internet stocks':'AMZN YHOO EBAY PCLN AKAM ETFC CNET EXPE IACI RNWK VRSN CMGI INSP EELN ELNK MCHX DCLK',
'Fiber and network gear':'JDSU CIEN CSCO GLW JNPR FNSR EXTR TLAB ADCT LU NT SCMR PMCS AMCC VTSS BRCM SONS HLIT',
'Gene research biotech':'HGSI MLNM INCY CRA AFFX MYGN VRTX GILD BIIB AMGN CELG REGN',
'For-profit colleges':'APOL COCO ESI CECO STRA DV EDMC LOPE LRN',
'Defense':'LMT NOC RTN GD LLL RTX LHX HII',
'Homebuilders':'DHI LEN PHM TOL KBH NVR HOV BZH MTH RYL SPF MDC CTX',
'Gold miners':'NEM ABX GG AEM KGC GOLD HMY GFI AU WPM FNV B',
'China internet':'SINA SOHU NTES BIDU CTRP QIHU YOKU VIPS BABA JD PDD TCOM',
'Steel':'X NUE AKS STLD CMC MT CLF ATI SCHN',
'Coal':'BTU ACI CNX MEE ANR WLT JRCC ICO AMR HCC ARCH CNR',
'Copper and iron':'FCX RIO BHP VALE TCK CLF SCCO TECK PCU',
'Oil and gas':'XOM CVX OXY EOG DVN CHK APA HAL SLB NOV RIG XTO COP',
'Dry bulk ships':'DRYS EXM GNK EGLE DSX SBLK TBSI NM',
'Solar':'FSLR SPWR STP ESLR ENER TSL YGE JASO LDK CSIQ SOL JKS SCTY ENPH SEDG RUN WFR',
'Fertilizer and seeds':'POT MOS CF AGU MON TRA SQM CMP NTR CTVA',
'Macau casinos':'LVS WYNN MGM MLCO',
'Smartphones':'AAPL RIMM PALM GRMN QCOM SWKS HTC SIMO CRUS',
'Early cloud':'CRM VMW FFIV RVBD NFLX AKAM RAX N RHT CTXS',
'Rare earths':'MCP REE AVL MP USAR LYC TMC',
'3D printing':'DDD SSYS XONE VJET PRLB NNDM DM',
'Big biotech':'ALXN REGN BIIB CELG GILD AMGN VRTX PCYC INCY ILMN ICPT',
'Social media':'FB LNKD TWTR YELP P GRPN ZNGA SNAP PINS META',
'Shale oil':'CLR EOG PXD CXO WLL OAS KOG COG RRC SLCA EMES HCLP FANG',
'Airlines':'DAL LUV ALK UAL AAL JBLU SAVE HA',
'Hot restaurants':'CMG PNRA BWLD DPZ SBUX TXRH SHAK CAVA WING BROS',
'Energy drinks and coffee':'HANS MNST GMCR CELH',
'Big Tech':'FB AMZN NFLX GOOGL AAPL MSFT META',
'Cannabis':'TLRY CGC CRON ACB CWEB GTBIF CURLF TCNNF CARA GWPH',
'Crypto':'RIOT MARA MSTR COIN OSTK CLSK HUT IREN CIFR HOOD',
'AI chips':'NVDA AMD AVGO TSM ALAB MRVL ARM CRDO',
'Chip machines':'AMAT LRCX KLAC ASML TER ENTG ONTO',
'Cloud software':'CRM NOW SHOP TEAM WDAY VEEV DDOG SNOW HUBS TWLO MDB OKTA NET ADBE',
'Stay at home':'ZM PTON DOCU ETSY ROKU TDOC CHWY NFLX W',
'Vaccines':'MRNA BNTX NVAX PFE',
'Electric cars':'TSLA NIO LI XPEV KNDI FSR LCID RIVN QS PLUG BLNK CHPT WKHS',
'Clean hydrogen':'PLUG BE FCEL BLDP',
'Meme stocks':'GME AMC BB KOSS BBBY',
'Container ships':'ZIM DAC MATX GSL',
'Weight loss drugs':'LLY NVO VKTX',
'Memory chips':'MU SNDK WDC STX RMBS',
'AI power':'VST CEG GEV TLN NRG',
'Nuclear and uranium':'CCJ OKLO SMR LEU UEC UUUU NNE DNN BWXT',
'Optics':'LITE COHR AAOI CIEN GLW FN',
'Cybersecurity':'CRWD PANW ZS FTNT NET S OKTA CYBR FEYE CHKP',
'Quantum':'IONQ RGTI QBTS QUBT',
'Space':'RKLB ASTS LUNR RDW PL IRDM SPCE',
'Robots and automation':'ISRG ROK CGNX TER SYM IRBT',
}
def rd(p,dc,cc):
    
    x=pd.read_csv(p); 
    if dc not in x or cc not in x: return pd.Series(dtype=float)
    x=x[[dc,cc]].dropna(); x[cc]=pd.to_numeric(x[cc],errors='coerce'); x[dc]=pd.to_datetime(x[dc],errors='coerce'); x=x.dropna()
    x=pd.Series(x[cc].values,index=pd.to_datetime(x[dc])); return x[~x.index.duplicated()].sort_index()
def ret(t):
    """daily returns, best source first for each stretch"""
    S={}
    p=Cc+f'Stocks/{t.lower()}.us.txt'
    if os.path.exists(p) and os.path.getsize(p)>200: S['K']=rd(p,'Date','Close')
    if t in SPx: S['S']=SPx[t].dropna()
    if os.path.exists(A+t+'.csv'): S['Q']=rd(A+t+'.csv','Date','Adj Close')
    if os.path.exists(Bm+t+'.csv'): S['M']=rd(Bm+t+'.csv','DateTime','Close')
    out={k:s.pct_change() for k,s in S.items()}
    if t in PX: out['P']=PX[t].dropna()
    return S,out
if __name__=='__main__':
    for k,v in TH.items():
        o=[]
        for t in v.split():
            S,r=ret(t); o.append(t+':'+','.join(f"{a}{str(x.dropna().index[0])[2:4]}-{str(x.dropna().index[-1])[2:4]}" for a,x in r.items() if len(x.dropna())) if r else t+':-')
        print(k,'|',' '.join(o))
