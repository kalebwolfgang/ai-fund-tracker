import pandas as pd,re,unicodedata,collections,pickle
from wordfreq import zipf_frequency as zf
A='/home/claude/ai-fund-tracker/data/'
SUF=set('inc incorporated corp corporation co company companies ltd limited plc llc lp sa ag nv se ab asa oyj spa s.p.a holdings holding group grp class cl a b c com common stock shs shares ord ordinary adr ads the de sponsored spon new trust reit usd bhd tbk kk pte partners unit reg registered voting non npv par usd.0001 eur h series international intl technologies technology industries systems enterprises global'.split())
HARD=set('inc incorporated corp corporation co ltd limited plc llc lp sa ag nv se ab asa oyj spa holdings holding class cl a b c com common stock shs shares ord ordinary adr ads the sponsored spon new usd npv par reg series unit'.split())
def norm(s):
    s=unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower().replace("'s",' s').replace('&',' ').replace('.com',' com')
    s=re.sub(r'\(.*?\)|/.*$',' ',s); return re.sub(r'[^a-z0-9]+',' ',s).split()
def strip(w,S):
    w=list(w)
    while w and (w[-1] in S or re.fullmatch(r'\d*|usd\d*',w[-1])): w.pop()
    while w and w[0]=='the': w=w[1:]
    return w
k=pd.read_csv(A+'sec_funds/stocks.csv.xz'); s=pd.read_csv(A+'labels/trend_stocks.csv')
T=collections.defaultdict(list)  # ticker -> names
ent=[]  # (entity id, names, ticker)
for r in k.itertuples(): ent.append(('K:'+str(r.k),str(r.name),str(r.ticker)))
for r in s.itertuples(): ent.append(('T:'+str(r.id if isinstance(r.id,str) else r.ticker),str(r.name),str(r.ticker)))
ETF=re.compile(r'\b(etf|fund|trust|ishares|spdr|vanguard|proshares|direxion|index|portfolio|notes?|bond|swap|future)\b',re.I)
full=collections.defaultdict(set); short=collections.defaultdict(set); core={}
for e,n,t in ent:
    if ETF.search(n) and not re.search(r'real estate|realty|properties|northern trust|bank',n,re.I): continue
    w=strip(norm(n),HARD); v=strip(w,SUF)
    if not w: continue
    f=' '.join(w); core[e]=f
    full[f].add(e)
    v=v or w
    x=' '.join(v)
    if len(x)>=3: short[x].add(e)
    if len(v)>1 and len(v[0])>=5 and zf(v[0],'en')<3.0: short[v[0]].add(e)
key=lambda e:core[e].split()[0]
def one(es):  # same company under several ids is fine
    return len({' '.join(core[e].split()[:2]) for e in es})<=1 or len(es)<=1
