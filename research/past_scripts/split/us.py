from merge import *
import pickle
D='/home/claude/ai-fund-tracker/data/'
sec=collections.defaultdict(set)
rd=list(csv.reader(open(D+'securities.csv')))
for r in rd[1:]:
    if len(r)>=5: sec[r[1]].add((r[3],r[4],r[2]))
def ussym(i):
    s=S[i]; u=sorted({t for t,e,n in sec.get(s['id'],()) if e=='US' and ' ' not in t})
    if s['ticker'] in u: return s['ticker']
    return u[0] if u else None
