import tidy
from tidy import *
J=lambda a,n,*olds:[tidy.MG.__setitem__(o,(a,n)) for o in olds]
B='Banks in the South|Banks in Virginia, Kentucky and nearby|Banks in Texas and Oklahoma|Banks in the Midwest|Banks in New England|Banks in New York, New Jersey and Pennsylvania|Banks in the West|Asian American banks|Puerto Rico and Hawaii banks'.split('|')
STEP2={}
def j(a,n,*o):
    for x in o: STEP2[x]=(a,n)
j('Money','Small and mid-size US banks',*B)
j('Utilities','US and Canadian electric utilities','Electric utilities: South','Electric utilities: Midwest','Electric utilities: Northeast','Electric utilities: West','Utilities in Canada')
j('Utilities','US gas and water utilities','US gas utilities')
j('Oil, gas and coal','Oil producers','US shale oil producers','Offshore and overseas oil producers','Canadian oil producers')
j('Oil, gas and coal','Oil field services and drilling','Offshore oil services','Oil field services')
j('Metals and mining','Gold miners and royalty companies','Big gold miners','Small gold miners and new mines','Gold and silver royalty companies')
j('Chips','Leading chip-making machines and parts','Chip machine giants','Chip measuring and inspection','Chip machine parts')
j('Chips','Chip testing and packaging machines','Chip testing','Chip packaging machines')
j('Homes and building','Building products and lumber','Building products','Lumber and timberland')
j('Health','Drug giants','US drug giants','Drug giants in Europe and Japan')
j('Software and AI','Government, legal and other specialist software','Government, legal and tax software','Software for one industry (health, sports and others)')
j('Chemicals and packaging','Boxes, cans and packaging','Cardboard and paper packaging','Cans, bottles and labels')
j('Software and AI','Chinese IT and software firms','Chinese IT firms','Chinese smart city and factory software')
j('Industry','Diversified manufacturers and tools','Diversified manufacturers','Tools and welding')
j('Freight','Package delivery and freight brokers','Package delivery','Freight brokers and warehousing')
j('Business services','Trash, uniforms and pest control','Trash and waste','Uniforms, pest control and home services')
j('Cars and trucks','Car parts makers','Car engines, axles and gearboxes','Car seats, bodies and safety parts')
j('Health','AI and online health','Online doctors and health apps','Hospital software and health AI')
j('Travel','Airports, toll roads and builders abroad','Airports and toll roads','Homebuilders and contractors abroad')
j('Homes and building','Heating, air conditioning and elevators','Heating and air conditioning')
j('Health','Other drug makers','Everyday and specialty drug makers')
MV2={3339:'Heating, air conditioning and elevators',3301:'Building products and lumber',3447:'Building products and lumber',3311:'Diversified manufacturers and tools'}
def final2():
    F=final(); G={i:STEP2.get(t,(a,t)) for i,(a,t) in F.items()}
    ar={t:a for a,t in G.values()}
    for i,t in MV2.items(): G[i]=(ar[t],t)
    return G
