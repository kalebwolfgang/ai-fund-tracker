from moves3 import *
from phr import R
import csv,re
F=final3(); names={t for a,t in F.values()}-{'Other'}
old={r['trend']:r for r in csv.DictReader(open('/home/claude/ai-fund-tracker/data/labels/trend_phrases.csv'))}
new={t:(a,b) for t,a,b in R}
print('need',len(names),'missing',sorted(names-set(new)-set(old))); print('extra',sorted(set(new)-names)); print('both',[t for t in new if t in old])
for t,(a,b) in new.items(): re.compile(a); re.compile(b); 
print('empty alt',[t for t,(a,b) in new.items() if '||' in a or a.endswith('|') or re.search(r'\|\)|\(\?:\|',a)])
