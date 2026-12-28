import sys,csv,re; sys.path[:0]=['/home/claude/news','/home/claude/ai-fund-tracker']
import warnings; warnings.filterwarnings('ignore')
from mkphr import P; from wordfreq import zipf_frequency as zf
from collector.headlines import core_name,plain,_read
L='/home/claude/ai-fund-tracker/data/labels/'
order=[r['trend'] for r in _read(L+'trends.csv') if r['trend']!='Other']
with open(L+'trend_phrases.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['trend','phrases','phrases_with_a_business_word']); [w.writerow([t,*P[t]]) for t in order]
SUF=set('company companies group grp international intl technologies technology tech industries systems enterprises global trust reit bancorp bancshares financial partners pharmaceuticals pharmaceutical therapeutics pharma biosciences energy resources software networks electronics motors labs corporation'.split())
BIGN=set('apple oracle visa meta uber target ford boeing intel amazon tesla block gap snap zoom shell chevron delta disney merck honeywell caterpillar deere coinbase square match kroger lowe s dell cisco qualcomm broadcom citi citigroup comcast nike sony toyota honda roku microsoft walmart costco starbucks netflix arm'.split())
BLOCK=set('now news best next post support bill dow national american global general united public central one us team root open life core big home house energy health city world trade gold silver strategy chase spirit frontier sun star unity match gap real local social green blue black red white orange progress summit premier allied independent farmers citizens people digital smart future vision focus insight impact joint today travel time trust capital china japan india canada asia europe southern northern western eastern pacific atlantic texas california florida deal debt market markets money bank banks oil gas water air land sea space earth moon power light street crypto bitcoin media games sports music radio film movie video data cloud ai apps web net mobile phone wireless semiconductor medical pharma bio biotech drug vaccine cancer heart brain gene cell cells blood skin eye vital natural organic fresh farm food foods drink beer wine coffee tea sugar victory carnival express southwest first mission alliance universal standard regions key hope monarch core live nation progressive elevance chubb cooper donaldson ouster tapestry schmid morningstar bullish hub compass open door rush ball crown gen on well tower vital farms bright horizons sweet green'.split())-{'southwest','carnival','unity','chubb','elevance','live','nation'}
AL={'google':('GOOGL','business'),'facebook':('META','business'),'delta':('DAL','business'),'tencent':('700 HK','alone'),'foxconn':('2317 TT','alone'),'tenable':('TENB','stock'),'ceva':('CEVA','stock'),'alibaba':('BABA','alone'),'instagram':('META','business'),'tsmc':('TSM','alone'),'amd':('AMD','alone'),'jpmorgan':('JPM','alone'),'jpmorgan chase':('JPM','alone'),'eli lilly':('LLY','alone'),'lilly':('LLY','business'),'novo nordisk':('NVO','alone'),'sk hynix':('000660 KS','alone'),'samsung':('005930 KS','business'),'supermicro':('SMCI','alone'),'super micro':('SMCI','alone'),'sandisk':('SNDK','alone'),'western digital':('WDC','alone'),'goldman':('GS','alone'),'exxon':('XOM','alone'),'exxonmobil':('XOM','alone'),'ibm':('IBM','alone'),'ge aerospace':('GE','alone'),'ge vernova':('GEV','alone'),'spacex':('SPCX','alone'),'anthropic':('ANT','alone'),'mcdonald s':('MCD','alone'),'lowe s':('LOW','alone'),'at t':('T','alone'),'t mobile':('TMUS','alone'),'verizon':('VZ','alone'),'ups':('UPS','business'),'fedex':('FDX','alone'),'gm':('GM','business'),'general motors':('GM','alone'),'youtube':('GOOGL','business'),'waymo':('GOOGL','business'),'coca cola':('KO','alone'),'pepsi':('PEP','alone'),'pepsico':('PEP','alone'),'procter gamble':('PG','alone'),'p g':('PG','business'),'j j':('JNJ','alone'),'johnson johnson':('JNJ','alone'),'bank of america':('BAC','alone'),'wells fargo':('WFC','alone'),'citi':('C','business'),'citigroup':('C','alone'),'morgan stanley':('MS','alone'),'unitedhealth':('UNH','alone'),'warner bros discovery':('WBD','alone'),'tiktok':(None,''),'cash app':('XYZ','business'),'bytedance':(None,''),'asml':('ASML','alone'),'arm holdings':('ARM','alone'),'hewlett packard enterprise':('HPE','alone'),'hpe':('HPE','alone'),'hp':('HPQ','business'),'rtx':('RTX','alone'),'raytheon':('RTX','alone'),'l3harris':('LHX','alone'),'berkshire hathaway':('BRK/B','alone'),'3m':('MMM','alone'),'dollar general':('DG','alone'),'dollar tree':('DLTR','alone'),'home depot':('HD','alone'),'best buy':('BBY','alone'),'american airlines':('AAL','alone'),'united airlines':('UAL','alone'),'delta air lines':('DAL','alone'),'southwest airlines':('LUV','alone'),'spirit airlines':(None,''),'american express':('AXP','alone'),'capital one':('COF','alone'),'charles schwab':('SCHW','alone'),'schwab':('SCHW','alone'),'robinhood':('HOOD','alone'),'rocket lab':('RKLB','alone'),'palo alto networks':('PANW','alone'),'coreweave':('CRWV','alone'),'lululemon':('LULU','alone'),'under armour':('UAA','alone'),'live nation':('LYV','alone'),'taco bell':('YUM','alone'),'kfc':('YUM','alone'),'yum brands':('YUM','alone'),'kraft heinz':('KHC','alone'),'general mills':('GIS','alone'),'philip morris':('PM','alone'),'union pacific':('UNP','alone'),'norfolk southern':('NSC','alone'),'northrop grumman':('NOC','alone'),'lockheed':('LMT','alone'),'lockheed martin':('LMT','alone'),'general dynamics':('GD','alone'),'bristol myers squibb':('BMY','alone'),'bristol myers':('BMY','alone'),'sherwin williams':('SHW','alone'),'waste management':(None,''),'news corp':('NWSA','alone'),'fox corp':('FOXA','alone'),'new york times':(None,''),'nvidia s':(None,''),'electronic arts':('EA','alone'),'take two':('TTWO','alone'),'check point':('CHKP','alone'),'check point software':('CHKP','alone')}
rows=[r for r in _read(L+'trend_stocks.csv') if r['trend']!='Other']; tk={}
for r in rows: t=re.sub(r' (US|UQ|UN|UW)$','',r['ticker']); tk.setdefault(t,r)
words={}; use={}
for r in rows:
    c=core_name(r['name']); w=c.split()
    if not w: continue
    v=list(w)
    while len(v)>1 and v[-1] in SUF: v.pop()
    use.setdefault(' '.join(w),[]).append(r); use.setdefault(' '.join(v),[]).append(r)
    if len(v)>1 and len(v[0])>=5 and zf(v[0],'en')<3.0: use.setdefault(v[0],[]).append(r)
import os,json
DEMOTE=set(json.load(open('/home/claude/news/demote.json'))) if os.path.exists('/home/claude/news/demote.json') else set()
def rule(x):
    w=x.split()
    if len(w)==1:
        if x in BIGN: return 'business'
        if len(x)<=3: return 'stock'
        if zf(x,'en')>=3.3: return 'stock'
        return 'alone'
    return 'alone' if len(w)>2 or min(zf(a,'en') for a in w)<4.0 else 'business'
DROP={'s p','quantum computing','space exploration','space exploration technologies','anthropic pbc restricted','bullish','donaldson','ouster','tapestry','schmid','morningstar','delta'}
STOCKONLY={'shell','target','block','visa','3m','snap','ups','arm','imax','tenable','knowles','match','gap','square','unity','toast','okta x'}
BANK={'goldman','goldman sachs','jpmorgan','jpmorgan chase','morgan stanley','bank of america','citi','citigroup','wells fargo','ubs','hsbc','barclays','deutsche bank','blackrock','moody s','evercore','raymond james','jefferies','mizuho','nomura','stifel','piper sandler','schwab','charles schwab','bnp paribas','societe generale','santander','standard chartered','rbc','royal bank of canada','td bank','scotiabank','macquarie'}
out={}
for x,rs in use.items():
    if x in BLOCK or x in DROP or len(x)<3 or x in AL: continue
    ids={core_name(r['name']).split()[0]+' '+(core_name(r['name']).split()+['',''])[1] for r in rs}
    if len(ids)>1 and len({r['trend'] for r in rs})>1: continue
    ru='stock' if x in STOCKONLY else 'bank' if x in BANK else rule(x)
    if x in DEMOTE and ru!='bank': ru='stock'
    if x in ('new york','bank of','first national','american','first'): continue
    for r in rs: out.setdefault(r['id'] or r['ticker'],[r,{}])[1][x]=ru
miss=[]
for a,(t,ru) in AL.items():
    if not t: continue
    r=tk.get(t) or tk.get(t.replace('/','.')) or next((q for q in rows if q['ticker'].startswith(t+' ')),None)
    if r is None: miss.append((a,t)); continue
    out.setdefault(r['id'] or r['ticker'],[r,{}])[1][a]='stock' if a in STOCKONLY else 'bank' if a in BANK else ru
SHOW={'ANT':'Anthropic','SPCX':'SpaceX','GOOGL':'Google','GOOG':'Google','META':'Meta','TSM':'TSMC','AMD':'AMD','IBM':'IBM','JPM':'JPMorgan','LLY':'Eli Lilly','YUM':'Yum Brands','T':'AT&T','JNJ':'Johnson & Johnson','LOW':'Lowe\'s','MCD':'McDonald\'s','COF':'Capital One','PG':'Procter & Gamble','GEV':'GE Vernova','UPS':'UPS','XOM':'Exxon','ASML':'ASML','SMCI':'Super Micro','MCO':'Moody\'s','SPGI':'S&P Global','XYZ':'Block','2317 TT':'Foxconn','700 HK':'Tencent','OPAI':'OpenAI'}
def nice(n):
    c=core_name(n); return ' '.join(x.upper() if len(x)<=3 and x not in('the','of','and','for') else x.capitalize() for x in c.split())
with open(L+'company_words.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['id','ticker','company','words'])
    for i,(r,d) in out.items(): w.writerow([i,r['ticker'],SHOW.get(re.sub(r' (US|UQ|UN|UW)$','',r['ticker']),nice(r['name'])),'|'.join(f'{k}:{v}' for k,v in d.items())])
print(len(rows),'stocks',len(out),'with words','aliases not found',miss)
