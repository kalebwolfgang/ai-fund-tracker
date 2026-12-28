import csv,json,re,collections
R='/home/claude/ai-fund-tracker/data/labels/'
S=list(csv.DictReader(open(R+'trend_stocks.csv')))
H={r['id']:r for r in csv.DictReader(open(R+'trend_homes.csv'))}
T=list(csv.DictReader(open(R+'trends.csv')))
P=json.load(open('/tmp/all.json'))
AREA={t['trend']:t['area'] for t in T}
