from cmp import *
FX={
'Business apps':'CCSI 688111_CH','Factory automation':'IMI_LN AME','Lab tools':'OXIG_LN MRVI IQV 2359_HK IDXX TECN_SW OABI','Industrial supplies':'VNT ITT DOV FLS GPGI MFP','Circuit boards and assembly':'301377_CH','Fiber and cable':'5803_JP',
'Chip factories':'@WIN_SEMI','Chip materials':'5333_JP','Other':'HPQ 688775_CH DUOL ADEA LIF','IT services':'6701_JP 6702_JP','Homebuilders and building supplies':'CSL','Phone and cable companies':'017670_KS 9432_JP @ORANGE','Data platforms':'TDC','Regular utilities':'ENGI_FP',
'Aircraft parts':'RR/_LN 7013_JP DPC','Big defense':'7011_JP R3NK_GR GHM','Uranium':'SLX_AU LTBR STDN NUCL','Big drug makers':'@ROCHE GRFS','Wind and geothermal':'ORA','Chemicals and packaging':'CTVA VYLR','Oil field services':'WTTR AROC','Business services':'EXPO',
'Defense electronics':'EVLV AXON','AI model makers':'9984_JP','Online shopping':'4755_JP NXH','Electric cars':'BY6_GR','Medical devices':'SYK TMCI OFIX BFLY','Immune system drugs':'AVRX PTGX ARGX','Cancer drugs':'DMRA ONC','Heart, kidney and liver drugs':'KROS',
'Food, drinks and tobacco':'SCHO_DC','Clothes and shoes':'300979_C2','Hospitals and health insurers':'OSCR BTSG PRVA','Airlines, hotels, travel and casinos':'CLVB_GR ATAT','Real estate':'ZG 2423_HK','Insurance':'EVER MAX LMND POLICYBZ_IN','Investment firms':'RITM','Online lending':'HAPN'}
M={}
for h,r in FX.items():
    for x in r.split(): M[x.replace('_',' ')]=h
def last(s):
    h,f,a=trend(s); t=re.sub(r' \(.*','',s['ticker'].strip()); n=short(s['name']); new=None
    for k,v in M.items():
        if k.startswith('@') and n.startswith(k[1:]): new=v
    if not new and not (n.startswith('ROCHE') or n.startswith('ORANGE')): new=M.get(t)
    if t=='3105 TT': new='Chip factories'
    if new and new!=h: a=[h]+[x for x in a if x!=new] if h!='Other' else a; h=new
    return h,a
WRONG=set('ASM WISE OR DG UMI MIN MWG MBB ROP CTEC'.split())|{'095340 KS','095610 KS','101490 KS','084370 KS'}
WEB={'347700 KS','095340 KS','VYLR','GPGI'}
def how(s):
    n=short(s['name']); t=s['ticker']
    if t in WEB or n.startswith('HUNAN TALKWEB') or n.startswith('SIMA TECH'): return 'web search Dec 26, 2026'
    if s['id'] not in P or not P[s['id']].get('d'): return 'not checked: no current description found'
    if t in('ROP','DG','OR','ORA') and not n.startswith(('ROCHE','VINCI','L\'OREAL','ORANGE')): return 'company description Dec 26, 2026'
    if t in WRONG or n.startswith(('ROCHE','VINCI',"L'OREAL",'ORANGE','SUZHOU A')): return 'not checked: no current description found'
    return 'company description Dec 26, 2026'
if __name__=='__main__':
    import csv
    os.chdir('/home/claude/ai-fund-tracker'); R=[(s,)+last(s) for s in S]; used={re.sub(r' \(.*','',s['ticker'].strip()) for s in S}; print('not found',[k for k in M if k not in used and not k.startswith('@')])
    ok=set(topic)|{n for _,n,_ in NEW}|{'Other','Not a stock'}; print(set(h for _,h,_ in R)-ok); c=collections.Counter(h for _,h,_ in R); print('100:',sum(c[t] for t in topic),'new 30:',sum(c[n] for _,n,_ in NEW),'other',c['Other'],'empty',[t for t in ok if not c[t]]); print(collections.Counter(how(s) for s in S))
    old={r['id']:r['trend'] for r in csv.DictReader(open('data/labels/trend_homes.csv'))}; print('changed by the check',sum(old[s['id']]!=h for s,h,_ in R)); print([(s['ticker'],old[s['id']],h) for s,h,_ in R if short(s['name']).startswith(('ORANGE','ORMAT','ROCHE','ROPER','WIN SEMI','VINCI','DOLLAR GEN'))])
    with open('data/labels/trend_homes.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(['id','ticker','name','trend','also','date','checked'])
        for s,h,a in sorted(R,key=lambda x:(x[1],x[0]['ticker'],x[0]['id'])): w.writerow([s['id'],s['ticker'],s['name'],h,'; '.join(a),'2026-12-26',how(s) if h!='Not a stock' else ''])
