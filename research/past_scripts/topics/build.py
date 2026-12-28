import re,json
from topics import TOPICS
rows=[list(t) for t in TOPICS]
drop={'Wireless chips','Shipbuilding','Geothermal and hydrogen','Smart glasses and wearables','Diabetes devices','Big banks','Social media','Capacitors and small parts','Contract manufacturers','Gas pipelines and exports','Streaming'}
rows=[r for r in rows if r[1] not in drop]
ed={'Online advertising':('Ads and social media','Selling attention and ads','META APP PINS RDDT TTD'),'Connectors':('Connectors and small parts','Plugs, cables and tiny parts every device needs','APH TEL VSH KN'),'Circuit boards':('Circuit boards and assembly','Making the boards and building the hardware','TTMI SANM CLS JBL FLEX'),'Natural gas':('Natural gas','Drilling, moving and exporting gas','EQT EXE AR LNG WMB'),'Video games':('Games and streaming','Games, shows and music','NFLX SPOT TTWO RBLX'),'Medical devices':('Medical devices','Heart, joint, hospital and diabetes gear','BSX MDT ABT DXCM'),
'Weight loss drugs':(None,None,'LLY VKTX'),'AI drug discovery':(None,None,'RXRX ABSI'),'Data platforms':(None,None,'SNOW MDB ESTC'),'Satellite phone service':(None,None,'ASTS GSAT VSAT'),'Big defense':(None,'The largest contractors, including shipbuilders','LMT NOC RTX GD LHX HII'),'Rockets':(None,None,'RKLB FLY SPCX'),'AI processors':(None,None,'NVDA AMD CBRS'),'Chip materials':(None,None,'ENTG MKSI Q'),'Memory chips':(None,None,'MU')}
for r in rows:
    if r[1] in ed:
        a,b,c=ed[r[1]]; r[1]=a or r[1]; r[2]=b or r[2]; r[3]=c
i=[k for k,r in enumerate(rows) if r[0]=='Software and AI'][0]; rows.insert(i,['Software and AI','AI model makers','Companies building the AI itself','ANT GOOGL META'])
print(len(rows)); json.dump(rows,open('rows.json','w'))
