import json
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
A,B=json.load(open('/home/claude/news/sheet.json')); wb=Workbook()
def tab(ws,head,rows,wid,al):
    ws.append(head)
    for r in rows: ws.append(r)
    for i,(w,a) in enumerate(zip(wid,al)):
        c=chr(65+i); ws.column_dimensions[c].width=w; ws[f'{c}1'].font=Font(bold=True); ws[f'{c}1'].fill=PatternFill('solid',fgColor='EDEDED'); ws[f'{c}1'].alignment=Alignment(horizontal=a,vertical='center',wrap_text=True)
        for x in ws[c][1:]: x.alignment=Alignment(horizontal=a,vertical='top',wrap_text=(head[i]=='Headline'))
    ws.freeze_panes='C2' if head[0]=='Trend' and 'Area' in head else 'A2'; ws.auto_filter.ref=ws.dimensions
a=wb.active; a.title='By trend'
rows=sorted([[t,ar,l30,x,T,C,M] for ar,t,T,C,M,l30,x,pk in A],key=lambda r:-r[3])
tab(a,['Trend','Area','Headlines, last 30 days','Times usual','Trend headlines, 2026','Company headlines, 2026','Name drops, 2026'],rows,[34,22,14,10,14,14,12],['left','left']+['right']*5)
for r in a['D'][1:]: r.number_format='0.0"x"'
for c in 'CEFG':
    for r in a[c][1:]: r.number_format='#,##0'
import datetime as dt
b=wb.create_sheet('Headlines')
q='=+-@'
tab(b,['Trend','Date','Outlet','Headline','Kind','Link'],[[t,dt.date.fromisoformat(d),o,h,k,l] for ar,t,d,k,o,h,l in B],[30,12,20,80,10,40],['left']*6)
for r in b['B'][1:]: r.number_format='mmm d, yyyy'
for r in b['F'][1:]: r.hyperlink=r.value; r.font=Font(color='1155CC',underline='single')
wb.save('/home/claude/news/headlines-2026.xlsx'); print(len(rows),len(B)); [print(r) for r in rows[:6]]
