from us import *
AREAN={'Software':'Software and AI','Hardware':'Optics and parts','Energy and materials':'Metals and mining','Everyday economy':'Fun and media'}
MG={ # old name -> (area, new name)
'Big engineering and project firms':('Business services','Engineering, testing and consulting firms'),
'Testing, inspection and consulting':('Business services','Engineering, testing and consulting firms'),
'Staffing, hiring and payroll':('Business services','Payroll, hiring and HR'),
'Payroll and HR software':('Business services','Payroll, hiring and HR'),
'Vehicle and equipment auctions':('Cars and trucks','Car dealers and used cars'),
'Electric car makers':('Cars and trucks','Electric car and scooter makers'),
'Industrial gases':('Chemicals and packaging','Industrial gases, paints and coatings'),
'Paints, coatings and glue':('Chemicals and packaging','Industrial gases, paints and coatings'),
'Chinese analog and power chips':('Chips','Car, factory and power-control chips'),
'Car and factory chips':('Chips','Car, factory and power-control chips'),
'Phone and wireless chips':('Chips','Phone, wireless and sensor chips'),
'Sensor, timing and smart-home chips':('Chips','Phone, wireless and sensor chips'),
'Photomasks, ceramics and quartz for chips':('Chips','Silicon wafers, photomasks and quartz'),
'Silicon wafers and chip crystals':('Chips','Silicon wafers, photomasks and quartz'),
'Big memory makers':('Chips','Memory chips'),'Specialty memory and memory helpers':('Chips','Memory chips'),
'Chips for smart devices':('Chips','On-device AI chips'),'Chinese smart device chips':('Chips','On-device AI chips'),
'Chinese chip machines':('Chips','Specialty chip machines'),
'Jet engines':('Defense and space','Jet and engine makers'),'Jet makers':('Defense and space','Jet and engine makers'),
'Aircraft leasing and used engines':('Defense and space','Plane repair, spare parts and leasing'),
'Plane repair and spare parts':('Defense and space','Plane repair, spare parts and leasing'),
'Asian defense':('Defense and space','Defense companies abroad'),'European defense':('Defense and space','Defense companies abroad'),
'Chinese military parts':('Defense and space','Military electronics'),
'Vitamins, diet and wellness brands':('Food and drink','Household, personal care and vitamins'),
'Household and personal care staples':('Food and drink','Household, personal care and vitamins'),
'Online betting and lotteries':('Travel','Casinos and betting'),'Casinos':('Travel','Casinos and betting'),
'Toys and collectibles':('Fun and media','Toys, gyms and leisure goods'),'Gyms and fitness':('Fun and media','Toys, gyms and leisure goods'),
'Outdoor gear, boats and RVs':('Fun and media','Toys, gyms and leisure goods'),
'Camera chips and lenses':('Robots and transport','Lidar, cameras and 3D sensors'),'Lidar and 3D sensors':('Robots and transport','Lidar, cameras and 3D sensors'),
'Printers and printing machines':('Optics and parts','Printers and PCs'),
'Electronic parts distributors':('Optics and parts','Computer and electronics distributors'),
'Computer resellers and distributors':('Optics and parts','Computer and electronics distributors'),
'Circuit board machines':('Optics and parts','Circuit boards'),
'Home Wi-Fi and smart device connections':('Data centers','Internet and wireless network gear'),
'Gear for phone and internet companies':('Data centers','Internet and wireless network gear'),
'Bladder cancer drugs':('Health','Cancer antibodies and immune boosters'),
'Radiation drugs and isotopes':('Health','Cancer antibodies and immune boosters'),
'Cancer antibodies and immune boosters':('Health','Cancer antibodies and immune boosters'),
'Tissue repair and wound care':('Health','Hospital supplies and wound care'),
'Eye drugs':('Health','Eye drugs and devices'),
'Hearing aids':('Health','Hearing, sleep and breathing devices'),'Breathing and sleep devices':('Health','Hearing, sleep and breathing devices'),
'Home improvement stores':('Homes and building','Home improvement, pools and lawns'),'Pools, lawns and outdoor living':('Homes and building','Home improvement, pools and lawns'),
'Builders and contractors abroad':('Homes and building','Homebuilders and contractors abroad'),
'Kitchens, baths, doors and ceilings':('Homes and building','Building products'),'Roofing, siding and insulation':('Homes and building','Building products'),
'Equipment rental':('Industry','Construction and mining machines'),
'Paper and plant machinery':('Industry','Food and packaging machines'),'Food and packaging machines':('Industry','Food, paper and packaging machines'),
'Machine vision and precision instruments':('Industry','Sensors, machine vision and precision tools'),'Industrial sensors and mapping tools':('Industry','Sensors, machine vision and precision tools'),
'Platinum miners':('Metals and mining','Silver and platinum miners'),'Silver miners':('Metals and mining','Silver and platinum miners'),
'Insurance for insurers':('Money','Business insurance and reinsurance'),'Business and specialty insurance':('Money','Business insurance and reinsurance'),
'Insurance brokers':('Money','Insurance brokers and online quotes'),'Online insurance and loan shopping':('Money','Insurance brokers and online quotes'),
'Small business lenders':('Money','Private equity and private credit'),'Private equity and private credit managers':('Money','Private equity and private credit'),
'Consumer lenders in Asia':('Money','Banks in Asia and developing countries'),
'Crypto treasuries':('Money','Crypto exchanges and coin holders'),'Crypto exchanges and services':('Money','Crypto exchanges and coin holders'),
'Credit bureaus and scores':('Money','Credit scores, ratings and market data'),'Ratings, research and data sellers':('Money','Credit scores, ratings and market data'),
'LNG exporters':('Oil, gas and coal','Natural gas producers and exporters'),'Natural gas producers':('Oil, gas and coal','Natural gas producers and exporters'),
'Oil land and royalty owners':('Oil, gas and coal','US shale oil producers'),
'Online classifieds and job boards':('Online shopping and internet','Online shopping abroad'),
'Online store software':('Online shopping and internet','Online stores and store software'),'US online stores and resale':('Online shopping and internet','Online stores and store software'),
'Website builders':('Software and AI','Small business software and websites'),'Accounting and expense software':('Software and AI','Small business software and websites'),
'Independent power sellers':('Power','Nuclear plant owners and power sellers'),'Nuclear plant owners':('Power','Nuclear plant owners and power sellers'),
'Uranium explorers':('Power','Uranium miners'),'Uranium producers':('Power','Uranium miners'),
'Smart meters and grid software':('Power','Power lines, cables and smart meters'),'Power cables and line hardware':('Power','Power lines, cables and smart meters'),
'Solar factory machines':('Power','Solar panels, materials and machines'),'Solar panels and materials':('Power','Solar panels, materials and machines'),
'Coffee chains':('Stores and restaurants','Fast food, pizza and coffee'),'Fast food and pizza':('Stores and restaurants','Fast food, pizza and coffee'),
'US phone carriers':('Phone and cable','US phone, cable and internet companies'),'US cable, broadband and fiber':('Phone and cable','US phone, cable and internet companies'),
'Phone companies in Europe, Japan, Canada and other rich countries':('Phone and cable','Phone companies in Europe, Canada and rich Asia'),
'Car and home insurance':('Money','Car and home insurance'),
}
MV={2052:'Schools and learning apps',793:'Patent licensing',3376:'Traditional car and motorcycle makers',1534:'Traditional car and motorcycle makers',1494:'Electric car and scooter makers',1533:'Electric car and scooter makers',1203:'Shipbuilders',3452:'Ammunition and guns',2054:'Music',2055:'Music',1821:'Eye drugs and devices',1852:'Eye drugs and devices',2132:'Chinese drug makers'}
RN={'Traditional car makers':'Traditional car and motorcycle makers'}
def final():
    A,_,_=load(); F={}
    for i,(a,t) in A.items():
        a=AREAN.get(a,a)
        if t in MG: a,t=MG[t]
        if t in MG and MG[t][1]!=t: a,t=MG[t]
        t=RN.get(t,t); F[i]=(a,t)
    ar={}
    for a,t in F.values(): ar.setdefault(t,a)
    for i,t in MV.items(): F[i]=(ar[t],t)
    for i,(a,t) in F.items(): F[i]=(ar[t],t)
    return F
def groups(F):
    T=collections.defaultdict(list)
    for i,x in F.items(): T[x].append(i)
    return T
if __name__=='__main__':
    F=final(); T=groups(F); print(len(F),'stocks',len(T),'trends', len({a for a,t in T}),'areas')
    import statistics; print('median',statistics.median(map(len,T.values())))
    la=None
    for (a,t),v in sorted(T.items()):
        if a!=la: print('\n'+a+': ',end=''); la=a
        print(f"{t} {len(v)}/{sum(1 for i in v if ussym(i))}",end='; ')
