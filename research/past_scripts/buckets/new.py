from parse import *
import numpy as np
W=lambda s:[x.replace('_',' ') for x in s.split()]
SPLIT={
'Immune system drugs':W('ANAB ARQT CLDX CLYM DMRA DNTH IFRX IMUX IMVT JBIO KNSA KYMR LYCA ORKA QTTB RIGL RNAC SYRE TGTX TRAX UPB VERA VRDN ROIV OMER PHVS DERM MANE NKTR'),
'Heart, kidney and liver drugs':W('AKBA ARDX ASND CYTK MDGL MLYS NAMS KARD LQDA INSM PROK MIRM TVTX LXRX EWTX AVRX AVLN PVLA IRON COAG'),
'Rare disease and specialty drugs':[],
'Gold, silver and platinum':W('AGI ARIS CDE HL NEM RGLD WPM_CN FNV_CN IMP SSW_SJ @OR'),
'Steel, copper, aluminum and coal':W('AMR CNR HCC 1088_HK'),
'Oil field services':W('FET FTI HAL HMH HOS NE NOV OII SLB TDW TS WFRD XPRO DNOW WOR_AU'),
'Big banks':W('BAC C JPM WFC TD ING USB PNC 600036_C1 3988_HK 939_HK 055550_KS 086790_KS 105560_KS'),
'Restaurants':W('ARMK BROS CAVA CMG DPZ EAT LKNCY MCD SBUX TXRH WING YUM YUMC 6862_HK'),
'Airlines, hotels and casinos':W('ALWN BYD CHDN CHH H HLT MAR RCL RRR TNL VIK WH WYNN 1179_HK 1928_HK 27_HK DAL LUV UAL INDIGO 003490_KS'),
'Clothes and shoes':W('BIRK CROX DECK NKE ONON RL TPR WRBY GAP URBN BURL 2020_HK 2331_HK 7936_JP'),
'Screens and displays':W('000100_C2 000725_C2 000050_CH 001399_CH 600707_CH 688538_CH DAKT 002841_CH #50'),
'Food, drinks and tobacco':W('PM 2914_JP 033780_KS'),
'Other':W('SMFT3 BX9K0K1 MCFT SWBI GEVO GPRE_UQ VBK_GR SUGI_IJ'),
}
REST={'Other new drugs':'Rare disease and specialty drugs','Metals and mining':'Steel, copper, aluminum and coal','Oil, coal and fuel':'Oil producers and refiners','Banks':'Regional banks','Trucks, trains and planes':'Railroads, trucking and shipping','Clothes and household brands':'Household, beauty and toy brands','Gadgets, screens and smart home':'Gadgets and smart home','Food and drinks':'Food, drinks and tobacco','Chemicals and packaging':'Chemicals and packaging','Homes and building':'Homebuilders and building supplies','Wind and other clean power':'Wind and geothermal','Rare earths':'Rare earths','Hospitals and health insurers':'Hospitals and health insurers','Industrial supplies':'Industrial supplies'}
def final(s):
    h,f,a=home(s)
    if h in topic or h is None: return h,f,a
    t=s['ticker'].strip(); n=short(s['name']); i='#%d'%odd.index(s) if s in odd else None
    for k,v in SPLIT.items():
        if t in v or i in v or (h=='Metals and mining' and k.startswith('Gold') and n.startswith('OR ROY')): return k,f,a
    return REST.get(h,h),f,a
if __name__=='__main__':
    sys.path.insert(0,'/home/claude/long'); from y26 import T as TR,days,b,ready,sr
    R=[(s,)+final(s) for s in S]; lv=TR.levels({s['ticker'].split()[0] for s in S if s['ticker'] and (len(s['ticker'].split())==1 or s['ticker'].endswith((' US',' UQ')))}); g=TR.grid(lv,days); F={s:TR._filled(a) for s,a in g.items()}
    def ex(t):
        a=F[t]; r=np.r_[0,a[1:]/a[:-1]-1][1:ready+1]; return np.clip(np.where(np.isfinite(r),r-sr[1:ready+1],np.nan),-.3,.3)
    E={t:ex(t) for t in F}; E={t:e for t,e in E.items() if np.isfinite(e).sum()>=120}
    import pandas as pd; D=pd.DataFrame(E); C=D.corr(min_periods=100)
    G=collections.defaultdict(list)
    for s,h,_,_ in R: G[h].append(s['ticker'].split()[0] if s['ticker'] and (len(s['ticker'].split())==1 or s['ticker'].endswith((' US',' UQ'))) else None)
    def coh(m):
        m=[x for x in m if x in C.index]; 
        if len(m)<4: return len(m),np.nan
        c=C.loc[m,m].values; iu=np.triu_indices(len(m),1); return len(m),np.nanmean(c[iu])
    rnd=np.nanmean(C.values[np.triu_indices(len(C),1)]); print('random pair %.3f'%rnd)
    q=[coh(G[t])[1] for t in topic]; print('100 topics cohesion: 10%% %.2f median %.2f'%(np.nanpercentile(q,10),np.nanmedian(q)))
    for k,v in sorted(G.items(),key=lambda x:-len(x[1])):
        if k not in topic: n,c=coh(v); print(f'{str(k):40s} all {len(v):3d} priced {n:3d} together {c:.3f}')
