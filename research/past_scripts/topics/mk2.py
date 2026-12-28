import json,re
from openpyxl import Workbook
from openpyxl.styles import PatternFill,Alignment,Font
from openpyxl.worksheet.table import Table
from openpyxl.utils import get_column_letter as gl
o,pairs=json.load(open('out2.json'))
fn={}
def tidy(n):
    n=re.sub(r'\(.*?\)|\(.*$','',n); n=re.sub(r'\b(Co|Ltd|Inc|Corp|Corporation|Holdings?|Limited|Plc|Ag|Nv|Company|Common Stock|Common Sto|Common St|Npv|Class A|-?\s?A Shares|S\.A|Se|Spa|Asa|Oyj|Ab|Kk)\b\.?','',n,flags=re.I); n=re.sub(r'[\s,./-]+$','',re.sub(r'\s*,\s*',' ',n)); n=re.sub(r'\s+',' ',n).strip(); 
    fix={'Sk Hynix':'SK Hynix','Lg Energy Solution':'LG Energy Solution','Samsung Sdi':'Samsung SDI','Byd':'BYD','Nec':'NEC','Abb':'ABB','Thk':'THK','Smc':'SMC','Cxmt':'CXMT','Lg Chem':'LG Chem','Tdk':'TDK','Ihi':'IHI','Kddi':'KDDI','Hcl':'HCL','Ses':'SES','Skc':'SKC','Boe':'BOE'}; return fix.get(n,n)
for p in pairs:
    if p[4]=='Foreign': p[3]=tidy(p[3]); fn[p[2]]=p[3]
wb=Workbook(); w=wb.active; w.title='Trends'; hdr=PatternFill('solid',fgColor='F3F3F3')
us={p[2] for p in pairs if p[4]!='Foreign'}; fo={p[2] for p in pairs if p[4]=='Foreign'}; nh={p[2] for p in pairs if p[4]!='Foreign' and p[6]==0}
w['A1']='100 possible trends'; w['A1'].font=Font(bold=True,size=14)
w['A2']=f'{len(us):,} US-listed and {len(fo)} foreign stocks. {len(nh)} of the US ones are not in any fund you track. Prices through Dec 24, 2026.'
w['A3']='Main = the topic is most or all of the business. Related = only part of the business. The score and gains use only the main stocks that are in your funds.'
w['A4']='On = score of 40% or more. Warming up = 10% to 39%, same or higher than a month ago. Fading = 10% to 39%, lower than a month ago. Off = under 10%.'
H=['Topic','Area','Right now','Trend score','Score a month ago','3-month gain','1-year gain','Total stocks','Main stocks','Related stocks','Foreign stocks','Not in your funds','Main stocks scored','Your fund companies holding any']
R0=6
for j,h in enumerate(H,1): c=w.cell(R0,j,h); c.fill=hdr; c.alignment=Alignment(wrap_text=True,vertical='top')
F={'On':'D9EAD3','Warming up':'FFF2CC','Fading':'FCE5CD','Off':'EFEFEF'}
for i,r in enumerate(o,R0+1):
    v=[r['topic'],r['area'],r['status'],r['score'],r['month_ago'],r['r3'],r['r12'],len(r['main'])+len(r['rel'])+len(r['foreign']),', '.join(r['main']),', '.join(r['rel']) or None,', '.join(fn[t] for t in r['foreign']) or None,', '.join(r['notheld']) or None,r['scored'],r['companies']]
    for j,x in enumerate(v,1):
        c=w.cell(i,j,x); c.alignment=Alignment(vertical='top',wrap_text=j in(1,9,10,11,12))
        if j in(4,5,6,7): c.number_format='0%'
    w.cell(i,3).fill=PatternFill('solid',fgColor=F[r['status']])
for l,x in zip('ABCDEFGHIJKLMN',(29,20,12,9,11,10,10,9,38,46,46,34,11,14)): w.column_dimensions[l].width=x
w.add_table(Table(displayName='Trends',ref=f'A{R0}:N{R0+len(o)}')); w.freeze_panes=f'B{R0+1}'
s=wb.create_sheet('Every stock'); s['A1']='Every stock in every topic'; s['A1'].font=Font(bold=True,size=14); s['A2']='A stock appears once for each topic it fits. Market value is from about Dec 15. Gains are blank for stocks outside your funds, since the tracker has no price history for them.'
H=['Topic','Ticker','Company','Fit','Market','Your fund companies holding it','Market value ($ billions)','3-month gain','1-year gain','Area']
for j,h in enumerate(H,1): c=s.cell(4,j,h); c.fill=hdr; c.alignment=Alignment(wrap_text=True,vertical='top')
for i,p in enumerate(pairs,5):
    for j,x in enumerate([p[0],p[2],p[3],p[4],p[5],p[6],p[7],p[8],p[9],p[1]],1):
        c=s.cell(i,j,x); 
        if j in(8,9): c.number_format='0%'
        if j==7: c.number_format='#,##0.0'
        if j==2: c.data_type='s'
for l,x in zip('ABCDEFGHIJ',(29,12,38,10,14,14,14,10,10,20)): s.column_dimensions[l].width=x
s.add_table(Table(displayName='Stocks',ref=f'A4:J{4+len(pairs)}')); s.freeze_panes='C5'
wb.save('100_possible_trends_v2.xlsx'); print(len(us),len(fo),len(nh),len(pairs)); print([fn[t] for t in list(fn)[:400:9]]); print([p for p in pairs if p[2] in('TRUE','ON','MP')][:3]); print([p[3] for p in pairs if p[4]!='Foreign'][:900:23])
