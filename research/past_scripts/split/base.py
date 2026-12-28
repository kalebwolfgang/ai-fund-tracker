import csv,json,re,collections,sys
R='/home/claude/ai-fund-tracker/data/labels/'
S=list(csv.DictReader(open('/home/claude/split/S.csv')))
P=json.load(open('/home/claude/split/all.json')); P.update(json.load(open('/home/claude/split/pf.json')))
AREA={r['trend']:r['area'] for r in S}
CNT=collections.Counter(r['trend'] for r in S)
sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open('/home/claude/audit/read.py').read().split('def line(')[0].split('def clean')[1]
exec('def clean'+src)
def nm(s): 
    x=re.sub(r'\b(Inc|Corp|Ltd|PLC|Co|Corporation|Limited|Holdings?|Group|Company|SA|AG|NV|Class [A-C]|Common|Stock|ADR|SHS|Ordinary|Shares)\b\.?,?','',s['name'],flags=re.I); return re.sub(r'\s+',' ',x)[:22].strip(' ,.')
NUM={s['id']+'|'+s['ticker']:i for i,s in enumerate(S)}
