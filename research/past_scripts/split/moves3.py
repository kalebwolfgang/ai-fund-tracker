from tidy2 import *
import tidy2
MV3={815:'Chinese IT and software firms',3090:'Single-tenant landlords',1847:'Heart devices',2073:'Engineering, testing and consulting firms',1195:'Pumps, valves, compressors and filters',896:'Aircraft and rocket parts',2716:'Refineries and fuel sellers',1607:'Lung and breathing drugs',1916:'Phone banks, wallets and pay-later apps',365:'Sensors, fuses and small electronic parts',1923:'Phone banks, wallets and pay-later apps',602:'Sales and marketing software',2697:'Lithium miners',1433:'Construction and mining machines',3323:'Shipbuilders',1214:'Defense companies abroad',1191:'Defense companies abroad',1192:'Defense companies abroad',1264:'Defense companies abroad',1257:'Police and public safety tech',3452:'Police and public safety tech',1266:'Defense companies abroad',1249:'Defense companies abroad',1250:'Defense companies abroad',1245:'Defense companies abroad',823:'Sales and marketing software',677:'Real estate brokers and listings',3307:'Steel makers and metal suppliers',988:'Circuit board materials',3309:'Pumps, valves, compressors and filters',1493:'Locks, alarms and security',1897:'Restaurant, hotel and store software',2765:'Wind and solar farm owners',2767:'Wind and solar farm owners',2769:'Wind and solar farm owners',2770:'Wind and solar farm owners',2774:'Wind and solar farm owners',2776:'Wind and solar farm owners',2771:'Wind and solar farm owners',2775:'Wind and solar farm owners',734:'IT consultants in the US and Europe',661:'Payment processors for businesses',1383:'Motors, gears and robot joints',1789:'Lung and breathing drugs',198:'Car, factory and power-control chips',2499:'Business insurance and reinsurance',2469:'Business insurance and reinsurance',132:'Specialty chip machines',2780:'Ethanol and biofuels',695:'Credit scores, ratings and market data',2067:'Pumps, valves, compressors and filters',1332:'Moon and space stations',428:'AI servers',1701:'Cancer antibodies and immune boosters',2709:'Water treatment and pumps',1734:'Lab instruments',2437:'Small and mid-size US banks',2252:'Large regional banks',2256:'Large regional banks',2257:'Large regional banks',517+2000:'Biggest US banks',2528:'Biggest US banks'}
RN3={'Police and public safety tech':'Police, guns and public safety','Wind and solar farm owners':'Wind, solar and geothermal plants','Wind and geothermal':'Wind turbine makers','Investment banks':'Investment banks and advisers'}
def final3():
    F=final2(); ar={t:a for a,t in F.values()}
    for i,t in MV3.items(): F[i]=(ar[t],t)
    return {i:(a,RN3.get(t,t)) for i,(a,t) in F.items()}
CK='Chip-making machines in China and Korea'; CL='Chip-making machines and parts'
for i in (103,109,111,117,120,126,129,134,141,132,114,116,130,135,140,115): MV3[i]='Specialty chip machines'
for i in (108,139,101,104,133,138,131,122): MV3[i]='Leading chip-making machines and parts'
MV3.update({2452:'Business insurance and reinsurance',3182:'Full-truck trucking',1203:'US defense giants',1856:'Giant medical device makers',1246:'Defense companies abroad',1255:'Defense companies abroad'})
MV3.update({266:'Car, factory and power-control chips'})
MV3.update({3422:'Creative software',3440:'AI cloud renters'})
RN3.update({'Specialty chip machines':CK,'Leading chip-making machines and parts':CL,'Giant medical device makers':'Big medical device makers','Conglomerates':'Conglomerates abroad','Targeted cancer pills':'Targeted cancer drugs','US defense giants':'US defense giants'})
if __name__=='__main__':
    F=final3(); T=groups(F); la=None
    cap=lambda i: float((P.get(S[i]['id']) or {}).get('cap') or 0)
    print(len(F),len(T),'areas',len({a for a,t in T}))
    for (a,t),v in sorted(T.items()):
        if a!=la: print('\n#',a); la=a
        us=[i for i in v if ussym(i)]; v2=sorted(v,key=lambda i:-cap(i))
        print(f"{t} [{len(v)}/{len(us)}] "+', '.join((ussym(i) or nm(S[i])[:12]) for i in v2[:14]))
