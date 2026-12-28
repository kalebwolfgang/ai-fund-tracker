import sys; sys.path.insert(0,'/home/claude/audit')
from base import *
PX=json.load(open('/home/claude/audit/px.json'))
# ticker | to | strength C(lear)/J(udgement) | why
L='''
BW|Chip materials|C|Wrong company. This holding is Materion (chip and specialty metals), not Babcock & Wilcox, a power company with the same ticker
NANO|Cancer drugs|C|Wrong company. This is Nanobiotix, a French cancer drug maker, not Forge Nano, a battery company with the same ticker
9A9OA92|AI model makers|J|"SB Technology" is the legal name of SandboxAQ, which builds AI models and security tools
~FAR EAST INDUSTRIAL|Creative software|J|Looks like the old name of Visual China Group, which sells stock photos and video
SIE GR|Factory automation|C|Siemens is mostly factory automation, building tech and trains. Chip software is a small part
VISN|Network switches|C|Sold its cable business. What is left is Wi-Fi and network gear
DD|Chemicals and packaging|C|Spun off its chip materials business (now Qnity)
CBT|Chemicals and packaging|C|Makes carbon black for tires. Does not move with chip stocks at all
HEXAB SS|Sensors and lidar|C|Spun off its software (now Octave). What is left is measuring gear and sensors
FTV|Industrial supplies|C|Makes tools and safety software for workplaces, not network testers
AIP|Chip design software|C|Sells chip blueprints, like Arm and CEVA
OLED|Screens and displays|C|Makes the materials for OLED screens
KOPN|Screens and displays|C|Makes tiny displays, not sensors
1385 HK|Everyday chips|C|Makes smart card, meter and memory chips
SOI FP|Chip materials|C|Makes the wafers chips are built on
688234 CH|Chip materials|C|Makes silicon carbide wafers
~HANGZHOU LION|Chip materials|J|Silicon wafers are its largest product. Also makes power chips
6857 JP|Chip testing and packaging|C|Makes chip testers, the same business as Teradyne
RMBS|Memory chips|J|Now mainly sells memory chips that sit on server modules, like Montage
300394 C2|Optical transceivers|C|Makes parts for optical transceivers
300395 C2|Chip materials|J|Makes quartz for chip making, like Pacific Quartz
PRY IM|Grid equipment|C|Mostly power cables, like Nexans and NKT
CCOI|Phone and cable companies|C|Sells internet service. Does not make fiber
LUMN|Phone and cable companies|C|Sells internet and phone service. Does not make fiber
UNIT|Phone and cable companies|C|Sells internet and phone service. Does not make fiber
BDC|Connectors and small parts|J|Sells cable, connectors and factory networking, and moves with that group
6504 JP|Grid equipment|C|Mostly power and factory equipment. Chips are the smaller part
688187 CH|Railroads, trucking and shipping|C|Mostly makes drive systems for trains
LASR|Defense electronics|C|About 70% of sales are now defense lasers
LPTH|Defense electronics|C|Now mostly infrared cameras and parts for defense and drones
OTEX|Business apps|C|Sells document and data software for companies, and moves with that group
BOX|Business apps|C|File sharing software. Moves with business software, not storage hardware
DBX|Business apps|C|File sharing software. Moves with business software, not storage hardware
SPT|Business apps|C|Software for running social media accounts, like Sprinklr
GDDY|Business apps|C|Websites and tools for small businesses
IOS|Business apps|C|Websites and tools for small businesses
WIX|Business apps|J|Websites and tools for small businesses, like GoDaddy
TEMN SW|Industry software|C|Software for banks
OCTV|Industry software|C|Software for factories, plants and public safety
IOT|Industry software|C|Tracks truck fleets with software. Does not move with factory stocks at all
TRMB|Industry software|C|Now mostly construction and mapping software
688777 CH|Factory automation|C|Makes control systems for plants
NIQ|Stock exchanges and data|C|Sells data on what shoppers buy
BAND|Voice and customer service AI|C|Runs calls and texts for apps, like Twilio
CGNT|Government cyber contractors|C|Sells investigation software to governments
ATO FP|IT services|C|A large general IT company
NETC DC|IT services|C|A large general IT company
1024 HK|China internet|C|One of China's largest short video apps
TME|China internet|C|Same company as 1698 HK, which was already filed there
DCI|Industrial supplies|C|Makes filters for engines and factories
CSW|Industrial supplies|C|Makes heating, cooling and plumbing parts for contractors
WSO|Homebuilders and building supplies|C|Sells home air conditioners to contractors
ROCK|Homebuilders and building supplies|C|Mostly roofing, gutters and mailboxes
AZZ|Industrial supplies|J|Coats steel for construction
ITW|Industrial supplies|C|Makes tools, welders, kitchen gear and parts
IEX|Industrial supplies|J|Makes pumps and parts for many industries. Water is one piece
ACM|Business services|J|Designs and advises on projects. Doesn't move with data center builders
J|Business services|J|Designs and advises on projects. Doesn't move with data center builders
IPGP|Factory automation|C|Makes lasers that cut and weld metal in factories
GXO|Railroads, trucking and shipping|C|Runs warehouses for other companies, like a freight firm
HY|Smart farm and heavy machines|C|Makes forklifts
KCR FH|Smart farm and heavy machines|J|Makes cranes
PI|Everyday chips|C|Makes the chips in inventory tags
6902 JP|Car parts and tires|C|One of the largest car parts makers
204320 KS|Car parts and tires|C|Makes brakes and steering
012330 KS|Car parts and tires|C|Makes parts for Hyundai and Kia
FR FP|Car parts and tires|C|A large car parts maker
SHA0 GR|Car parts and tires|C|Mostly car parts
002472 CH|Car parts and tires|C|Makes car gears
301550 C2|Car parts and tires|C|Makes car wheel bearings
301656 C2|Car parts and tires|C|Makes motors and electronics for electric cars, not the cars
6724 JP|Other|C|Makes office and home printers, not 3D printers
YSS|Moon and space stations|C|Builds satellites. Doesn't sell images
OHB GR|Moon and space stations|J|Mostly builds satellites. Rockets are a smaller part
IDCC|Other|C|Licenses phone patents. The other patent companies are in Other
CAR|Airlines, hotels, travel and casinos|C|Rents cars to travelers
SHADOWF|Railroads, trucking and shipping|C|A parcel delivery company
688027 CH|Quantum-safe security|C|Makes quantum security gear, not quantum computers
011790 KS|Batteries and storage|J|Mostly copper foil for regular batteries
ELI BB|Regular utilities|C|A power line operator with set rates. The others like it are in utilities
H CT|Regular utilities|C|A power line operator with set rates. The others like it are in utilities
RED SM|Regular utilities|C|A power line operator with set rates. The others like it are in utilities
TRN IM|Regular utilities|C|A power line operator with set rates. The others like it are in utilities
GMED|Medical devices|C|Mostly spine implants
CARL|Medical devices|C|Makes custom spine implants
VREX|Medical devices|C|Makes parts for X-ray machines
LH|Hospitals and health insurers|C|Runs everyday medical labs. Cancer tests are a small part
DGX|Hospitals and health insurers|C|Runs everyday medical labs. Cancer tests are a small part
LFST|Hospitals and health insurers|C|Runs mental health clinics
RDNT|Hospitals and health insurers|C|Runs imaging centers
OSUR|Lab tools|J|Makes HIV tests and sample kits, not cancer tests
BIIB|Big drug makers|C|A large drug company, and moves with that group
RLAY|Cancer drugs|C|Its main drug is for breast cancer
STTK|Immune system drugs|C|Switched to bowel and immune disease
068270 KS|Big drug makers|C|Sells copies of large brand-name drugs, not vaccines
BBIO|Heart, kidney and liver drugs|C|Its main product is a heart drug
SPRB|Brain drugs|C|Its lead drug is for a childhood brain disease
6446 TT|Cancer drugs|C|Sells a blood cancer drug
PVLA|Immune system drugs|J|Skin drugs. The other skin drug companies are there
GALD|Big drug makers|J|A large skin care and skin drug company
300255 C2|Big drug makers|J|Sells blood thinners and other regular drugs
ENTA|Vaccines|J|Infection drugs. Vir and Siga are already there
AVIR|Vaccines|J|Infection drugs. Vir and Siga are already there
ALRM|Industry software|C|Software for alarm companies
SMRT|Industry software|J|Software for apartment owners
ADT|Business services|J|Alarm monitoring, like Secom
REZI|Industrial supplies|J|Makes home controls and safety products
NSSC|Industrial supplies|J|Makes locks and alarms, like Allegion
6690 HK|Household, beauty and toy brands|C|Home appliances
000333 C2|Household, beauty and toy brands|C|Home appliances
066570 KS|Household, beauty and toy brands|C|Home appliances and TVs
688169 C1|Household, beauty and toy brands|C|Robot vacuums
603486 C1|Household, beauty and toy brands|C|Robot vacuums
CROMPTO|Household, beauty and toy brands|C|Fans and kitchen appliances
BRXDR36|Clothes and shoes|C|Glasses. Same business as Warby Parker, which is there
BURL|Stores|C|Discount clothing store. Ross and TJ Maxx are in Stores
2200963|Take off the list|C|A leftover payout right worth $0, not a stock
2200964|Take off the list|C|A leftover payout right worth $0, not a stock
.PHOR1 RU|Take off the list|C|A leftover piece of PhosAgro worth $0, not a separate stock
SUGI IJ|Take off the list|C|A dead stock carried at $0
'''
names={t['trend'] for t in T}|{'Take off the list'}
rows=[];bad=[]
for l in L.strip().split('\n'):
    t,to,c,why=l.split('|')
    m=[s for s in S if (s['name'].upper().startswith(t[1:]) if t[0]=='~' else s['ticker']==t)]
    if len(m)!=1 or to not in names or m[0]['trend']==to: bad.append((t,to,[(x['ticker'],x['name'],x['trend']) for x in m])); continue
    s=m[0]; x=PX.get(s['ticker']) or {}
    rows.append(dict(id=s['id'],ticker=s['ticker'],name=s['name'],frm=s['trend'],to=to,sure='Clear' if c=='C' else 'Your call',why=why))
print('BAD',bad); print(len(rows),collections.Counter(r['sure'] for r in rows),len({r['id'] for r in rows}))
json.dump(rows,open('/home/claude/audit/prop.json','w'),indent=0)
c=collections.Counter(s['trend'] for s in S); d=c.copy()
for r in rows: d[r['frm']]-=1; d[r['to']]+=1
print([(t,c[t],d[t]) for t in d if d[t]<5 or abs(d[t]-c[t])>4])
for r in rows: 
    if '"' in r['why'] or r['name'].isupper() is None: print(r)