AL={'google':'alphabet','facebook':'meta platforms','meta':'meta platforms','tsmc':'taiwan semiconductor','amd':'advanced micro devices','jpmorgan':'jpmorgan chase','at t':'at t','ups':'united parcel service','gm':'general motors','ford':'ford motor','boeing':'boeing','eli lilly':'eli lilly','lilly':'eli lilly','merck':'merck','p g':'procter gamble','procter gamble':'procter gamble','coca cola':'coca cola','pepsi':'pepsico','sk hynix':'sk hynix','samsung':'samsung electronics','super micro':'super micro computer','supermicro':'super micro computer','sandisk':'sandisk','western digital':'western digital','j j':'johnson johnson','johnson johnson':'johnson johnson','bofa':'bank of america','goldman':'goldman sachs','exxon':'exxon mobil','ibm':'international business machines','ge':'general electric','crowdstrike':'crowdstrike','palo alto':'palo alto networks','sofi':'sofi technologies','astrazeneca':'astrazeneca','asml':'asml','hp':'hp','hpe':'hewlett packard enterprise','ast spacemobile':'ast spacemobile','c3 ai':'c3 ai','micron':'micron technology','intel':'intel','arm':'arm','spacex':'space exploration'}
FIN=set('stock stocks shares share earnings revenue profit profits sales ceo q1 q2 q3 q4 results guidance forecast ipo investors investor analyst analysts upgrade downgrade rally surge surges surged soar soars soared plunge plunges plunged tumble tumbles jumps jump falls drop drops buy sell bullish bearish market nasdaq valuation dividend buyback deal acquisition acquire merger wall street'.split())
NEAR=set('stock stocks shares share earnings revenue ceo inc corp q1 q2 q3 q4 investors'.split())
BIGN=set('apple oracle visa meta uber target ford boeing intel amazon tesla block gap snap zoom shell chevron delta disney merck honeywell caterpillar deere coinbase square match kroger lowe dell cisco qualcomm broadcom nvidia citi citigroup comcast nike general motors sony toyota honda roku'.split())
BLOCK=set('now news investor best monday next post support bill dow nasdaq bullish fintech acquisition|power reit|renewable energy|car group|china international|first|second|national|american|global|general|united|public|central|new york times|american international|one|us|team|root|open|life|core|life time|big|home|house|energy|health|city|world|world kinect|trade|gold|silver|strategy|chase|spirit|frontier|sun|star|unity|match|match group|gap|lands end|real|local|social|green|blue|black|red|white|orange|progress|summit|premier|allied|independent|farmers|citizens|people|digital|smart|future|vision|focus|insight|impact|cars com|joint|today|travel|time|trust|capital|china|japan|india|canada|asia|europe|latin america|new england|southern|northern|western|eastern|pacific|atlantic|texas|california|florida|new york|deal|debt|market|markets|money|bank|banks|oil|gas|water|air|land|sea|space|earth|moon|power|light|the street|street|crypto|bitcoin|tech|media|games|sports|music|radio|tv|film|movie|video|data|cloud|ai|apps|web|net|mobile|phone|wireless|semiconductor|semiconductors|medical|pharma|bio|biotech|drug|vaccine|cancer|heart|brain|gene|cell|cells|blood|bone|skin|eye|vital|natural|organic|fresh|farm|food|foods|drink|beer|wine|coffee|tea|sugar|salt|pizza|burger|chicken'.split('|')+'now news investor best monday next post support bill dow nasdaq bullish'.split())
D={}  # phrase -> (entities, needs finance word)
for x,es in short.items():
    if not one(es): continue
    w=x.split(); if_=0; amb=(len(w)==1 and (zf(x,'en')>=3.3 or len(x)<=3)) or (len(w)==2 and min(zf(a,'en') for a in w)  >=4.0)
    if x in BLOCK: continue
    D[x]=(tuple(sorted(es)),0 if x=='rocket lab' else (2 if len(w)==1 and x not in BIGN else 1) if amb else 0)
for x,es in full.items():
    if len(x.split())>1 and one(es) and x not in BLOCK: D[x]=(tuple(sorted(es)),0 if x=='rocket lab' or len(x.split())>2 or min(zf(a,'en') for a in x.split())<4.0 else 1)
bad=[]
for a,n in AL.items():
    es=set()
    for f,z in full.items():
        if f==n or f.startswith(n+' ') : es|=z
    if es: D[a]=(tuple(sorted(es)),a in('ford','arm','meta','target','ups','hp','ge','gm','lilly','intel') and a not in('intel','lilly'))
    else: bad.append(a)
O={x:v[0] for x,v in D.items() if len(x.split())>1 or not v[1]}  # company-field names: exact
for f,es in full.items(): O.setdefault(f,tuple(sorted(es)))
if __name__=='__main__':
    print(len(ent),len(D),sum(v[1] for v in D.values()),'missing alias',bad)
    for q in('micron','micron technology','block','snowflake','nvidia','target','apple','crowdstrike','palo alto networks','rocket lab','oracle','visa','google','meta','spacex','uber','lumentum','tsmc'): print(q,D.get(q) and (len(D[q][0]),D[q][1],[core[e] for e in D[q][0]][:3]),q in O)
    import random; random.seed(1); print(random.sample([x for x,v in D.items() if not v[1] and len(x.split())==1],60))
    pickle.dump((D,O,core),open('names.pkl','wb'))
