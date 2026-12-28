from base import *
import glob,difflib
sec=collections.defaultdict(list)
for r in csv.DictReader(open('/home/claude/ai-fund-tracker/data/securities.csv')): sec[r['security_id']].append((r['name'],r['ticker'],r['exch_code']))
SW={'INC','CORP','CO','LTD','PLC','AG','SA','SE','NV','THE','CLASS','CL','A','B','C','H','ADR','SPONSORED','GROUP','HOLDINGS','HOLDING','LIMITED','COMPANY','CORPORATION','ORD','SPA','AB','ASA','OYJ','COM','REG','NEW','DR','GDR','N','S','V','P','L','AND','OF','PT','TBK','BHD','HLDGS','TECHNOLOGIES','TECHNOLOGY','INTERNATIONAL','TECH','INTL','COMMON','STOCK','IND','INDUSTRIES','CHINA','SHANGHAI','SHENZHEN','BEIJING','NPV','USD','SHARES','ORDINARY','KK','DE','PHARMACEUTICALS','THERAPEUTICS','ELECTRONICS','ENERGY','SP','REIT','TRUST','BANK','FINANCIAL'}
def nw(n): return [w for w in re.sub(r'[^A-Z0-9 ]',' ',n.upper()).split() if w not in SW]
def same(a,b):
    a,b=nw(a),nw(b)
    if not a or not b: return True
    if any(x[:4]==y[:4] for x in a for y in b): return True
    return difflib.SequenceMatcher(None,''.join(a),''.join(b)).ratio()>.62
print('OUR NAME vs ID NAME')
for s in S:
    v=sec.get(s['id'])
    if v and not any(same(s['name'],x[0]) for x in v): print('  ',s['ticker'],'|',s['name'],'|',sorted({x for x in v})[:3],'|',s['trend'],'| y:',P.get(s['id'],{}).get('n'))
print('YAHOO NAME vs ID NAME')
for s in S:
    v=sec.get(s['id']); p=P.get(s['id'])
    if v and p and p.get('n') and not any(same(p['n'],x[0]) for x in v): print('  ',s['ticker'],'|',s['name'],'|',sorted({x for x in v})[:2],'| y:',p['y'],p['n'],'|',s['trend'],'|',H[s['id']]['checked'][:12])
