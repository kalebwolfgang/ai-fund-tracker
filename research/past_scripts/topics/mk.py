import json
from openpyxl import Workbook
from openpyxl.styles import PatternFill,Alignment,Font
from openpyxl.worksheet.table import Table
o=json.load(open('out.json')); wb=Workbook(); w=wb.active; w.title='Trend list'
w['A1']='100 possible trends'; w['A1'].font=Font(bold=True,size=14)
w['A2']='Prices through Dec 24, 2026. SPY over the same time: down 4% in 3 months, up 8% in 1 year.'
w['A3']='On = score of 40% or more. Warming up = 10% to 39%, same or higher than a month ago. Off = under 10%. The score is the share of trend rules voting yes.'
H=['Topic','Area','Right now','Trend score','Score a month ago','3-month gain','1-year gain','Example stocks','What it is','Fund companies holding one']
for j,h in enumerate(H,1): c=w.cell(5,j,h); c.fill=PatternFill('solid',fgColor='F3F3F3'); c.alignment=Alignment(wrap_text=True,vertical='top')
F={'On':'D9EAD3','Warming up':'FFF2CC','Off':'EFEFEF'}
for i,r in enumerate(o,6):
    for j,v in enumerate([r['topic'],r['area'],r['status'],r['score'],r['month_ago'],r['r3'],r['r12'],r['stocks'],r['what'],r['companies']],1):
        c=w.cell(i,j,v); c.alignment=Alignment(vertical='top',wrap_text=j in(8,9))
        if j in(4,5,6,7): c.number_format='0%'
    w.cell(i,3).fill=PatternFill('solid',fgColor=F[r['status']])
for l,x in zip('ABCDEFGHIJ',(29,21,13,10,11,10,10,30,42,13)): w.column_dimensions[l].width=x
w.add_table(Table(displayName='Trends',ref=f'A5:J{5+len(o)}')); w.freeze_panes='B6'
wb.save('100_possible_trends.xlsx'); print(len(o),5+len(o),[r['topic'] for r in o if r['status']=='Warming up'])