KEEP_OUT={'Rare disease and specialty drugs','Gadgets and smart home',"Can't tell yet",'Other'}
def trend(s):
    h,f,a=final(s); t=s['ticker'].strip()
    if h is None: return 'Not a stock',f,a
    if h in KEEP_OUT or t in ('LAUR','YDUQ3','9901 HK'): return 'Other',f,a
    return {'Services and schools':'Business services'}.get(h,h),f,a
OV={}
for h,r in {'Power chips':'MPWR ON','Data-moving chips':'SMTC','Electric cars':'TSLA','Web traffic and edge':'NET','Grid builders':'MTZ PRIM PWR','Smart farm and heavy machines':'CAT','Ads and social media':'META','Defense electronics':'HO_FP','China internet':'700_HK','Grid equipment':'SU_FP','Stores':'WMT COST TGT','Homebuilders and building supplies':'MLM VMC CRH','Phone and cable companies':'TMUS T VZ AMT CCI SBAC CMCSA','Railroads, trucking and shipping':'UPS FDX CHRW WAB','Investment firms':'BX SCHW STT','Big banks':'COF','Hospitals and health insurers':'CVS','Oil producers and refiners':'EOG COP DVN VNOM','Oil field services':'BKR','Airlines, hotels and casinos':'ABNB BKNG EXPE','Car parts and tires':'LEA BWA ALV APTV GNTX VC PHIN MGA','Clothes and shoes':'FIGS'}.items():
    for x in W(r): OV[x]=h
_t=trend
def trend(s):
    h,f,a=_t(s); n=OV.get(s['ticker'].strip())
    if n and n!=h: a=[h]+[x for x in a if x!=n]; f='main' if n not in topic or n in [b for b,k in cands(s) if k=='main'] else 'part'; h=n
    if h=='Airlines, hotels and casinos': h='Airlines, hotels, travel and casinos'
    return h,f,a
NEW=[('Health','Cancer drugs','Companies whose main work is new cancer treatments'),('Health','Immune system drugs','Drugs for conditions where the body attacks itself, and for swelling'),('Health','Heart, kidney and liver drugs','New drugs for the heart, kidneys, liver and hormones'),('Health','Hospitals and health insurers','Running care, paying for it, and delivering medicine'),
('Money','Big banks','The largest banks'),('Money','Regional banks','Smaller and local banks'),('Money','Insurance','Selling and brokering insurance'),('Money','Investment firms','Managing money and running private funds'),
('Energy and materials','Oil producers and refiners','Pumping oil and gas and turning it into fuel'),('Energy and materials','Oil field services','Drilling gear and crews'),('Energy and materials','Gold, silver and platinum','Mining precious metals'),('Energy and materials','Steel, copper, aluminum and coal','Making and mining everyday metals, and the coal for steel'),('Energy and materials','Rare earths','Hard-to-get metals for magnets, chips and weapons'),('Energy and materials','Chemicals and packaging','Basic chemicals, fertilizer, plastics and boxes'),
('Power','Wind and geothermal','Wind turbines, wind farms and heat from the ground'),
('Everyday economy','Food, drinks and tobacco','Farming, packaged food and drinks'),('Everyday economy','Restaurants','Restaurant and coffee chains'),('Everyday economy','Stores','Shops, from groceries to car dealers'),('Everyday economy','Clothes and shoes','Clothing and shoe brands'),('Everyday economy','Household, beauty and toy brands','Things people buy for the home'),('Everyday economy','Airlines, hotels, travel and casinos','Travel and nights out'),('Everyday economy','Homebuilders and building supplies','Building homes, and the materials'),('Everyday economy','Real estate','Owning and renting out buildings'),('Everyday economy','Railroads, trucking and shipping','Moving goods'),('Everyday economy','Phone and cable companies','Phone, internet and cell towers'),('Everyday economy','News and TV','News, TV and publishing'),('Everyday economy','Business services','Waste pickup, staffing, inspections and other work for companies'),('Everyday economy','Industrial supplies','Tools, parts and machines for factories and buildings'),
('Robots and transport','Car parts and tires','Parts for car makers'),('Optics and parts','Screens and displays','Making TV, phone and sign screens')]
